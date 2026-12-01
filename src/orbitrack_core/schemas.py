"""Pydantic models describing the REST API (used for validation and OpenAPI docs)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SatelliteSummary(BaseModel):
    norad_id: int = Field(examples=[25544])
    name: str = Field(examples=["ISS (ZARYA)"])
    object_id: str | None = Field(None, description="International designator", examples=["1998-067A"])
    epoch: str = Field(description="Epoch of the element set (UTC)")
    operator: str | None = None
    country: str | None = None
    object_type: str | None = None
    launch_date: str | None = None
    source: str = Field(description="celestrak | custom | demo")
    groups: list[str] = []


class SatelliteElements(SatelliteSummary):
    omm: dict[str, Any] = Field(description="CCSDS OMM mean elements (CelesTrak JSON keys)")


class SatelliteList(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[SatelliteSummary]


class OrbitInfo(BaseModel):
    period_minutes: float
    semi_major_axis_km: float
    apogee_km: float
    perigee_km: float
    inclination_deg: float
    eccentricity: float
    orbit_class: str
    mean_motion_rev_day: float
    element_age_days: float


class SatelliteDetail(SatelliteElements):
    orbit: OrbitInfo
    tle: list[str] | None = Field(None, description="TLE lines when the catalog number fits the format")


class LookAngles(BaseModel):
    elevation_deg: float
    azimuth_deg: float
    range_km: float
    range_rate_km_s: float
    visible: bool


class Position(BaseModel):
    norad_id: int
    name: str
    time: str
    latitude: float
    longitude: float
    altitude_km: float
    speed_km_s: float
    position_eci_km: list[float]
    velocity_eci_km_s: list[float]
    position_ecef_km: list[float]
    look: LookAngles | None = None


class PositionError(BaseModel):
    norad_id: int
    error: str


class PositionsResponse(BaseModel):
    time: str
    positions: list[Position]
    errors: list[PositionError] = []


class TrackPoint(BaseModel):
    time: str
    latitude: float
    longitude: float
    altitude_km: float


class PassPoint(BaseModel):
    time: str
    elevation_deg: float
    azimuth_deg: float
    range_km: float


class Pass(BaseModel):
    rise: PassPoint | None
    culmination: PassPoint | None
    set: PassPoint | None
    max_elevation_deg: float | None
    duration_s: int | None


class PassesResponse(BaseModel):
    norad_id: int
    name: str
    observer: dict[str, float]
    start: str
    days: float
    min_elevation_deg: float
    passes: list[Pass]


class Group(BaseModel):
    id: str
    label: str
    category: str
    kind: str
    auto_refresh: bool
    last_fetch: str | None
    last_error: str | None
    count: int


class CatalogGroup(BaseModel):
    id: str
    label: str
    category: str


class ImportRequest(BaseModel):
    group: str = Field(description="CelesTrak group name, e.g. 'gps-ops' or 'oneweb'", examples=["oneweb"])
    auto_refresh: bool = Field(True, description="Keep this group updated periodically")


class ImportResult(BaseModel):
    group: str
    imported: int
    format: str | None = None


class Health(BaseModel):
    status: str
    version: str
    satellites: int
    groups: int
    last_refresh_cycle: str | None


class FrontendConfig(BaseModel):
    imagery_provider: str
    imagery_url: str
    imagery_credit: str
    cesium_ion_token: str
    default_groups: list[str]
    write_protected: bool
    version: str
