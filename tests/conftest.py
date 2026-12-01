"""Shared fixtures: an app wired to a temporary database and a fake CelesTrak."""

from __future__ import annotations

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from orbitrack_core.config import Settings
from orbitrack_core.main import create_app
from orbitrack_core.sources.celestrak import CelestrakClient

# Classic ISS element set (from the python-sgp4 documentation).
ISS_TLE = (
    "ISS (ZARYA)\n"
    "1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991\n"
    "2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482\n"
)

FAKE_STATIONS = [
    {
        "OBJECT_NAME": "ISS (ZARYA)",
        "OBJECT_ID": "1998-067A",
        "EPOCH": "2026-11-30T12:00:00.000000",
        "MEAN_MOTION": 15.5,
        "ECCENTRICITY": 0.0005,
        "INCLINATION": 51.64,
        "RA_OF_ASC_NODE": 100.0,
        "ARG_OF_PERICENTER": 90.0,
        "MEAN_ANOMALY": 10.0,
        "EPHEMERIS_TYPE": 0,
        "CLASSIFICATION_TYPE": "U",
        "NORAD_CAT_ID": 25544,
        "ELEMENT_SET_NO": 999,
        "REV_AT_EPOCH": 1,
        "BSTAR": 0.0002,
        "MEAN_MOTION_DOT": 0.0001,
        "MEAN_MOTION_DDOT": 0,
    },
    {
        "OBJECT_NAME": "NEW STATION MODULE",
        "OBJECT_ID": "2026-200A",
        "EPOCH": "2026-11-30T12:00:00.000000",
        "MEAN_MOTION": 15.4,
        "ECCENTRICITY": 0.001,
        "INCLINATION": 51.6,
        "RA_OF_ASC_NODE": 100.0,
        "ARG_OF_PERICENTER": 0.0,
        "MEAN_ANOMALY": 0.0,
        "EPHEMERIS_TYPE": 0,
        "CLASSIFICATION_TYPE": "U",
        "NORAD_CAT_ID": 101500,  # 6-digit catalog number (no TLE possible)
        "ELEMENT_SET_NO": 999,
        "REV_AT_EPOCH": 1,
        "BSTAR": 0.0001,
        "MEAN_MOTION_DOT": 0,
        "MEAN_MOTION_DDOT": 0,
    },
]


def fake_celestrak_handler(request: httpx.Request) -> httpx.Response:
    group = request.url.params.get("GROUP")
    if group == "stations":
        return httpx.Response(200, text=json.dumps(FAKE_STATIONS))
    return httpx.Response(200, text="No GP data found")


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        data_dir=tmp_path,
        celestrak_groups=["stations"],
        fetch_on_startup=False,
        fetch_delay_seconds=0,
        preload_demo=True,
        admin_token="",
    )


@pytest.fixture
def client(settings) -> TestClient:
    fake = CelestrakClient(transport=httpx.MockTransport(fake_celestrak_handler))
    app = create_app(settings, client=fake, start_updater=False)
    with TestClient(app) as tc:
        yield tc
