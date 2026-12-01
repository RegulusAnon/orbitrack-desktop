#!/usr/bin/env python3
"""Generate the bundled demonstration catalog.

The demo catalog lets Orbitrack show something useful on first start, even
without Internet access. **Its element sets are synthetic**: they are built
from typical orbit parameters of each real satellite (altitude, inclination,
plane) with an epoch of ``EPOCH`` below, so positions are only
*representative*. As soon as the server can reach CelesTrak, the demo records
are replaced by real, current element sets.

Usage::

    python scripts/generate_demo_catalog.py > backend/app/data/demo_catalog.json
"""

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime

EPOCH = datetime(2026, 12, 1, 0, 0, 0, tzinfo=UTC)
MU = 398600.8  # km^3/s^2 (WGS-72)
RE = 6378.135  # km


def gmst_deg(dt: datetime) -> float:
    """Greenwich mean sidereal time (IAU 1982), degrees."""
    jd = dt.timestamp() / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    gmst = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t * t - t**3 / 38710000.0
    return gmst % 360.0


def mean_motion(perigee_km: float, apogee_km: float) -> tuple[float, float]:
    rp, ra = RE + perigee_km, RE + apogee_km
    a = (rp + ra) / 2.0
    e = (ra - rp) / (ra + rp)
    n = math.sqrt(MU / a**3) * 86400.0 / (2.0 * math.pi)
    return n, e


def omm(name, norad, intl, perigee, apogee, inc, raan, argp, ma, bstar=0.0, groups=()):
    n, e = mean_motion(perigee, apogee)
    return {
        "OBJECT_NAME": name,
        "OBJECT_ID": intl,
        "EPOCH": EPOCH.strftime("%Y-%m-%dT%H:%M:%S.%f"),
        "MEAN_MOTION": round(n, 8),
        "ECCENTRICITY": round(e, 7),
        "INCLINATION": inc,
        "RA_OF_ASC_NODE": raan % 360,
        "ARG_OF_PERICENTER": argp % 360,
        "MEAN_ANOMALY": round(ma % 360, 4),
        "EPHEMERIS_TYPE": 0,
        "CLASSIFICATION_TYPE": "U",
        "NORAD_CAT_ID": norad,
        "ELEMENT_SET_NO": 999,
        "REV_AT_EPOCH": 0,
        "BSTAR": bstar,
        "MEAN_MOTION_DOT": 0.0,
        "MEAN_MOTION_DDOT": 0.0,
        "groups": list(groups),
    }


def circ(name, norad, intl, alt, inc, raan, ma, bstar=0.0, groups=()):
    return omm(name, norad, intl, alt, alt, inc, raan, 0.0, ma, bstar, groups)


def geo(name, norad, intl, lon_deg, groups=()):
    """Geostationary satellite placed over ``lon_deg`` at the epoch."""
    raan, argp, inc = 0.0, 0.0, 0.05
    ma = lon_deg + gmst_deg(EPOCH) - raan - argp
    return omm(name, norad, intl, 35786, 35786, inc, raan, argp, ma, 0.0, groups)


