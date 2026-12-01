from datetime import UTC, datetime, timedelta

import pytest

from orbitrack_core.orbit.elements import parse_elements
from orbitrack_core.orbit.propagation import Observer, ground_track, orbit_parameters, predict_passes, state_at

from .conftest import ISS_TLE

EPOCH = datetime(2019, 12, 9, 16, 38, tzinfo=UTC)


@pytest.fixture
def iss():
    return parse_elements(ISS_TLE)[0]


def test_orbit_parameters(iss):
    p = orbit_parameters(iss)
    assert p.period_minutes == pytest.approx(92.9, abs=0.2)
    assert 380 < p.perigee_km < p.apogee_km < 440
    assert p.orbit_class == "LEO"


def test_state_vector(iss):
    s = state_at(iss, EPOCH)
    assert 380 < s["altitude_km"] < 440
    assert 7.5 < s["speed_km_s"] < 7.8
    assert -51.7 <= s["latitude"] <= 51.7
    assert len(s["position_ecef_km"]) == 3


def test_look_angles(iss):
    s = state_at(iss, EPOCH, Observer(-23.55, -46.63, 760))
    look = s["look"]
    assert -90 <= look["elevation_deg"] <= 90
    assert 0 <= look["azimuth_deg"] < 360
    assert look["range_km"] > 300


def test_ground_track_one_period(iss):
    pts = ground_track(iss, EPOCH, step_seconds=60)
    assert 90 <= len(pts) <= 96
    assert max(p["latitude"] for p in pts) == pytest.approx(51.6, abs=1.0)


def test_ground_track_respects_max_points(iss):
    pts = ground_track(iss, EPOCH, minutes=1000, step_seconds=1, max_points=100)
    assert len(pts) == 100


def test_passes_are_ordered_and_consistent(iss):
    passes = predict_passes(iss, Observer(-23.55, -46.63, 760), EPOCH, days=2, min_elevation_deg=10)
    assert passes, "ISS should pass over São Paulo within 2 days"
    times = [p["rise"]["time"] for p in passes if p["rise"]]
    assert times == sorted(times)
    for p in passes:
        if p["rise"] and p["set"]:
            assert p["duration_s"] > 0
            assert p["max_elevation_deg"] >= 10 - 0.5


def test_decayed_orbit_raises(iss):
    with pytest.raises(ValueError):
        # 30 years after epoch, ISS elements with drag produce an error.
        state_at(iss, EPOCH + timedelta(days=365 * 30))
