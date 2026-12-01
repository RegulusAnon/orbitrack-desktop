"""Application configuration.

Every setting can be overridden with an environment variable of the same name
(case-insensitive) or through a ``.env`` file. See ``.env.example`` at the
repository root for a documented list.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_csv(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


#: A list read from the environment as a comma-separated string
#: (``A,B,C``) instead of JSON.
CsvList = Annotated[list[str], NoDecode]


class Settings(BaseSettings):
    """Runtime settings, read from the environment."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Storage -----------------------------------------------------------
    data_dir: Path = Field(default=Path("./data"), description="Where the SQLite cache lives.")

    # --- Data sources ------------------------------------------------------
    celestrak_base_url: str = "https://celestrak.org"
    #: Celestrak GP groups that are downloaded and refreshed automatically.
    celestrak_groups: CsvList = Field(
        default_factory=lambda: [
            "stations",
            "visual",
            "gps-ops",
            "galileo",
            "glo-ops",
            "beidou",
            "weather",
            "science",
            "amateur",
            "starlink",
        ]
    )
    #: Hours between automatic refreshes. CelesTrak asks clients not to
    #: download the same data more than once every 2 hours, so values below 2
    #: are raised to 2.
    tle_refresh_hours: float = 12.0
    fetch_on_startup: bool = True
    #: Seconds to wait between two group downloads (be polite to CelesTrak).
    fetch_delay_seconds: float = 2.0
    http_timeout_seconds: float = 30.0
    user_agent: str = "Orbitrack/1.0 (+https://github.com/RegulusAnon/orbitrack)"

    #: Optional enrichment with owner/country/launch data from the CelesTrak
    #: SATCAT CSV (a large file, so disabled by default).
    satcat_enrich: bool = False
    satcat_url: str = "https://celestrak.org/pub/satcat.csv"

    #: Load the bundled demonstration catalog when the cache is empty.
    preload_demo: bool = True

    # --- API ---------------------------------------------------------------
    #: When set, write endpoints (upload, import, refresh, delete) require the
    #: header ``Authorization: Bearer <token>``.
    admin_token: str = ""
    cors_origins: CsvList = Field(default_factory=lambda: ["*"])
    max_upload_kb: int = 4096
    max_passes_days: int = 10
    max_track_points: int = 2000

    # --- Frontend runtime configuration -------------------------------------
    #: ``naturalearth`` (bundled, offline), ``osm`` or ``custom``.
    imagery_provider: str = "naturalearth"
    #: URL template for ``custom`` imagery, e.g. ``https://tile.example/{z}/{x}/{y}.png``.
    imagery_url: str = ""
    imagery_credit: str = ""
    #: Optional Cesium ion token (enables Bing imagery / terrain if you want it).
    cesium_ion_token: str = ""
    #: Groups shown on the globe when the page first loads.
    default_groups: CsvList = Field(default_factory=lambda: ["stations", "visual"])

    static_dir: Path | None = None
    log_level: str = "INFO"

    @field_validator("celestrak_groups", "cors_origins", "default_groups", mode="before")
    @classmethod
    def _parse_list(cls, value: object) -> list[str]:
        return _split_csv(value)

    @field_validator("tle_refresh_hours")
    @classmethod
    def _min_refresh(cls, value: float) -> float:
        return max(2.0, float(value))

    @property
    def db_path(self) -> Path:
        return self.data_dir / "orbitrack.sqlite3"


@lru_cache
def get_settings() -> Settings:
    return Settings()
