"""Application entry points: GUI, headless server and self-test."""

from __future__ import annotations

import argparse
import json
import logging
import logging.handlers
import os
import sys
import time
import urllib.request

from . import APP_NAME, ORG_NAME, __version__, paths
from . import config as cfg
from .bridge import DesktopBridge

log = logging.getLogger("orbitrack_desktop")

#: Chromium flags that make WebGL run on the CPU (SwiftShader via ANGLE).
SOFTWARE_GL_FLAGS = "--ignore-gpu-blocklist --enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="Orbitrack",
        description="Orbitrack Desktop – real-time satellite tracker (SGP4, CelesTrak, CesiumJS).",
    )
    p.add_argument("--version", action="version", version=f"Orbitrack Desktop {__version__}")
    p.add_argument("--data-dir", help="folder for config, cache and logs (default: per-user folder)")
    p.add_argument("--port", type=int, help="port of the local API/UI server (overrides config)")
    p.add_argument("--host", help="interface of the local server, e.g. 0.0.0.0 (overrides config)")
    p.add_argument("--software-rendering", action="store_true", help="render the globe on the CPU")
    p.add_argument(
        "--server-only", action="store_true", help="run only the local REST API (no window); stop with Ctrl+C"
    )
    p.add_argument(
        "--self-test",
        action="store_true",
        help="start the engine, check the API and the bundled UI, then exit (0 = OK)",
    )
    p.add_argument("--offline", action="store_true", help="do not download data from CelesTrak")
    p.add_argument("--debug", action="store_true", help="verbose logging")
    p.add_argument(
        "--screenshot",
        metavar="PNG",
        help="(developers) save a screenshot of the window after --screenshot-delay s and exit",
    )
    p.add_argument("--screenshot-delay", type=float, default=12.0, help=argparse.SUPPRESS)
    p.add_argument("--dev-js", help=argparse.SUPPRESS)  # JS run after each page load (docs/screenshots)
    return p.parse_args(argv)


def setup_logging(debug: bool) -> None:
    handlers: list[logging.Handler] = [
        logging.handlers.RotatingFileHandler(paths.log_file(), maxBytes=2_000_000, backupCount=3, encoding="utf-8")
    ]
    if sys.stderr is not None:  # windowed .exe has no console
        handlers.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )


def _make_server(config: cfg.DesktopConfig, args: argparse.Namespace, bridge: DesktopBridge | None):
    from .server import LocalServer

    settings = config.settings()
    if args.offline:
        settings.fetch_on_startup = False
    elif not config.app.check_updates_on_start:
        settings.fetch_on_startup = False
    routers = [bridge.router()] if bridge else []
    return LocalServer(
        settings,
        host=args.host or config.app.api_host,
        port=args.port or config.app.api_port,
        extra_routers=routers,
        start_updater=not args.offline,
    )


def run_server_only(config: cfg.DesktopConfig, args: argparse.Namespace) -> int:
    server = _make_server(config, args, DesktopBridge())
    server.start()
    print(f"Orbitrack API running at {server.url}/api/v1 (docs: {server.url}/docs). Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()
    return 0


def run_self_test(config: cfg.DesktopConfig, args: argparse.Namespace) -> int:
    """Used by CI on the packaged .exe: proves the bundle is complete."""
    args.offline = True
    server = _make_server(config, args, DesktopBridge())
    report: dict = {"version": __version__, "frozen": paths.is_frozen()}
    try:
        server.start()

        def get(path: str):
            with urllib.request.urlopen(server.url + path, timeout=20) as r:
                return r.read()

        health = json.loads(get("/api/v1/health"))
        pos = json.loads(get("/api/v1/satellites/25544/position?lat=-23.55&lon=-46.63"))
        passes = json.loads(get("/api/v1/satellites/25544/passes?lat=-23.55&lon=-46.63&days=2"))
        index = get("/").decode()
        cesium = get("/cesium/Assets/Textures/NaturalEarthII/tilemapresource.xml")
        info = json.loads(get("/api/v1/desktop/info"))
        report.update(
            satellites=health["satellites"],
            iss_altitude_km=round(pos["altitude_km"], 1),
            passes=len(passes["passes"]),
            ui_ok="Orbitrack" in index,
            cesium_ok=len(cesium) > 0,
            footer=info["footer"],
        )
        ok = health["satellites"] > 0 and 300 < pos["altitude_km"] < 500 and report["ui_ok"]
        if not args.no_gui_check:
            report["qt_webengine"] = _check_qt_imports()
            ok = ok and report["qt_webengine"]
    except Exception as exc:  # report everything, CI reads the file
        report["error"] = repr(exc)
        ok = False
    finally:
        server.stop()
    report["ok"] = ok
    text = json.dumps(report, indent=2)
    (paths.user_dir() / "self-test.json").write_text(text, encoding="utf-8")
    if sys.stdout is not None:
        print(text)
    return 0 if ok else 1


def _check_qt_imports() -> bool:
    try:
        from PySide6.QtWebEngineWidgets import QWebEngineView  # noqa: F401

        return True
    except Exception:  # pragma: no cover
        log.exception("Qt WebEngine is missing from the bundle")
        return False


def run_gui(config: cfg.DesktopConfig, args: argparse.Namespace) -> int:
    if args.software_rendering or config.app.software_rendering:
        flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
        os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = f"{flags} {SOFTWARE_GL_FLAGS}".strip()
        log.info("Software rendering enabled")

    from PySide6.QtCore import QCoreApplication, Qt
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication

    from .ui import i18n, theme
    from .ui.widgets import message
    from .ui.window import MainWindow

    QCoreApplication.setOrganizationName(ORG_NAME)
    QCoreApplication.setApplicationName(APP_NAME)
    QCoreApplication.setApplicationVersion(__version__)
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(paths.icon_path())))
    i18n.set_language(config.app.language or i18n.detect())
    bridge = DesktopBridge(theme=theme.apply(app, config.app.theme), language=i18n.current())

    try:
        server = _make_server(config, args, bridge)
        server.start()
    except Exception as exc:
        log.exception("Startup failed")
        message(None, APP_NAME, i18n.tr("startup_error", err=exc, log=paths.log_file()))
        return 1

    window = MainWindow(config, server, bridge)
    window.show()
    app.aboutToQuit.connect(server.stop)
    if args.dev_js:
        window.page.loadFinished.connect(lambda ok: ok and window.page.runJavaScript(args.dev_js))
    if args.screenshot:
        from PySide6.QtCore import QTimer

        def shoot() -> None:
            window.grab().save(args.screenshot)
            log.info("Screenshot saved to %s", args.screenshot)
            app.quit()

        QTimer.singleShot(int(args.screenshot_delay * 1000), shoot)
    return app.exec()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    args.no_gui_check = False
    if args.data_dir:
        paths.set_user_dir(args.data_dir)
    setup_logging(args.debug)
    log.info("Orbitrack Desktop %s – data folder %s", __version__, paths.user_dir())
    config = cfg.load()
    if args.server_only:
        return run_server_only(config, args)
    if args.self_test:
        return run_self_test(config, args)
    return run_gui(config, args)
