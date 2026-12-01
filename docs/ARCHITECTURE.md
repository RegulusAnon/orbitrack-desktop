# Architecture of Orbitrack Desktop

Orbitrack Desktop is one Windows process with three layers:

1. **Qt shell** (`src/orbitrack_desktop`, PySide6): the main window, native menus and dialogs, theme and language, configuration, logging and the command line.
2. **Engine** (`src/orbitrack_core`, shared with the [web edition](https://github.com/RegulusAnon/orbitrack)): SQLite cache of OMM element sets, CelesTrak updater, SGP4/SDP4 propagation and pass prediction (python-sgp4 + Skyfield), FastAPI REST API.
3. **Globe UI** (`web/`, React + TypeScript + CesiumJS): rendered by Qt WebEngine (Chromium), propagates every visible satellite with satellite.js in a Web Worker.

## Start-up sequence (`app.py`)

1. Parse the command line, choose the data folder (`paths.py`), configure a rotating log file.
2. Load `config.toml` (`config.py`): `[app]` → `AppConfig`, `[server]` → engine `Settings`; environment variables win.
3. If software rendering is on, set Chromium flags (SwiftShader) **before** `QApplication` is created.
4. Apply the Qt palette (`ui/theme.py`), pick the language (`ui/i18n.py`).
5. Start the engine with uvicorn in a daemon thread (`server.py`) on `127.0.0.1:8765` (another free port if busy). The desktop bridge router (`bridge.py`) is mounted under `/api/v1/desktop`.
6. Show `MainWindow` (`ui/window.py`): a splash page, then the UI from the local server.

Modes: `--server-only` (API without a window), `--self-test` (used by CI on the packaged `.exe`).

## Native ↔ web synchronisation

The page talks to the shell over HTTP, the shell talks to the page with `runJavaScript`:

```
web theme toggle ──POST /api/v1/desktop/theme──▶ bridge callback (server thread)
      ▲                                              │ Qt Signal (queued to GUI thread)
      │                                              ▼
window.orbitrackDesktop.setTheme() ◀── runJavaScript ── MainWindow (View → Theme)
```

The same path is used for the language and for WebGL failures (which trigger the “restart with software rendering” dialog). The bridge avoids QWebChannel, so the UI stays a normal web app that also runs in the web edition (where `/desktop/info` returns 404 and the hooks are no-ops).

## The footer

The text `Powered by Pantheon Team @ 2026` (constant `FOOTER_TEXT` in `orbitrack_desktop/__init__.py`) appears:

- in the globe UI on every screen, including loading and error screens (`web/src/components/Footer.tsx`);
- on the native splash page (`ui/window.py: loading_html`);
- in every dialog, because all dialogs derive from `FooterDialog` (`ui/widgets.py`) – including message boxes (`MessageDialog`, used instead of `QMessageBox`).

Its colours come from the active theme (`QLabel#footer` rule in `ui/theme.py`, `--muted` in `web/src/styles.css`). `tests/test_desktop.py` checks that every dialog contains it.

## Packaging (`packaging/`)

- `orbitrack.spec` – PyInstaller: bundles `web/dist`, the demo catalog, Skyfield data and the icon; adds uvicorn/engine hidden imports; trims unused Qt modules; writes Windows version info. `ORBITRACK_ONEFILE=1` makes a single-file exe.
- `build.py` – web build → folder build → ZIP → Inno Setup installer (if `iscc` exists) → optional single file.
- `installer.iss` – per-user install (no admin), Start-menu entry, optional desktop icon, 5 wizard languages.
- CI (`.github/workflows/ci.yml`) builds and self-tests the `.exe` on every push; `release.yml` publishes installer, portable exe, ZIP and checksums for `v*` tags.

## Extension points

- **Menus / dialogs**: add actions in `MainWindow._build_menus`; derive new dialogs from `FooterDialog`; add strings to all five tables in `ui/i18n.py` (`tests/test_desktop.py::test_translations_complete` enforces it).
- **Engine features**: see the web edition's notes – new data sources in `orbitrack_core/sources`, groups/operators in `orbitrack_core/orbit/catalog.py`, endpoints in `orbitrack_core/api.py`.
- **UI**: React components in `web/src/components`, maths in `web/src/lib/orbit.ts`, strings in `web/src/i18n`.
- **Configuration**: new shell option → field in `AppConfig` (gets `ORBITRACK_<NAME>` env support automatically) + `DEFAULT_FILE` + Settings dialog.
