"""REST API routes (mounted under ``/api/v1``).

Interactive documentation is served at ``/docs`` (Swagger UI) and ``/redoc``.
"""

from __future__ import annotations

import secrets
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, Request, UploadFile
from fastapi.responses import PlainTextResponse

from . import __version__
from .orbit.catalog import GROUP_ID_RE, KNOWN_GROUPS
from .orbit.elements import ElementParseError, detect_format, omm_to_tle, parse_elements
from .orbit.propagation import (
    Observer,
    as_utc,
    element_age_days,
    ground_track,
    orbit_parameters,
    predict_passes,
    state_at,
)
from .schemas import (
    CatalogGroup,
    FrontendConfig,
    Group,
    Health,
    ImportRequest,
    ImportResult,
    PassesResponse,
    Position,
    PositionsResponse,
    SatelliteDetail,
    SatelliteElements,
    SatelliteList,
    TrackPoint,
)
from .sources.celestrak import CelestrakError
from .store import Store
from .updater import RefreshTooSoon, Updater

router = APIRouter(prefix="/api/v1")


# ---------------------------------------------------------------- dependencies


def get_store(request: Request) -> Store:
    return request.app.state.store


def get_updater(request: Request) -> Updater:
    return request.app.state.updater


def require_admin(request: Request, authorization: Annotated[str | None, Header()] = None) -> None:
    """Protect write endpoints when ``ADMIN_TOKEN`` is configured."""
    token = request.app.state.settings.admin_token
    if not token:
        return
    supplied = (authorization or "").removeprefix("Bearer ").strip()
    if not secrets.compare_digest(supplied, token):
        raise HTTPException(401, "Missing or invalid admin token", headers={"WWW-Authenticate": "Bearer"})


StoreDep = Annotated[Store, Depends(get_store)]
UpdaterDep = Annotated[Updater, Depends(get_updater)]


def _split_groups(group: list[str] | None) -> list[str] | None:
    if not group:
        return None
    out = [g.strip() for item in group for g in item.split(",") if g.strip()]
    return out or None


def _observer(lat: float | None, lon: float | None, alt_m: float) -> Observer | None:
    if lat is None or lon is None:
        return None
    return Observer(lat, lon, alt_m)


def _too_soon(exc: RefreshTooSoon) -> HTTPException:
    retry = str(int(exc.retry_after.total_seconds()))
    return HTTPException(429, str(exc), headers={"Retry-After": retry})


def _get_or_404(store: Store, norad_id: int) -> dict:
    sat = store.get(norad_id)
    if sat is None:
        raise HTTPException(404, f"Satellite {norad_id} not found")
    return sat


Lat = Annotated[float | None, Query(ge=-90, le=90, description="Observer latitude (deg)")]
Lon = Annotated[float | None, Query(ge=-180, le=180, description="Observer longitude (deg)")]
AltM = Annotated[float, Query(ge=-500, le=10000, description="Observer altitude above WGS84 (m)")]
When = Annotated[datetime | None, Query(alias="time", description="ISO 8601 time, default now (UTC)")]


# ---------------------------------------------------------------------- system


@router.get("/health", response_model=Health, tags=["system"])
def health(request: Request, store: StoreDep) -> Health:
    updater: Updater = request.app.state.updater
    return Health(
        status="ok",
        version=__version__,
        satellites=store.count(),
        groups=len(store.list_groups()),
        last_refresh_cycle=updater.last_cycle.isoformat() if updater.last_cycle else None,
    )


@router.get("/config", response_model=FrontendConfig, tags=["system"])
def frontend_config(request: Request) -> FrontendConfig:
    """Runtime configuration consumed by the web UI."""
    s = request.app.state.settings
    return FrontendConfig(
        imagery_provider=s.imagery_provider,
        imagery_url=s.imagery_url,
        imagery_credit=s.imagery_credit,
        cesium_ion_token=s.cesium_ion_token,
        default_groups=s.default_groups,
        write_protected=bool(s.admin_token),
        version=__version__,
    )


# ---------------------------------------------------------------------- groups


@router.get("/groups", response_model=list[Group], tags=["groups"])
def list_groups(store: StoreDep):
    """Groups currently in the local cache, with satellite counts."""
    return store.list_groups()


@router.get("/groups/catalog", response_model=list[CatalogGroup], tags=["groups"])
def group_catalog():
    """Well-known CelesTrak groups that can be imported."""
    return [g.__dict__ for g in KNOWN_GROUPS]


