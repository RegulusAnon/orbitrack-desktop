"""Desktop configuration: ``config.toml`` in the user folder + environment variables.

Precedence (highest first):

1. command-line options (``--port``, ``--software-rendering``…);
2. environment variables (``ORBITRACK_API_PORT``, ``CELESTRAK_GROUPS``…);
3. ``config.toml`` (created with comments on first start);
4. built-in defaults.

The file has two tables:

* ``[app]`` – desktop shell options (see :class:`AppConfig`);
* ``[server]`` – options of the embedded engine, with the same names as the
  web edition's environment variables in lower case (see
  :class:`orbitrack_core.config.Settings`).
"""

from __future__ import annotations

import logging
import os
import tomllib
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

from orbitrack_core.config import Settings

from . import paths

log = logging.getLogger(__name__)

THEMES = ("system", "light", "dark")


@dataclass
class AppConfig:
    """Options of the desktop shell (``[app]`` table)."""

    #: Interface of the local API/UI server. Use ``0.0.0.0`` to share the API on
    #: your network (then also set ``admin_token`` in ``[server]``!).
    api_host: str = "127.0.0.1"
    #: Port of the local server; another free port is chosen if it is busy.
    api_port: int = 8765
    #: ``system``, ``light`` or ``dark``.
    theme: str = "system"
    #: Interface language: ``en``, ``pt``, ``es``, ``fr``, ``ru`` (empty = system).
    language: str = ""
    #: Render WebGL on the CPU (SwiftShader). Use on VMs / remote desktops /
    #: old GPUs when the globe stays black.
    software_rendering: bool = False
    #: Check for stale data and download it at startup.
    check_updates_on_start: bool = True

    ENV_PREFIX = "ORBITRACK_"

    def apply_env(self) -> None:
        """Override values with ``ORBITRACK_<NAME>`` environment variables."""
        for f in fields(self):
            raw = os.environ.get(self.ENV_PREFIX + f.name.upper())
            if raw is None:
                continue
            setattr(self, f.name, _coerce(raw, type(getattr(self, f.name))))
        if self.theme not in THEMES:
            self.theme = "system"


def _coerce(raw: str, kind: type) -> Any:
    if kind is bool:
        return raw.strip().lower() in ("1", "true", "yes", "on")
    if kind is int:
        return int(raw)
    if kind is float:
        return float(raw)
    return raw


@dataclass
class DesktopConfig:
    app: AppConfig = field(default_factory=AppConfig)
    #: Raw ``[server]`` table (only keys present in the file).
    server: dict[str, Any] = field(default_factory=dict)
    path: Path | None = None

    def settings(self) -> Settings:
        """Build engine settings: env vars override the file, file overrides defaults."""
        values: dict[str, Any] = {}
        known = set(Settings.model_fields)
        for key, value in self.server.items():
            if key not in known:
                log.warning("Unknown [server] option in config.toml: %s", key)
                continue
            if key.upper() in os.environ:
                continue  # environment wins
            values[key] = value
        values.setdefault("data_dir", paths.user_dir())
        values.setdefault("static_dir", paths.web_dir())
        # Desktop users usually want a small default view.
        if "default_groups" not in values and "DEFAULT_GROUPS" not in os.environ:
            values["default_groups"] = ["stations", "visual"]
        return Settings(**values)


DEFAULT_FILE = """\
# Orbitrack Desktop configuration.
# Restart the application after editing. Environment variables override
# these values (ORBITRACK_API_PORT, CELESTRAK_GROUPS, ...).

[app]
# Local API / UI server. Keep 127.0.0.1 unless you want to share the API.
api_host = "127.0.0.1"
api_port = 8765
# system | light | dark
theme = "system"
# en | pt | es | fr | ru (empty = system language)
language = ""
# true = render the globe on the CPU (for VMs, remote desktop, old GPUs)
software_rendering = false
check_updates_on_start = true

[server]
# CelesTrak groups downloaded and refreshed automatically
# (names from https://celestrak.org/NORAD/elements/).
celestrak_groups = [
  "stations", "visual", "gps-ops", "galileo", "glo-ops",
  "beidou", "weather", "science", "amateur", "starlink",
]
# Hours between refreshes (minimum 2, per CelesTrak usage policy).
tle_refresh_hours = 12
# Groups shown on the globe the first time.
default_groups = ["stations", "visual"]
# Load the bundled demo catalog when the cache is empty.
preload_demo = true
# Base map: naturalearth (bundled, offline) | osm | custom | ion
imagery_provider = "naturalearth"
# imagery_url = "https://tile.example.org/{z}/{x}/{y}.png"
# imagery_credit = "© Example"
# Require "Authorization: Bearer <token>" for write API calls (set it if
# api_host is not 127.0.0.1).
admin_token = ""
log_level = "INFO"
"""


def load(path: Path | None = None) -> DesktopConfig:
    """Load (creating it if needed) the configuration file."""
    path = path or paths.config_file()
    if not path.exists():
        path.write_text(DEFAULT_FILE, encoding="utf-8")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError) as exc:
        log.error("Could not read %s (%s); using defaults", path, exc)
        data = {}
    app_values = {k: v for k, v in (data.get("app") or {}).items() if k in AppConfig.__dataclass_fields__}
    app = AppConfig(**app_values)
    app.apply_env()
    return DesktopConfig(app=app, server=dict(data.get("server") or {}), path=path)


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_toml_value(v) for v in value) + "]"
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def save(config: DesktopConfig) -> Path:
    """Write the configuration back (comments of the default file are not kept)."""
    path = config.path or paths.config_file()
    lines = ["# Orbitrack Desktop configuration (written by the Settings dialog).", "", "[app]"]
    lines += [f"{k} = {_toml_value(v)}" for k, v in asdict(config.app).items()]
    lines += ["", "[server]"]
    lines += [f"{k} = {_toml_value(v)}" for k, v in config.server.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
