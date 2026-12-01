"""Tests of the desktop shell (configuration, server, bridge, dialogs)."""

from __future__ import annotations

import json
import os
import urllib.request

import pytest

from orbitrack_desktop import FOOTER_TEXT, paths
from orbitrack_desktop import config as cfg
from orbitrack_desktop.bridge import DesktopBridge
from orbitrack_desktop.server import LocalServer, free_port


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITRACK_HOME", str(tmp_path))
    paths.set_user_dir(None)
    for var in ("ORBITRACK_API_PORT", "ORBITRACK_THEME", "CELESTRAK_GROUPS"):
        monkeypatch.delenv(var, raising=False)
    return tmp_path


def test_footer_text_is_exact():
    assert FOOTER_TEXT == "Powered by Pantheon Team @ 2026"


def test_default_config_file_created_and_parsed(isolated_home):
    conf = cfg.load()
    assert (isolated_home / "config.toml").exists()
    assert conf.app.api_port == 8765 and conf.app.theme == "system"
    settings = conf.settings()
    assert settings.data_dir == isolated_home
    assert "starlink" in settings.celestrak_groups
    assert settings.default_groups == ["stations", "visual"]


def test_env_overrides_file(monkeypatch):
    conf = cfg.load()
    conf.app.api_port = 9000
    conf.server["celestrak_groups"] = ["stations"]
    cfg.save(conf)
    monkeypatch.setenv("ORBITRACK_API_PORT", "9100")
    monkeypatch.setenv("CELESTRAK_GROUPS", "gps-ops,galileo")
    conf = cfg.load()
    assert conf.app.api_port == 9100
    assert conf.settings().celestrak_groups == ["gps-ops", "galileo"]


def test_save_round_trip():
    conf = cfg.load()
    conf.app.theme = "dark"
    conf.app.software_rendering = True
    conf.server["tle_refresh_hours"] = 6.0
    conf.server["imagery_url"] = 'https://x/{z}/"q"'
    cfg.save(conf)
    again = cfg.load()
    assert again.app.theme == "dark" and again.app.software_rendering is True
    assert again.server["tle_refresh_hours"] == 6.0
    assert again.server["imagery_url"] == 'https://x/{z}/"q"'


def test_local_server_and_bridge():
    conf = cfg.load()
    settings = conf.settings()
    settings.fetch_on_startup = False
    bridge = DesktopBridge(theme="dark", language="pt")
    seen: list[str] = []
    bridge.on_theme.append(seen.append)
    server = LocalServer(settings, port=free_port(), extra_routers=[bridge.router()], start_updater=False)
    server.start()
    try:
        with urllib.request.urlopen(server.url + "/api/v1/desktop/info") as r:
            info = json.load(r)
        assert info["edition"] == "desktop" and info["footer"] == FOOTER_TEXT and info["language"] == "pt"
        req = urllib.request.Request(
            server.url + "/api/v1/desktop/theme",
            data=b'{"theme": "light"}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req).close()
        assert seen == ["light"] and bridge.theme == "light"
        with urllib.request.urlopen(server.url + "/api/v1/satellites/25544") as r:
            assert json.load(r)["name"] == "ISS (ZARYA)"
    finally:
        server.stop()


def test_busy_port_falls_back():
    import socket

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    busy = sock.getsockname()[1]
    try:
        conf = cfg.load()
        server = LocalServer(conf.settings(), port=busy, start_updater=False)
        assert server.port != busy
    finally:
        sock.close()


@pytest.fixture
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PySide6.QtWidgets")
    app = widgets.QApplication.instance() or widgets.QApplication([])
    from orbitrack_desktop.ui import theme

    theme.apply(app, "dark")
    return app


def _footer_texts(widget):
    from orbitrack_desktop.ui.widgets import Footer

    return [f.text() for f in widget.findChildren(Footer)]


def test_every_dialog_has_the_footer(qapp):
    from orbitrack_desktop.ui.dialogs import AboutDialog, SettingsDialog
    from orbitrack_desktop.ui.widgets import MessageDialog

    for dialog in (
        AboutDialog("http://127.0.0.1:8765"),
        SettingsDialog(cfg.load()),
        MessageDialog("Title", "Text"),
        MessageDialog("Title", "Question?", question=True),
    ):
        assert _footer_texts(dialog) == [FOOTER_TEXT]


def test_settings_dialog_apply(qapp):
    from orbitrack_desktop.ui.dialogs import SettingsDialog

    dialog = SettingsDialog(cfg.load())
    dialog.api_port.setValue(9999)
    dialog.groups.setText("stations, oneweb")
    conf = dialog.apply()
    assert conf.app.api_port == 9999
    assert conf.server["celestrak_groups"] == ["stations", "oneweb"]


def test_translations_complete():
    from orbitrack_desktop.ui import i18n

    english = set(i18n._EN)
    for code, table in i18n._DICTS.items():
        missing = english - set(table) - {"ok"}
        assert not missing, f"{code} is missing {sorted(missing)}"