@router.post("/groups/import", response_model=ImportResult, tags=["groups"], dependencies=[Depends(require_admin)])
async def import_group(body: ImportRequest, store: StoreDep, updater: UpdaterDep):
    """Download a CelesTrak group (any valid group name) into the cache."""
    if not GROUP_ID_RE.match(body.group):
        raise HTTPException(422, "Invalid group name")
    store.ensure_group(body.group, kind="celestrak", auto_refresh=body.auto_refresh)
    try:
        n = await updater.refresh_group(body.group, force=True)
    except RefreshTooSoon as exc:
        raise HTTPException(429, str(exc), headers={"Retry-After": str(int(exc.retry_after.total_seconds()))}) from exc
    except CelestrakError as exc:
        raise HTTPException(502, str(exc)) from exc
    return ImportResult(group=body.group, imported=n, format="omm-json")


@router.post(
    "/groups/{group_id}/refresh",
    response_model=ImportResult,
    tags=["groups"],
    dependencies=[Depends(require_admin)],
)
async def refresh_group(group_id: str, store: StoreDep, updater: UpdaterDep):
    """Force a refresh of a CelesTrak group (limited to once every 2 hours)."""
    group = store.get_group(group_id)
    if group is None or group["kind"] != "celestrak":
        raise HTTPException(404, "Unknown CelesTrak group")
    try:
        n = await updater.refresh_group(group_id, force=True)
    except RefreshTooSoon as exc:
        raise HTTPException(429, str(exc), headers={"Retry-After": str(int(exc.retry_after.total_seconds()))}) from exc
    except CelestrakError as exc:
        raise HTTPException(502, str(exc)) from exc
    return ImportResult(group=group_id, imported=n, format="omm-json")


@router.delete("/groups/{group_id}", status_code=204, tags=["groups"], dependencies=[Depends(require_admin)])
def delete_group(group_id: str, store: StoreDep):
    """Remove a group (satellites that belong to no other group are removed too)."""
    if not store.delete_group(group_id):
        raise HTTPException(404, "Group not found")


@router.get("/operators", tags=["groups"])
def list_operators(store: StoreDep) -> list[dict]:
    """Operators known in the cache with satellite counts."""
    return store.operators()


# -------------------------------------------------------------------- elements


@router.post("/elements", response_model=ImportResult, tags=["elements"], dependencies=[Depends(require_admin)])
async def upload_elements(
    request: Request,
    store: StoreDep,
    text: Annotated[str | None, Form(description="TLE / OMM JSON / OMM CSV text")] = None,
    file: Annotated[UploadFile | None, File(description="File with TLE / OMM data")] = None,
    group: Annotated[str, Form()] = "custom",
    label: Annotated[str | None, Form()] = None,
    format: Annotated[str | None, Form(description="tle | json | csv (auto-detected if omitted)")] = None,
    strict: Annotated[bool, Form(description="Reject TLE lines with bad checksums")] = True,
):
    """Upload element sets manually (TLE 2/3-line, OMM JSON or OMM CSV)."""
    limit = request.app.state.settings.max_upload_kb * 1024
    if file is not None:
        raw = await file.read(limit + 1)
        content = raw.decode("utf-8", errors="replace")
    else:
        content = text or ""
    if len(content.encode()) > limit:
        raise HTTPException(413, "Upload too large")
    if not GROUP_ID_RE.match(group):
        raise HTTPException(422, "Invalid group name (letters, digits, '-', '_', '.')")
    try:
        fmt = format or detect_format(content)
        records = parse_elements(content, fmt, strict=strict)
    except ElementParseError as exc:
        raise HTTPException(422, str(exc)) from exc
    existing = store.get_group(group)
    if existing and existing["kind"] != "custom":
        raise HTTPException(409, f"Group '{group}' is managed automatically; choose another name")
    store.ensure_group(group, kind="custom", label=label or group, category="Custom")
    n = store.upsert_elements(records, group, source="custom")
    return ImportResult(group=group, imported=n, format=fmt)


# ------------------------------------------------------------------ satellites


