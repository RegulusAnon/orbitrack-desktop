"""Filesystem locations for bundled resources and per-user data.

Resources (web UI, icons) live next to the code during development and in
PyInstaller's extraction folder (``sys._MEIPASS``) in a packaged build.
User data (config, cache database, logs) lives in a per-user folder:

* Windows: ``%LOCALAPPDATA%\\Orbitrack``
* macOS:   ``~/Library/Application Support/Orbitrack``
* Linux:   ``$XDG_DATA_HOME/orbitrack`` (``~/.local/share/orbitrack``)

Set ``ORBITRACK_HOME`` (or pass ``--data-dir``) to use another folder, e.g. a
USB stick for a fully portable setup.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_override: Path | None = None


def is_frozen() -> bool:
    """True when running from a PyInstaller bundle."""
    return bool(getattr(sys, "frozen", False))


def resource_root() -> Path:
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    # src/orbitrack_desktop/paths.py -> repository root
    return Path(__file__).resolve().parents[2]


def web_dir() -> Path:
    """Folder with the built web UI (index.html + Cesium assets)."""
    root = resource_root()
    return root / "web" if is_frozen() else root / "web" / "dist"


def icon_path() -> Path:
    root = resource_root()
    return root / "assets" / "orbitrack.ico" if is_frozen() else root / "packaging" / "assets" / "orbitrack.ico"


def set_user_dir(path: str | Path | None) -> None:
    global _override
    _override = Path(path).expanduser().resolve() if path else None


def user_dir() -> Path:
    if _override:
        base = _override
    elif os.environ.get("ORBITRACK_HOME"):
        base = Path(os.environ["ORBITRACK_HOME"]).expanduser()
    elif sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "Orbitrack"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "Orbitrack"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "orbitrack"
    base.mkdir(parents=True, exist_ok=True)
    return base


def config_file() -> Path:
    return user_dir() / "config.toml"


def log_file() -> Path:
    logs = user_dir() / "logs"
    logs.mkdir(exist_ok=True)
    return logs / "orbitrack.log"
