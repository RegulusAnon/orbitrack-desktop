"""About and Settings dialogs."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QWidget,
)

from .. import APP_NAME, REPO_URL, __version__, paths
from ..config import DesktopConfig
from .i18n import tr
from .widgets import FooterDialog


class AboutDialog(FooterDialog):
    def __init__(self, api_url: str, parent: QWidget | None = None):
        super().__init__(tr("about").replace("&", ""), parent)
        head = QHBoxLayout()
        icon = QLabel(self)
        pix = QPixmap(str(paths.icon_path()))
        if not pix.isNull():
            icon.setPixmap(
                pix.scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
        head.addWidget(icon)
        title = QLabel(f"<h2 style='margin:0'>{APP_NAME}</h2>{tr('version')} {__version__}", self)
        head.addWidget(title, 1)
        self.content.addLayout(head)
        text = QLabel(tr("about_text"), self)
        text.setWordWrap(True)
        self.content.addWidget(text)
        info = QLabel(
            f"{tr('local_api')}: <a href='{api_url}/docs'>{api_url}/api/v1</a><br>"
            f"{tr('data_folder')}: {paths.user_dir()}<br>"
            f"<a href='{REPO_URL}'>{REPO_URL}</a>",
            self,
        )
        info.setOpenExternalLinks(True)
        info.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        info.setWordWrap(True)
        self.content.addWidget(info)
        self.buttons.addButton(tr("close"), QDialogButtonBox.ButtonRole.AcceptRole)
        self.setMinimumWidth(460)


class SettingsDialog(FooterDialog):
    """Edits the most common options of ``config.toml``."""

    IMAGERY = ("naturalearth", "osm", "custom", "ion")

    def __init__(self, config: DesktopConfig, parent: QWidget | None = None):
        super().__init__(tr("settings_title"), parent)
        self.config = config
        s = config.settings()
        form = QFormLayout()
        self.api_host = QComboBox(self)
        self.api_host.setEditable(True)
        self.api_host.addItems(["127.0.0.1", "0.0.0.0"])
        self.api_host.setCurrentText(config.app.api_host)
        self.api_port = QSpinBox(self)
        self.api_port.setRange(1024, 65535)
        self.api_port.setValue(config.app.api_port)
        self.software = QCheckBox(tr("software_rendering"), self)
        self.software.setChecked(config.app.software_rendering)
        self.check_updates = QCheckBox(tr("check_updates"), self)
        self.check_updates.setChecked(config.app.check_updates_on_start)
        self.groups = QLineEdit(", ".join(s.celestrak_groups), self)
        self.hours = QDoubleSpinBox(self)
        self.hours.setRange(2, 24 * 30)
        self.hours.setValue(s.tle_refresh_hours)
        self.imagery = QComboBox(self)
        self.imagery.addItems(self.IMAGERY)
        self.imagery.setCurrentText(s.imagery_provider)
        self.token = QLineEdit(s.admin_token, self)
        self.token.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)

        form.addRow(tr("api_host"), self.api_host)
        form.addRow(tr("api_port"), self.api_port)
        form.addRow(tr("admin_token"), self.token)
        form.addRow(self.software)  # checkboxes span both columns
        form.addRow(self.check_updates)
        form.addRow(tr("groups"), self.groups)
        form.addRow(tr("refresh_hours"), self.hours)
        form.addRow(tr("imagery"), self.imagery)
        self.content.addLayout(form)
        note = QLabel(tr("restart_note"), self)
        note.setEnabled(False)
        self.content.addWidget(note)
        self.buttons.addButton(tr("save"), QDialogButtonBox.ButtonRole.AcceptRole).setDefault(True)
        self.buttons.addButton(tr("cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        self.setMinimumWidth(560)

    def apply(self) -> DesktopConfig:
        """Copy the form values into the configuration object."""
        app = self.config.app
        app.api_host = self.api_host.currentText().strip() or "127.0.0.1"
        app.api_port = self.api_port.value()
        app.software_rendering = self.software.isChecked()
        app.check_updates_on_start = self.check_updates.isChecked()
        server = self.config.server
        server["celestrak_groups"] = [g.strip() for g in self.groups.text().split(",") if g.strip()]
        server["tle_refresh_hours"] = float(self.hours.value())
        server["imagery_provider"] = self.imagery.currentText()
        server["admin_token"] = self.token.text()
        return self.config
