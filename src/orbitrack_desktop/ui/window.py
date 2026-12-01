"""Main window: Qt WebEngine view of the Orbitrack UI plus native menus."""

from __future__ import annotations

import asyncio
import logging
import re
import sys
from pathlib import Path

from PySide6.QtCore import QByteArray, QProcess, QSettings, QUrl, Signal, Slot
from PySide6.QtGui import QAction, QActionGroup, QDesktopServices, QIcon, QKeySequence
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow

from orbitrack_core.orbit.elements import ElementParseError, parse_elements
from orbitrack_core.sources.celestrak import CelestrakError
from orbitrack_core.updater import RefreshTooSoon

from .. import APP_NAME, FOOTER_TEXT, REPO_URL, paths
from .. import config as cfg
from ..bridge import DesktopBridge
from ..server import LocalServer
from . import i18n, theme
from .dialogs import AboutDialog, SettingsDialog
from .i18n import tr
from .widgets import confirm, message

log = logging.getLogger(__name__)

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


def loading_html(effective_theme: str) -> str:
    """Splash page shown while the UI loads (also carries the footer)."""
    c = theme.COLORS[effective_theme]
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    html,body{{margin:0;height:100%;background:{c["window"]};color:{c["text"]};
    font:15px system-ui,'Segoe UI',sans-serif;display:flex;flex-direction:column}}
    main{{flex:1;display:grid;place-content:center;text-align:center;gap:12px}}
    .ring{{width:42px;height:42px;margin:auto;border:3px solid {c["border"]};
    border-top-color:{c["accent"]};border-radius:50%;animation:s 1s linear infinite}}
    @keyframes s{{to{{transform:rotate(360deg)}}}}
    footer{{font-size:11px;color:{c["muted"]};text-align:center;padding:4px;
    border-top:1px solid {c["border"]}}}</style></head><body>
    <main><div class="ring"></div><div>{tr("loading")}</div></main>
    <footer>{FOOTER_TEXT}</footer></body></html>"""


class _ExternalPage(QWebEnginePage):
    """Target for ``window.open`` / ``target=_blank``: opens the system browser."""

    def acceptNavigationRequest(self, url, nav_type, is_main_frame):  # noqa: N802 (Qt API)
        QDesktopServices.openUrl(url)
        self.deleteLater()
        return False


class OrbitrackPage(QWebEnginePage):
    """Keeps the app on the local server; other links open in the browser."""

    def __init__(self, profile: QWebEngineProfile, parent=None):
        super().__init__(profile, parent)

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame):  # noqa: N802
        if url.scheme() in ("http", "https") and url.host() not in LOCAL_HOSTS:
            QDesktopServices.openUrl(url)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)

    def createWindow(self, _type):  # noqa: N802
        return _ExternalPage(self.profile(), self)

    def javaScriptConsoleMessage(self, level, message, line, source):  # noqa: N802
        log.debug("web console [%s] %s (%s:%s)", level, message, source, line)


class MainWindow(QMainWindow):
    # Signals let callbacks from the server thread reach the GUI thread.
    themeFromWeb = Signal(str)
    languageFromWeb = Signal(str)
    webglFailed = Signal(str)
    refreshFinished = Signal(str)

    def __init__(self, config: cfg.DesktopConfig, server: LocalServer, bridge: DesktopBridge):
        super().__init__()
        self.config = config
        self.server = server
        self.bridge = bridge
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(paths.icon_path())))
        self.resize(1400, 880)

        # Persistent profile (keeps localStorage: location, groups…). Parented to
        # the application so it outlives the page, as Qt requires.
        profile = QWebEngineProfile("orbitrack", QApplication.instance())
        profile.setPersistentStoragePath(str(paths.user_dir() / "webengine"))
        profile.setCachePath(str(paths.user_dir() / "webengine-cache"))
        self.view = QWebEngineView(self)
        self.page = OrbitrackPage(profile, self.view)
        self.view.setPage(self.page)
        self.setCentralWidget(self.view)

        bridge.on_theme.append(self.themeFromWeb.emit)
        bridge.on_language.append(self.languageFromWeb.emit)
        bridge.on_webgl_error.append(self.webglFailed.emit)
        self.themeFromWeb.connect(self._on_theme_from_web)
        self.languageFromWeb.connect(self._on_language_from_web)
        self.webglFailed.connect(self._on_webgl_failed)
        self.refreshFinished.connect(lambda text: message(self, APP_NAME, tr("refresh_done", res=text)))

        self._build_menus()
        self._restore_geometry()
        self.view.setHtml(loading_html(bridge.theme))
        self.view.load(QUrl(server.url + "/"))

    # ------------------------------------------------------------------ menus
    def _build_menus(self) -> None:
        bar = self.menuBar()
        bar.clear()

        def action(text: str, slot, shortcut=None, checkable=False) -> QAction:
            act = QAction(text, self)
            if shortcut:
                act.setShortcut(QKeySequence(shortcut))
            act.setCheckable(checkable)
            act.triggered.connect(slot)
            return act

        file_menu = bar.addMenu(tr("file"))
        file_menu.addAction(action(tr("import_tle"), self.import_file, QKeySequence.StandardKey.Open))
        file_menu.addAction(action(tr("open_data_dir"), self.open_data_dir))
        file_menu.addSeparator()
        file_menu.addAction(action(tr("quit"), self.close, QKeySequence.StandardKey.Quit))

        view_menu = bar.addMenu(tr("view"))
        theme_menu = view_menu.addMenu(tr("theme"))
        group = QActionGroup(self)
        for key in cfg.THEMES:
            act = action(tr(f"theme_{key}"), lambda _=False, k=key: self.set_theme(k), checkable=True)
            act.setChecked(self.config.app.theme == key)
            group.addAction(act)
            theme_menu.addAction(act)
        lang_menu = view_menu.addMenu(tr("language"))
        lgroup = QActionGroup(self)
        for code, name in i18n.LANGUAGES.items():
            act = action(name, lambda _=False, c=code: self.set_language(c), checkable=True)
            act.setChecked(i18n.current() == code)
            lgroup.addAction(act)
            lang_menu.addAction(act)
        view_menu.addSeparator()
        view_menu.addAction(action(tr("reload"), self.view.reload, QKeySequence.StandardKey.Refresh))
        view_menu.addAction(action(tr("fullscreen"), self.toggle_fullscreen, "F11"))
        view_menu.addAction(action(tr("zoom_in"), lambda: self._zoom(0.1), QKeySequence.StandardKey.ZoomIn))
        view_menu.addAction(action(tr("zoom_out"), lambda: self._zoom(-0.1), QKeySequence.StandardKey.ZoomOut))
        view_menu.addAction(action(tr("zoom_reset"), lambda: self.view.setZoomFactor(1.0), "Ctrl+0"))

        tools = bar.addMenu(tr("tools"))
        tools.addAction(action(tr("refresh_data"), self.refresh_data, "Ctrl+R"))
        tools.addAction(action(tr("api_docs"), lambda: QDesktopServices.openUrl(QUrl(self.server.url + "/docs"))))
        tools.addSeparator()
        tools.addAction(action(tr("settings"), self.open_settings, QKeySequence.StandardKey.Preferences))

        help_menu = bar.addMenu(tr("help"))
        help_menu.addAction(action(tr("docs"), lambda: QDesktopServices.openUrl(QUrl(REPO_URL + "#readme"))))
        help_menu.addAction(action(tr("report"), lambda: QDesktopServices.openUrl(QUrl(REPO_URL + "/issues"))))
        help_menu.addSeparator()
        help_menu.addAction(action(tr("about"), self.show_about, "F1"))

    # -------------------------------------------------------- theme/language
    def _run_js(self, code: str) -> None:
        self.page.runJavaScript(f"window.orbitrackDesktop && {code}")

    def set_theme(self, key: str) -> None:
        self.config.app.theme = key
        cfg.save(self.config)
        effective = theme.apply(QApplication.instance(), key)
        self.bridge.theme = effective
        self._run_js(f"window.orbitrackDesktop.setTheme('{effective}')")

    @Slot(str)
    def _on_theme_from_web(self, effective: str) -> None:
        self.config.app.theme = effective
        cfg.save(self.config)
        theme.apply(QApplication.instance(), effective)
        self._build_menus()

    def set_language(self, code: str) -> None:
        self._apply_language(code)
        self._run_js(f"window.orbitrackDesktop.setLanguage('{code}')")

    @Slot(str)
    def _on_language_from_web(self, code: str) -> None:
        self._apply_language(code)

    def _apply_language(self, code: str) -> None:
        i18n.set_language(code)
        self.bridge.language = code
        self.config.app.language = code
        cfg.save(self.config)
        self._build_menus()

    # ---------------------------------------------------------------- actions
    def import_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            tr("import_tle").replace("&", "").rstrip("…"),
            str(Path.home()),
            "TLE / OMM (*.txt *.tle *.3le *.2le *.json *.csv);;* (*)",
        )
        if not path:
            return
        group = re.sub(r"[^A-Za-z0-9_.-]+", "-", Path(path).stem).strip("-.")[:60] or "custom"
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
            records = parse_elements(text)
            store = self.server.state.store
            if (existing := store.get_group(group)) and existing["kind"] != "custom":
                group = f"{group}-custom"
            store.ensure_group(group, kind="custom", label=Path(path).stem, category="Custom")
            n = store.upsert_elements(records, group, source="custom")
        except (ElementParseError, OSError) as exc:
            message(self, APP_NAME, tr("import_error", err=exc))
            return
        message(self, APP_NAME, tr("imported", n=n, g=group))
        self.view.reload()

    def open_data_dir(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(paths.user_dir())))

    def refresh_data(self) -> None:
        """Force-refresh every auto-refreshed CelesTrak group (2-hour minimum kept)."""
        state = self.server.state
        updater, store = state.updater, state.store

        async def run() -> dict:
            results: dict[str, str] = {}
            for g in store.list_groups():
                if g["kind"] != "celestrak" or not g["auto_refresh"]:
                    continue
                try:
                    results[g["id"]] = str(await updater.refresh_group(g["id"], force=True))
                except RefreshTooSoon:
                    results[g["id"]] = "< 2 h"
                except CelestrakError as exc:
                    results[g["id"]] = f"error: {exc}"[:120]
                await asyncio.sleep(updater.settings.fetch_delay_seconds)
            return results

        future = asyncio.run_coroutine_threadsafe(run(), state.loop)

        def done(fut) -> None:
            try:
                res = fut.result()
                text = "\n".join(f"• {k}: {v}" for k, v in res.items()) or "—"
            except Exception as exc:  # pragma: no cover - defensive
                text = str(exc)
            self.refreshFinished.emit(text)

        future.add_done_callback(done)
        self.statusBar().showMessage(tr("refresh_started"), 8000)

    def open_settings(self) -> None:
        dialog = SettingsDialog(self.config, self)
        if dialog.exec():
            path = cfg.save(dialog.apply())
            message(self, tr("settings_title"), tr("saved", path=path) + "\n\n" + tr("restart_note"))

    def show_about(self) -> None:
        AboutDialog(self.server.url, self).exec()

    def toggle_fullscreen(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def _zoom(self, delta: float) -> None:
        self.view.setZoomFactor(max(0.5, min(2.5, self.view.zoomFactor() + delta)))

    @Slot(str)
    def _on_webgl_failed(self, detail: str) -> None:
        log.warning("WebGL failure reported by the UI: %s", detail)
        if self.config.app.software_rendering:
            return  # already in software mode – nothing better to offer
        if confirm(self, tr("webgl_title"), tr("webgl_text"), tr("restart")):
            self.config.app.software_rendering = True
            cfg.save(self.config)
            restart_application(self.server)

    # ------------------------------------------------------------- lifecycle
    def _restore_geometry(self) -> None:
        geo = QSettings().value("window/geometry")
        if isinstance(geo, QByteArray):
            self.restoreGeometry(geo)

    def closeEvent(self, event):  # noqa: N802
        QSettings().setValue("window/geometry", self.saveGeometry())
        super().closeEvent(event)


def restart_application(server: LocalServer | None = None) -> None:
    """Start a new instance with the same arguments and quit this one.

    The local server is stopped first so the new instance gets the same port
    (the web UI's saved preferences are tied to the origin, port included).
    """
    if server is not None:
        server.stop()
    if getattr(sys, "frozen", False):
        program, args = sys.executable, sys.argv[1:]
    else:
        program, args = sys.executable, ["-m", "orbitrack_desktop", *sys.argv[1:]]
    QProcess.startDetached(program, args)
    QApplication.instance().quit()