def build() -> list[dict]:
    sats = [
        # Space stations & bright objects
        circ("ISS (ZARYA)", 25544, "1998-067A", 418, 51.64, 210.0, 15.0, 2.5e-4, ["stations", "visual", "amateur"]),
        circ("CSS (TIANHE)", 48274, "2021-035A", 385, 41.47, 120.0, 200.0, 2.2e-4, ["stations", "visual"]),
        circ("HST", 20580, "1990-037B", 515, 28.47, 60.0, 300.0, 3.0e-5, ["visual", "science"]),
        # Science
        circ("TERRA", 25994, "1999-068A", 705, 98.2, 40.0, 90.0, 1.0e-5, ["science", "resource"]),
        circ("AQUA", 27424, "2002-022A", 705, 98.2, 100.0, 250.0, 1.0e-5, ["science", "resource"]),
        circ("SWIFT", 28485, "2004-047A", 560, 20.6, 300.0, 40.0, 5.0e-5, ["science"]),
        circ("FERMI", 33053, "2008-029A", 525, 25.6, 180.0, 130.0, 5.0e-5, ["science"]),
        circ("ICESAT-2", 43613, "2018-070A", 496, 92.0, 250.0, 330.0, 4.0e-5, ["science"]),
        # Weather (LEO)
        circ("NOAA 15", 25338, "1998-030A", 807, 98.5, 20.0, 10.0, 1.0e-5, ["weather", "noaa"]),
        circ("NOAA 18", 28654, "2005-018A", 854, 99.0, 80.0, 70.0, 1.0e-5, ["weather", "noaa"]),
        circ("NOAA 19", 33591, "2009-005A", 870, 99.1, 140.0, 140.0, 1.0e-5, ["weather", "noaa"]),
        circ("NOAA 20 (JPSS-1)", 43013, "2017-073A", 824, 98.7, 200.0, 200.0, 1.0e-5, ["weather", "noaa"]),
        circ("SUOMI NPP", 37849, "2011-061A", 824, 98.7, 220.0, 20.0, 1.0e-5, ["weather"]),
        circ("METOP-B", 38771, "2012-049A", 817, 98.7, 300.0, 100.0, 1.0e-5, ["weather"]),
        circ("METOP-C", 43689, "2018-087A", 817, 98.7, 300.0, 280.0, 1.0e-5, ["weather"]),
        circ("METEOR-M 2", 40069, "2014-037A", 825, 98.5, 330.0, 160.0, 1.0e-5, ["weather"]),
        circ("FENGYUN 3D", 43010, "2017-072A", 836, 98.8, 260.0, 300.0, 1.0e-5, ["weather"]),
        # Weather (GEO)
        geo("GOES 16", 41866, "2016-071A", -75.2, ["weather", "goes", "geo"]),
        geo("GOES 18", 51850, "2022-021A", -137.2, ["weather", "goes", "geo"]),
        geo("HIMAWARI-9", 41836, "2016-064A", 140.7, ["weather", "geo"]),
        geo("METEOSAT-11 (MSG-4)", 40732, "2015-034A", 0.0, ["weather", "geo"]),
        # Earth resources
        circ("LANDSAT 8", 39084, "2013-008A", 705, 98.2, 70.0, 0.0, 1.0e-5, ["resource"]),
        circ("LANDSAT 9", 49260, "2021-088A", 705, 98.2, 70.0, 180.0, 1.0e-5, ["resource"]),
        circ("SENTINEL-2A", 40697, "2015-028A", 786, 98.6, 50.0, 45.0, 1.0e-5, ["resource"]),
        circ("SENTINEL-2B", 42063, "2017-013A", 786, 98.6, 50.0, 225.0, 1.0e-5, ["resource"]),
        circ("CBERS-4A", 44883, "2019-093E", 628, 97.9, 110.0, 60.0, 2.0e-5, ["resource"]),
        circ("AMAZONIA 1", 47699, "2021-015A", 752, 98.4, 160.0, 120.0, 1.0e-5, ["resource"]),
        # GNSS
        circ("GPS BIIR-2  (PRN 13)", 24876, "1997-035A", 20180, 55.0, 0.0, 10.0, 0.0, ["gps-ops", "gnss"]),
        circ("GPS BIIF-1  (PRN 25)", 36585, "2010-022A", 20180, 55.0, 60.0, 100.0, 0.0, ["gps-ops", "gnss"]),
        circ("GPS BIII-1  (PRN 04)", 43873, "2018-109A", 20180, 55.0, 120.0, 200.0, 0.0, ["gps-ops", "gnss"]),
        circ("GPS BIIF-12 (PRN 32)", 41328, "2016-007A", 20180, 55.0, 240.0, 300.0, 0.0, ["gps-ops", "gnss"]),
        circ("GSAT0101 (GALILEO-PFM)", 37846, "2011-060A", 23222, 56.0, 30.0, 0.0, 0.0, ["galileo", "gnss"]),
        circ("GSAT0102 (GALILEO-FM2)", 37847, "2011-060B", 23222, 56.0, 30.0, 180.0, 0.0, ["galileo", "gnss"]),
        circ("COSMOS 2514 (751)", 41330, "2016-008A", 19100, 64.8, 150.0, 50.0, 0.0, ["glo-ops", "gnss"]),
        circ("COSMOS 2545 (757)", 45358, "2020-018A", 19100, 64.8, 270.0, 250.0, 0.0, ["glo-ops", "gnss"]),
        circ("BEIDOU-3 M1", 43001, "2017-069A", 21528, 55.0, 200.0, 80.0, 0.0, ["beidou", "gnss"]),
        # Constellations (LEO communications)
        *[
            circ(
                f"STARLINK-{1007 + i}",
                44713 + i,
                f"2019-074{chr(65 + i)}",
                550,
                53.05,
                (i // 4) * 30.0,
                (i % 4) * 90.0 + (i // 4) * 7.5,
                1.0e-4,
                ["starlink"],
            )
            for i in range(12)
        ],
        circ("ONEWEB-0012", 44057, "2019-010A", 1200, 87.9, 10.0, 0.0, 0.0, ["oneweb"]),
        circ("ONEWEB-0010", 44058, "2019-010B", 1200, 87.9, 10.0, 120.0, 0.0, ["oneweb"]),
        circ("ONEWEB-0008", 44059, "2019-010C", 1200, 87.9, 10.0, 240.0, 0.0, ["oneweb"]),
        circ("IRIDIUM 106", 41917, "2017-003A", 780, 86.4, 90.0, 0.0, 1.0e-5, ["iridium-NEXT"]),
        circ("IRIDIUM 103", 41918, "2017-003B", 780, 86.4, 90.0, 32.7, 1.0e-5, ["iridium-NEXT"]),
        circ("IRIDIUM 109", 41919, "2017-003C", 780, 86.4, 120.0, 65.4, 1.0e-5, ["iridium-NEXT"]),
        # Amateur radio
        omm("SO-50", 27607, "2002-058C", 600, 1100, 64.6, 30.0, 90.0, 200.0, 5.0e-5, ["amateur"]),
        circ("AO-91 (FOX-1B)", 43017, "2017-073E", 500, 97.7, 230.0, 40.0, 1.0e-4, ["amateur"]),
        # Highly elliptical
        omm("MOLNIYA 1-93", 28163, "2004-005A", 600, 39700, 62.8, 340.0, 270.0, 0.0, 0.0, ["other"]),
    ]
    return sats


def main() -> None:
    payload = {
        "description": (
            "Synthetic demonstration element sets generated by scripts/generate_demo_catalog.py. "
            "Orbits are representative of each satellite but NOT accurate. They are replaced by "
            "live CelesTrak data automatically."
        ),
        "epoch": EPOCH.isoformat(),
        "satellites": build(),
    }
    json.dump(payload, sys.stdout, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
