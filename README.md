<div align="center">

# 🛰️ Orbitrack Desktop

**Open-source, self-contained Windows app that tracks satellites in real time** — 3D globe and 2D map, orbits, ground tracks, pass predictions and a local REST API, in a single `.exe`.

[![CI](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RegulusAnon/orbitrack-desktop)](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)

**English** · [Português](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md)

![Orbitrack Desktop](docs/screenshot.png)

</div>

## Contents

- [Features](#features)
- [Download and install](#download-and-install)
- [Using the app](#using-the-app)
- [Configuration](#configuration)
- [Local REST API](#local-rest-api)
- [Building the .exe](#building-the-exe)
- [Running from source](#running-from-source)
- [Architecture](#architecture)
- [Data sources and accuracy](#data-sources-and-accuracy)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License and credits](#license-and-credits)

## Features

- **Interactive 3D globe / 2D map** (CesiumJS in Qt WebEngine): 3D, 2D and Columbus view, day/night shading, offline base map.
- **Real-time positions** of thousands of satellites with **SGP4/SDP4** (satellite.js in a Web Worker; python-sgp4 + Skyfield in the engine).
- For the selected satellite: **orbit**, past/future **ground track**, **coverage footprint**, line of sight to you, follow camera.
- **Details**: latitude, longitude, altitude, speed, sunlight/eclipse, period, apogee, perigee, inclination, eccentricity, element age, operator, TLE copy.
- **Your location** (device location, click on the globe or coordinates): azimuth, elevation, range and **next passes** (rise, max, set, duration) — click a pass to jump to it.
- **Time travel**: live mode, pause, fast-forward and rewind up to 1 h/s, timeline scrubbing, go to any date.
- **Search and filters** by name, NORAD ID, designator, group/category and operator.
- **Automatic data updates** from [CelesTrak](https://celestrak.org) (stations, brightest, GPS, Galileo, GLONASS, BeiDou, weather, science, amateur, Starlink… configurable), **cached locally** so the app works offline.
- **Import** TLE (2/3-line), OMM JSON/CSV files (*File → Import* or the *Data* tab) and any CelesTrak group with one click. 6-digit NORAD IDs supported (OMM).
- **Local REST API** with Swagger docs while the app is open (`http://127.0.0.1:8765/docs`), plus a headless `--server-only` mode.
- **Light/dark theme** and interface in **5 languages** (English, Português, Español, Français, Русский), synchronised between native menus and the globe UI.
- **Pre-loaded demo catalog** (57 satellites) for the very first start, even without Internet.
- **No runtime dependencies**: Python, Qt and Chromium are inside the package. Installer, portable single `.exe` or ZIP.
- Every window shows the footer **“Powered by Pantheon Team @ 2026”**.

## Download and install

Get the latest files from **[Releases](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)**:

| File | What it is |
| --- | --- |
| `Orbitrack-<version>-windows-x64-setup.exe` | **Installer** (recommended). Per-user install, no admin rights needed; Start-menu shortcut; uninstaller. Wizard available in the 5 languages. |
| `Orbitrack-<version>-windows-x64-portable.exe` | **Single file**, nothing to install. First start takes a few seconds longer (it unpacks itself to a temp folder). |
| `Orbitrack-<version>-windows-x64.zip` | Unzip anywhere (e.g. a USB stick) and run `Orbitrack.exe`. |
| `SHA256SUMS.txt` | Checksums to verify the downloads. |

Requirements: Windows 10 or 11, 64-bit, ~350 MB of disk space, a GPU with OpenGL/DirectX 11 (or enable software rendering).

> The binaries are not code-signed. Windows SmartScreen may show “Windows protected your PC”: click **More info → Run anyway**. You can always [build the .exe yourself](#building-the-exe).

User data (settings, satellite cache, logs) is stored in `%LOCALAPPDATA%\Orbitrack` and kept when you uninstall.

## Using the app

| Where | What you can do |
| --- | --- |
| **Satellites** tab | Search by name / NORAD ID / operator, toggle groups, filter by operator, click a satellite to select it. |
| **Location** tab | Use your location, pick on the globe, or type coordinates. |
| **Data** tab | Import a CelesTrak group (`oneweb`, `geo`, `iridium-NEXT`…), paste or upload TLE/OMM, refresh or delete groups. |
| **Settings** tab | Language, theme, names, day/night, orbit / ground track / footprint overlays. |
| Top bar | **Live**, simulation time (click to jump to a date), pause and time warp (◀ = backwards). |
| Bottom | Cesium clock and timeline (drag to scrub), home view, 3D/2D/Columbus. |
| Details panel | Live data, look angles, orbit, next passes, *Follow*, *Copy TLE*. |
| **File** menu | Import TLE/OMM file (`Ctrl+O`), open the data folder, quit. |
| **View** menu | Theme (system/light/dark), language, reload, full screen (`F11`), zoom. |
| **Tools** menu | Refresh satellite data now (`Ctrl+R`), local API documentation, Settings. |
| **Help** menu | Documentation, report an issue, About (`F1`). |

**Example – when will the ISS fly over me?** *Location* tab → *Use my location* (or type `-23.55`, `-46.63`) → *Satellites* tab → search `ISS` → the details panel lists the next passes; click one, then press **10×**.

**Example – import your own elements:** *File → Import TLE / OMM file…* and choose [`examples/sample-tle.txt`](examples/sample-tle.txt) — a group named after the file appears in the *Satellites* tab.

## Configuration

Settings live in `%LOCALAPPDATA%\Orbitrack\config.toml` (created with comments on first start; *Tools → Settings* edits the common ones). Restart after editing.

```toml
[app]
api_host = "127.0.0.1"      # "0.0.0.0" shares the API on your network (set admin_token!)
api_port = 8765
theme = "system"            # system | light | dark
language = ""               # en | pt | es | fr | ru ("" = Windows language)
software_rendering = false  # true for VMs / remote desktop / old GPUs
check_updates_on_start = true

[server]
celestrak_groups = ["stations", "visual", "gps-ops", "galileo", "glo-ops", "beidou", "weather", "science", "amateur", "starlink"]
tle_refresh_hours = 12      # minimum 2 (CelesTrak usage policy)
default_groups = ["stations", "visual"]
imagery_provider = "naturalearth"  # naturalearth (offline) | osm | custom | ion
admin_token = ""
```

**Environment variables** override the file: `ORBITRACK_API_PORT`, `ORBITRACK_API_HOST`, `ORBITRACK_THEME`, `ORBITRACK_LANGUAGE`, `ORBITRACK_SOFTWARE_RENDERING`, `ORBITRACK_HOME` (data folder), and every `[server]` key in upper case (`CELESTRAK_GROUPS=stations,gps-ops`, `TLE_REFRESH_HOURS=6`, …).

**Command-line options** (`Orbitrack.exe --help`):

| Option | Effect |
| --- | --- |
| `--data-dir PATH` | Use another data folder (fully portable setup). |
| `--port N`, `--host H` | Local server address. |
| `--software-rendering` | Render the globe on the CPU. |
| `--offline` | Do not contact CelesTrak. |
| `--server-only` | Headless: run only the REST API (use from a console). |
| `--self-test` | Check the engine, API and bundled UI, write `self-test.json`, exit 0/1. |
| `--debug` | Verbose log. |

## Local REST API

While Orbitrack runs (or with `--server-only`), the API is at `http://127.0.0.1:8765/api/v1` — interactive docs at `/docs`. It is the same API as the [Orbitrack web edition](https://github.com/RegulusAnon/orbitrack): positions (one or many), ground tracks, passes, element sets, search, groups, uploads.

```bash
curl "http://127.0.0.1:8765/api/v1/satellites/25544/position?lat=-23.55&lon=-46.63"
curl "http://127.0.0.1:8765/api/v1/satellites/25544/passes?lat=48.85&lon=2.35&days=3&min_elevation=20"
curl "http://127.0.0.1:8765/api/v1/positions?group=gps-ops"
curl -F group=my-sats -F file=@examples/sample-tle.txt http://127.0.0.1:8765/api/v1/elements
```

See [`docs/API.md`](docs/API.md) and the clients in [`examples/`](examples) (Python, Node.js, curl).

## Building the .exe

Build on Windows 10/11 x64 with:

| Tool | Version | Why |
| --- | --- | --- |
| [Python](https://www.python.org/downloads/) | 3.11 – 3.13 (3.12 recommended), “Add to PATH” | app + PyInstaller |
| [Node.js](https://nodejs.org/) | 20 or 22 LTS | builds the web UI (CesiumJS) |
| [Git](https://git-scm.com/) | any | clone |
| [Inno Setup 6](https://jrsoftware.org/isinfo.php) | optional | creates the installer |

**One command** (PowerShell, in the cloned folder):

```powershell
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile
```

`build.ps1` creates `.venv`, installs `requirements-build.txt`, builds the web UI, runs PyInstaller, creates the installer when Inno Setup is installed, and runs the self-test. Results in `release\`:

```
release\Orbitrack-1.0.0-windows-x64.zip            folder build, zipped
release\Orbitrack-1.0.0-windows-x64-setup.exe      installer (Inno Setup)
release\Orbitrack-1.0.0-windows-x64-portable.exe   single file (-OneFile)
dist\Orbitrack\Orbitrack.exe                       run directly
```

**Step by step** (what the script does):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
cd web; npm ci; npm run build; cd ..          # -> web\dist
pyinstaller --noconfirm packaging\orbitrack.spec               # -> dist\Orbitrack\
$env:ORBITRACK_ONEFILE=1; pyinstaller --noconfirm packaging\orbitrack.spec   # -> dist\Orbitrack.exe
iscc /DAppVersion=1.0.0 packaging\installer.iss                # -> release\…-setup.exe
dist\Orbitrack\Orbitrack.exe --self-test --data-dir %TEMP%\ot  # exit code 0 = OK
```

Notes: UPX is disabled on purpose (it breaks Qt WebEngine and triggers antivirus false positives). The spec trims unused Qt modules (Quick 3D, Charts, Multimedia…). The same `packaging/build.py` produces native builds on Linux/macOS for testing.

**Releases are automated**: pushing a tag `vX.Y.Z` runs [`.github/workflows/release.yml`](.github/workflows/release.yml) on a Windows runner, which builds the installer, portable `.exe` and ZIP, self-tests them and attaches them with checksums to a GitHub release. Every push to `main` also builds a ZIP artifact in CI.

## Running from source

```bash
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop                            # or: pip install -e . && orbitrack
pytest                                                 # tests (set QT_QPA_PLATFORM=offscreen on CI/servers)
```

For UI work, run `python -m orbitrack_desktop --server-only` and `npm run dev` in `web/` (Vite proxies `/api` to port 8000 by default: `VITE_API_PROXY=http://127.0.0.1:8765 npm run dev`).

## Architecture

```
┌──────────────────────────── Orbitrack.exe (one process) ─────────────────────────────┐
│ Qt (PySide6) main window: menus, dialogs (all with footer), theme/language          │
│   └─ QWebEngineView ──HTTP──▶ embedded server 127.0.0.1:8765 (FastAPI + uvicorn)    │
│        React UI + CesiumJS        ├─ /            built web UI (offline assets)     │
│        Web Worker: satellite.js   ├─ /api/v1      REST API (positions, passes…)     │
│                                   ├─ /api/v1/desktop  bridge (theme, language)       │
│                                   └─ orbitrack_core: SQLite cache, CelesTrak        │
│                                      updater, SGP4/Skyfield, pass prediction        │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

```
src/orbitrack_desktop/   Qt shell: app.py (CLI/startup), server.py, bridge.py, config.py, paths.py
  ui/                    window.py, dialogs.py, widgets.py (Footer), theme.py, i18n.py
src/orbitrack_core/      engine shared with the web edition: api, store, updater, orbit/, sources/
web/                     React + TypeScript + CesiumJS UI (src/components/Footer.tsx, src/lib/desktop.ts)
packaging/               orbitrack.spec (PyInstaller), build.py, installer.iss (Inno Setup), assets/
tests/                   pytest (engine, desktop shell, dialogs)
examples/  docs/  scripts/
```

More in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Data sources and accuracy

- Element sets from [CelesTrak](https://celestrak.org/NORAD/elements/) (public GP data), as OMM JSON; never re-downloaded within 2 hours ([usage policy](https://celestrak.org/usage-policy.php)).
- SGP4 is accurate to roughly a kilometre near the element epoch and degrades by a few km per day: great for visualisation and observation planning, **not** for collision avoidance.
- The demo catalog is **synthetic** (representative orbits, not real positions), marked “demo”, and replaced automatically by live data.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| Globe is black / “3D view unavailable” | Accept the offer to restart with software rendering, or set `software_rendering = true` / run `Orbitrack.exe --software-rendering`. Common on VMs and Remote Desktop. |
| SmartScreen warning | *More info → Run anyway* (unsigned open-source build), or build it yourself. |
| Antivirus flags the portable `.exe` | Known false positive for self-extracting PyInstaller apps; use the installer or ZIP, and verify the SHA-256. |
| No live data, only “demo” | Check Internet/proxy access to `celestrak.org`; see `%LOCALAPPDATA%\Orbitrack\logs\orbitrack.log`; *Tools → Refresh satellite data now*. |
| Saved location/groups disappeared | They are stored per server port; keep `api_port` fixed (another program may have been using 8765). |
| Start from scratch | Close the app and delete `%LOCALAPPDATA%\Orbitrack`. |

## Contributing

Contributions are welcome in any of the five languages — bugs, features, translations, docs. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security: [SECURITY.md](SECURITY.md).

## License and credits

[MIT License](LICENSE). Built with [PySide6/Qt](https://doc.qt.io/qtforpython/) (LGPLv3, dynamically linked), [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js), [Skyfield](https://rhodesmill.org/skyfield/), [python-sgp4](https://github.com/brandon-rhodes/python-sgp4), [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/) (MIT), [PyInstaller](https://pyinstaller.org/) and [Inno Setup](https://jrsoftware.org/isinfo.php). Base map: Natural Earth II (public domain). Orbital data: [CelesTrak](https://celestrak.org).

<div align="center"><sub>Powered by Pantheon Team @ 2026</sub></div>
