# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/) · versioning: [SemVer](https://semver.org/).

## [1.0.1] - 2026-12-01

### Fixed
- Orbit, ground track, coverage footprint and line of sight no longer blink. They were
  recreated every 20 s of simulated time (constantly when time is accelerated) and Cesium
  rebuilt them asynchronously, leaving empty frames. They are now persistent and only
  their positions are updated.

## [1.0.0] - 2026-12-01

### Added
- Windows desktop app (PySide6 + Qt WebEngine) embedding the Orbitrack engine and CesiumJS globe.
- Native menus (import TLE/OMM, data folder, theme, language, zoom, full screen, refresh data, API docs, settings, about).
- Footer “Powered by Pantheon Team @ 2026” in every window, dialog and web screen, following light/dark theme.
- Theme and language synchronised between Qt and the web UI (5 languages).
- `config.toml` + environment variables + command-line options; Settings dialog.
- Local REST API on 127.0.0.1:8765, `--server-only` and `--self-test` modes.
- Automatic WebGL failure detection with one-click restart in software rendering.
- PyInstaller spec (trimmed Qt), Inno Setup installer (5 languages), one-command `build.ps1` / `packaging/build.py`.
- CI building and self-testing the `.exe` on Windows; release workflow publishing installer, portable `.exe`, ZIP and checksums.
- READMEs in English, Portuguese, Spanish, French and Russian.
