"""Orbit propagation (SGP4/SDP4) and derived quantities.

Propagation uses `python-sgp4` through `Skyfield`, which also provides the
coordinate transforms (TEME -> ITRS -> WGS84) and pass prediction.
SGP4 automatically switches to the deep-space SDP4 branch for orbits with a
period of 225 minutes or more.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache

import numpy as np
from skyfield.api import EarthSatellite, load, wgs84
from skyfield.framelib import itrs

from .elements import OMM, epoch_datetime, omm_to_satrec

#: Earth gravitational parameter (km^3/s^2) and equatorial radius (km), WGS-72
#: values as used by SGP4.
MU_EARTH = 398600.8
R_EARTH = 6378.135

# ``builtin=True`` uses the leap-second table bundled with Skyfield, so the
# server works offline.
TS = load.timescale(builtin=True)


def utcnow() -> datetime:
    return datetime.now(UTC)


def as_utc(value: datetime | None) -> datetime:
    if value is None:
        return utcnow()
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


# ---------------------------------------------------------------------------
# Satellite objects (cached)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=4096)
def _cached_satellite(norad: int, epoch: str, omm_key: tuple) -> EarthSatellite:
    omm = dict(omm_key)
    sat = EarthSatellite.from_satrec(omm_to_satrec(omm), TS)
    sat.name = omm.get("OBJECT_NAME", str(norad))
    return sat


def satellite_from_omm(omm: OMM) -> EarthSatellite:
    """Build (or reuse) a Skyfield ``EarthSatellite`` for an OMM record."""
    key = tuple(sorted((k, v) for k, v in omm.items() if isinstance(v, (str, int, float))))
    return _cached_satellite(omm["NORAD_CAT_ID"], omm["EPOCH"], key)


# ---------------------------------------------------------------------------
# Derived orbital parameters
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class OrbitParameters:
    period_minutes: float
    semi_major_axis_km: float
    apogee_km: float
    perigee_km: float
    inclination_deg: float
    eccentricity: float
    orbit_class: str


def classify_orbit(apogee_km: float, perigee_km: float, eccentricity: float, period_min: float) -> str:
    """Rough orbit regime: LEO, MEO, GEO, HEO."""
    if eccentricity > 0.25:
        return "HEO"
    if 1400 < period_min < 1480 and eccentricity < 0.01:
        return "GEO"
    if apogee_km < 2000:
        return "LEO"
    if perigee_km > 35000:
        return "GEO+"
    return "MEO"


def orbit_parameters(omm: OMM) -> OrbitParameters:
    """Compute period, semi-major axis and apsis altitudes from mean elements."""
    n_rev_day = float(omm["MEAN_MOTION"])
    n_rad_s = n_rev_day * 2.0 * math.pi / 86400.0
    a = (MU_EARTH / n_rad_s**2) ** (1.0 / 3.0)
    e = float(omm["ECCENTRICITY"])
    period = 1440.0 / n_rev_day
    apogee = a * (1 + e) - R_EARTH
    perigee = a * (1 - e) - R_EARTH
    return OrbitParameters(
        period_minutes=period,
        semi_major_axis_km=a,
        apogee_km=apogee,
        perigee_km=perigee,
        inclination_deg=float(omm["INCLINATION"]),
        eccentricity=e,
        orbit_class=classify_orbit(apogee, perigee, e, period),
    )


def element_age_days(omm: OMM, at: datetime | None = None) -> float:
    return (as_utc(at) - epoch_datetime(omm)).total_seconds() / 86400.0


# ---------------------------------------------------------------------------
# State vectors
# ---------------------------------------------------------------------------


@dataclass
class Observer:
    latitude: float
    longitude: float
    altitude_m: float = 0.0

    def topos(self):
        return wgs84.latlon(self.latitude, self.longitude, elevation_m=self.altitude_m)


def state_at(omm: OMM, when: datetime | None = None, observer: Observer | None = None) -> dict:
    """Position and velocity of a satellite at ``when`` (UTC).

    Returns geodetic coordinates, ECEF (ITRS) and TEME/GCRS-like inertial
    vectors in km and km/s, plus look angles when an observer is given.
    Raises ``ValueError`` when SGP4 reports a propagation error (e.g. decayed
    orbit).
    """
    when = as_utc(when)
    sat = satellite_from_omm(omm)
    t = TS.from_datetime(when)
    geocentric = sat.at(t)
    message = getattr(geocentric, "message", None)
    if message or not np.all(np.isfinite(geocentric.position.km)):
        raise ValueError(f"SGP4 propagation failed: {message or 'non-finite position'}")

    lat, lon = wgs84.latlon_of(geocentric)
    height = wgs84.height_of(geocentric)
    vel = geocentric.velocity.km_per_s
    ecef = geocentric.frame_xyz(itrs).km

    result = {
        "norad_id": omm["NORAD_CAT_ID"],
        "name": omm["OBJECT_NAME"],
        "time": when.isoformat().replace("+00:00", "Z"),
        "latitude": float(lat.degrees),
        "longitude": float(lon.degrees),
        "altitude_km": float(height.km),
        "speed_km_s": float(np.linalg.norm(vel)),
        "position_eci_km": [float(v) for v in geocentric.position.km],
        "velocity_eci_km_s": [float(v) for v in vel],
        "position_ecef_km": [float(v) for v in ecef],
    }
    if observer is not None:
        result["look"] = look_angles(omm, when, observer)
    return result


def look_angles(omm: OMM, when: datetime, observer: Observer) -> dict:
    """Azimuth/elevation/range of the satellite seen from ``observer``."""
    sat = satellite_from_omm(omm)
    t = TS.from_datetime(as_utc(when))
    topocentric = (sat - observer.topos()).at(t)
    alt, az, distance = topocentric.altaz()
    # Range rate (km/s): projection of relative velocity on line of sight.
    pos = topocentric.position.km
    vel = topocentric.velocity.km_per_s
    range_rate = float(np.dot(pos, vel) / np.linalg.norm(pos))
    return {
        "elevation_deg": float(alt.degrees),
        "azimuth_deg": float(az.degrees),
        "range_km": float(distance.km),
        "range_rate_km_s": range_rate,
        "visible": bool(alt.degrees > 0),
    }


def ground_track(
    omm: OMM,
    start: datetime | None = None,
    minutes: float | None = None,
    step_seconds: float = 60.0,
    max_points: int = 2000,
) -> list[dict]:
    """Sub-satellite points over a time window.

    ``minutes`` defaults to one orbital period. The number of points is capped
    at ``max_points`` by enlarging the step.
    """
    start = as_utc(start)
    if minutes is None:
        minutes = orbit_parameters(omm).period_minutes
    total_seconds = max(1.0, minutes * 60.0)
    step = max(1.0, float(step_seconds))
    count = int(total_seconds // step) + 1
    if count > max_points:
        count = max_points
        step = total_seconds / (count - 1)

    sat = satellite_from_omm(omm)
    offsets = np.arange(count) * step
    base = TS.from_datetime(start)
    times = TS.tt_jd(base.tt + offsets / 86400.0)
    geocentric = sat.at(times)
    lat, lon = wgs84.latlon_of(geocentric)
    height = wgs84.height_of(geocentric)

    points = []
    for i in range(count):
        if not (np.isfinite(lat.degrees[i]) and np.isfinite(lon.degrees[i])):
            continue
        points.append(
            {
                "time": (start + timedelta(seconds=float(offsets[i]))).isoformat().replace("+00:00", "Z"),
                "latitude": float(lat.degrees[i]),
                "longitude": float(lon.degrees[i]),
                "altitude_km": float(height.km[i]),
            }
        )
    return points


# ---------------------------------------------------------------------------
# Pass prediction
# ---------------------------------------------------------------------------


def predict_passes(
    omm: OMM,
    observer: Observer,
    start: datetime | None = None,
    days: float = 2.0,
    min_elevation_deg: float = 10.0,
    limit: int = 50,
) -> list[dict]:
    """Predict passes of a satellite over an observer.

    A pass is reported with rise (AOS), culmination (TCA) and set (LOS)
    times, the maximum elevation and azimuths. A pass already in progress at
    ``start`` is reported with ``rise`` set to ``None``.
    """
    start = as_utc(start)
    sat = satellite_from_omm(omm)
    topos = observer.topos()
    difference = sat - topos
    t0 = TS.from_datetime(start)
    t1 = TS.from_datetime(start + timedelta(days=days))
    times, events = sat.find_events(topos, t0, t1, altitude_degrees=min_elevation_deg)

    def describe(t) -> dict:
        alt, az, dist = difference.at(t).altaz()
        return {
            "time": t.utc_datetime().isoformat().replace("+00:00", "Z"),
            "elevation_deg": round(float(alt.degrees), 2),
            "azimuth_deg": round(float(az.degrees), 2),
            "range_km": round(float(dist.km), 1),
        }

    passes: list[dict] = []
    current: dict | None = None
    for t, event in zip(times, events, strict=True):
        if event == 0:  # rise
            current = {"rise": describe(t), "culmination": None, "set": None}
        elif event == 1:  # culmination
            if current is None:
                current = {"rise": None, "culmination": None, "set": None}
            # Keep the highest culmination if several are reported.
            info = describe(t)
            if current["culmination"] is None or info["elevation_deg"] > current["culmination"]["elevation_deg"]:
                current["culmination"] = info
        elif event == 2:  # set
            if current is None:
                current = {"rise": None, "culmination": None, "set": None}
            current["set"] = describe(t)
            passes.append(current)
            current = None
        if len(passes) >= limit:
            break
    if current is not None and len(passes) < limit:
        passes.append(current)  # pass still in progress at the end of window

    for p in passes:
        culm = p["culmination"]
        p["max_elevation_deg"] = culm["elevation_deg"] if culm else None
        if p["rise"] and p["set"]:
            rise = datetime.fromisoformat(p["rise"]["time"].replace("Z", "+00:00"))
            end = datetime.fromisoformat(p["set"]["time"].replace("Z", "+00:00"))
            p["duration_s"] = round((end - rise).total_seconds())
        else:
            p["duration_s"] = None
    return passes