@router.get("/satellites", response_model=SatelliteList, tags=["satellites"])
def search_satellites(
    store: StoreDep,
    q: Annotated[str | None, Query(description="Name, NORAD ID, designator or operator")] = None,
    group: Annotated[list[str] | None, Query(description="Group id(s); repeat or comma-separate")] = None,
    operator: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    """Search the catalog by name, NORAD ID, group or operator."""
    res = store.search(q, _split_groups(group), operator, limit, offset)
    return SatelliteList(total=res.total, limit=limit, offset=offset, items=res.items)


@router.get("/satellites/elements", response_model=list[SatelliteElements], tags=["satellites"])
def satellite_elements(
    store: StoreDep,
    q: str | None = None,
    group: Annotated[list[str] | None, Query()] = None,
    operator: str | None = None,
    ids: Annotated[str | None, Query(description="Comma-separated NORAD IDs")] = None,
    limit: Annotated[int | None, Query(ge=1, le=50000)] = None,
):
    """Full OMM element sets, for client-side SGP4 propagation."""
    norad_ids = [int(x) for x in ids.split(",") if x.strip().isdigit()] if ids else None
    return store.elements(q, _split_groups(group), operator, norad_ids, limit)


@router.get("/satellites/{norad_id}", response_model=SatelliteDetail, tags=["satellites"])
def satellite_detail(norad_id: int, store: StoreDep):
    """Satellite metadata, element set and derived orbit parameters."""
    sat = _get_or_404(store, norad_id)
    omm = sat["omm"]
    params = orbit_parameters(omm)
    tle = omm_to_tle(omm)
    return {
        **sat,
        "orbit": {
            **params.__dict__,
            "mean_motion_rev_day": omm["MEAN_MOTION"],
            "element_age_days": element_age_days(omm),
        },
        "tle": list(tle) if tle else None,
    }


@router.get("/satellites/{norad_id}/tle", tags=["satellites"], response_class=PlainTextResponse)
def satellite_tle(norad_id: int, store: StoreDep):
    """Element set as 3-line TLE text (when the catalog number allows it)."""
    sat = _get_or_404(store, norad_id)
    tle = omm_to_tle(sat["omm"])
    if tle is None:
        raise HTTPException(409, "Catalog number too large for TLE format; use the OMM endpoint")
    return PlainTextResponse(f"{sat['name']}\n{tle[0]}\n{tle[1]}\n")


@router.get("/satellites/{norad_id}/position", response_model=Position, tags=["positions"])
def satellite_position(
    norad_id: int, store: StoreDep, when: When = None, lat: Lat = None, lon: Lon = None, alt_m: AltM = 0.0
):
    """Position, velocity and (optionally) look angles at a given time."""
    sat = _get_or_404(store, norad_id)
    try:
        return state_at(sat["omm"], when, _observer(lat, lon, alt_m))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/positions", response_model=PositionsResponse, tags=["positions"])
def positions(
    store: StoreDep,
    ids: Annotated[str | None, Query(description="Comma-separated NORAD IDs")] = None,
    group: Annotated[list[str] | None, Query()] = None,
    when: When = None,
    lat: Lat = None,
    lon: Lon = None,
    alt_m: AltM = 0.0,
    limit: Annotated[int, Query(ge=1, le=5000)] = 500,
):
    """Positions of many satellites at once (by IDs and/or group)."""
    norad_ids = [int(x) for x in ids.split(",") if x.strip().isdigit()] if ids else None
    if not norad_ids and not group:
        raise HTTPException(422, "Provide 'ids' and/or 'group'")
    sats = store.elements(None, _split_groups(group), None, norad_ids, limit)
    t = as_utc(when)
    observer = _observer(lat, lon, alt_m)
    out, errors = [], []
    for sat in sats:
        try:
            out.append(state_at(sat["omm"], t, observer))
        except ValueError as exc:
            errors.append({"norad_id": sat["norad_id"], "error": str(exc)})
    return {"time": t.isoformat().replace("+00:00", "Z"), "positions": out, "errors": errors}


@router.get("/satellites/{norad_id}/track", response_model=list[TrackPoint], tags=["positions"])
def satellite_track(
    request: Request,
    norad_id: int,
    store: StoreDep,
    start: Annotated[datetime | None, Query(description="Start time (default now)")] = None,
    minutes: Annotated[float | None, Query(gt=0, le=60 * 24 * 7, description="Duration; default one period")] = None,
    step: Annotated[float, Query(ge=1, le=3600, description="Step in seconds")] = 60,
):
    """Ground track (sub-satellite points) over a time window."""
    sat = _get_or_404(store, norad_id)
    return ground_track(sat["omm"], start, minutes, step, request.app.state.settings.max_track_points)


@router.get("/satellites/{norad_id}/passes", response_model=PassesResponse, tags=["positions"])
def satellite_passes(
    request: Request,
    norad_id: int,
    store: StoreDep,
    lat: Annotated[float, Query(ge=-90, le=90)],
    lon: Annotated[float, Query(ge=-180, le=180)],
    alt_m: AltM = 0.0,
    start: Annotated[datetime | None, Query()] = None,
    days: Annotated[float, Query(gt=0)] = 2.0,
    min_elevation: Annotated[float, Query(ge=0, le=89)] = 10.0,
):
    """Upcoming passes (rise, culmination, set) over an observer location."""
    sat = _get_or_404(store, norad_id)
    days = min(days, request.app.state.settings.max_passes_days)
    start_t = as_utc(start)
    passes = predict_passes(sat["omm"], Observer(lat, lon, alt_m), start_t, days, min_elevation)
    return {
        "norad_id": norad_id,
        "name": sat["name"],
        "observer": {"latitude": lat, "longitude": lon, "altitude_m": alt_m},
        "start": start_t.isoformat().replace("+00:00", "Z"),
        "days": days,
        "min_elevation_deg": min_elevation,
        "passes": passes,
    }
