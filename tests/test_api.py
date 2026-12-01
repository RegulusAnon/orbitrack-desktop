import httpx
from fastapi.testclient import TestClient

from orbitrack_core.main import create_app
from orbitrack_core.sources.celestrak import CelestrakClient

from .conftest import ISS_TLE, fake_celestrak_handler


def test_health_and_demo_catalog(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["satellites"] >= 50  # demo catalog loaded


def test_search_by_name_and_id(client):
    r = client.get("/api/v1/satellites", params={"q": "iss"})
    assert any(s["norad_id"] == 25544 for s in r.json()["items"])
    r = client.get("/api/v1/satellites", params={"q": "25544"})
    assert r.json()["items"][0]["name"] == "ISS (ZARYA)"


def test_filter_by_group_and_operator(client):
    r = client.get("/api/v1/satellites", params={"group": "starlink", "limit": 5})
    data = r.json()
    assert data["total"] == 12 and len(data["items"]) == 5
    assert all(s["operator"] == "SpaceX" for s in data["items"])
    r = client.get("/api/v1/satellites", params={"operator": "NOAA"})
    assert r.json()["total"] >= 4


def test_detail_position_track_passes(client):
    d = client.get("/api/v1/satellites/25544").json()
    assert d["orbit"]["orbit_class"] == "LEO" and d["tle"] and len(d["tle"]) == 2
    p = client.get(
        "/api/v1/satellites/25544/position",
        params={"lat": -23.55, "lon": -46.63, "time": "2026-12-01T00:10:00Z"},
    ).json()
    assert 350 < p["altitude_km"] < 470 and "look" in p
    t = client.get("/api/v1/satellites/25544/track", params={"minutes": 30, "step": 60}).json()
    assert len(t) == 31
    ps = client.get("/api/v1/satellites/25544/passes", params={"lat": -23.55, "lon": -46.63, "days": 3}).json()
    assert ps["passes"]


def test_multi_positions(client):
    r = client.get("/api/v1/positions", params={"ids": "25544,20580", "time": "2026-12-01T00:00:00Z"})
    assert {p["norad_id"] for p in r.json()["positions"]} == {25544, 20580}
    assert client.get("/api/v1/positions").status_code == 422


def test_elements_endpoint(client):
    r = client.get("/api/v1/satellites/elements", params={"group": "stations"})
    assert r.status_code == 200
    assert all("omm" in s for s in r.json())


def test_upload_tle(client):
    r = client.post("/api/v1/elements", data={"text": ISS_TLE, "group": "my-list"})
    assert r.status_code == 200, r.text
    assert r.json()["imported"] == 1
    sat = client.get("/api/v1/satellites/25544").json()
    assert "my-list" in sat["groups"] and sat["source"] == "custom"
    bad = client.post("/api/v1/elements", data={"text": "garbage", "group": "x"})
    assert bad.status_code == 422
    # Managed groups cannot be overwritten by uploads.
    assert client.post("/api/v1/elements", data={"text": ISS_TLE, "group": "stations"}).status_code == 409


def test_upload_file(client):
    files = {"file": ("iss.tle", ISS_TLE.encode(), "text/plain")}
    r = client.post("/api/v1/elements", data={"group": "from-file"}, files=files)
    assert r.status_code == 200 and r.json()["format"] == "tle"


def test_import_replaces_demo_data(client):
    r = client.post("/api/v1/groups/import", json={"group": "stations"})
    assert r.status_code == 200, r.text
    assert r.json()["imported"] == 2
    iss = client.get("/api/v1/satellites/25544").json()
    assert iss["source"] == "celestrak"
    assert iss["epoch"].startswith("2026-11-30")
    # 6-digit catalog numbers are stored and served (OMM)
    assert client.get("/api/v1/satellites/101500").status_code == 200
    # CSS (demo, only in 'stations' and 'visual') stays through 'visual'
    assert client.get("/api/v1/satellites/48274").status_code == 200
    # Second import within 2 hours is refused (CelesTrak usage policy).
    again = client.post("/api/v1/groups/import", json={"group": "stations"})
    assert again.status_code == 429


def test_import_unknown_group(client):
    r = client.post("/api/v1/groups/import", json={"group": "does-not-exist"})
    assert r.status_code == 502


def test_delete_group(client):
    client.post("/api/v1/elements", data={"text": ISS_TLE, "group": "tmp"})
    assert client.delete("/api/v1/groups/tmp").status_code == 204
    assert client.delete("/api/v1/groups/tmp").status_code == 404


def test_admin_token(settings):
    settings.admin_token = "s3cret"
    fake = CelestrakClient(transport=httpx.MockTransport(fake_celestrak_handler))
    with TestClient(create_app(settings, client=fake, start_updater=False)) as c:
        assert c.post("/api/v1/elements", data={"text": ISS_TLE}).status_code == 401
        ok = c.post("/api/v1/elements", data={"text": ISS_TLE}, headers={"Authorization": "Bearer s3cret"})
        assert ok.status_code == 200
        assert c.get("/api/v1/config").json()["write_protected"] is True


def test_config_and_catalog(client):
    cfg = client.get("/api/v1/config").json()
    assert cfg["imagery_provider"] == "naturalearth"
    cat = client.get("/api/v1/groups/catalog").json()
    assert any(g["id"] == "starlink" for g in cat)
