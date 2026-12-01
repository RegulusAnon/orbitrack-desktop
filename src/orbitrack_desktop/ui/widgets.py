"""Reusable widgets. Every window/dialog of the app shows :class:`Footer`."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from .. import FOOTER_TEXT
from .i18n import tr


class Footer(QLabel):
    """The mandatory, discreet footer: ``Powered by Pantheon Team @ 2026``.

    Styled through the ``QLabel#footer`` rule of the active theme, so it follows
    light/dark mode.
    """

    def __init__(self, parent: QWidget | None = None):
        super().__init__(FOOTER_TEXT, parent)
        self.setObjectName("footer")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAccessibleName(FOOTER_TEXT)


class FooterDialog(QDialog):
    """Base dialog: content area + buttons + footer at the bottom."""

    def __init__(self, title: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(title)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.body = QWidget(self)
        self.content = QVBoxLayout(self.body)
        self.content.setContentsMargins(18, 16, 18, 12)
        outer.addWidget(self.body, 1)
        self.buttons = QDialogButtonBox(self)
        row = QHBoxLayout()
        row.setContentsMargins(18, 0, 18, 12)
        row.addWidget(self.buttons)
        outer.addLayout(row)
        self.footer = Footer(self)
        outer.addWidget(self.footer)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)


class MessageDialog(FooterDialog):
    """Replacement for QMessageBox that also carries the footer."""

    def __init__(
        self, title: str, text: str, parent: QWidget | None = None, question: bool = False, yes_text: str | None = None
    ):
        super().__init__(title, parent)
        label = QLabel(text, self)
        label.setWordWrap(True)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        label.setMinimumWidth(380)
        self.content.addWidget(label)
        if question:
            ok = self.buttons.addButton(yes_text or tr("ok"), QDialogButtonBox.ButtonRole.AcceptRole)
            ok.setDefault(True)
            self.buttons.addButton(tr("cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        else:
            self.buttons.addButton(tr("ok"), QDialogButtonBox.ButtonRole.AcceptRole).setDefault(True)


def message(parent: QWidget | None, title: str, text: str) -> None:
    MessageDialog(title, text, parent).exec()


def confirm(parent: QWidget | None, title: str, text: str, yes_text: str | None = None) -> bool:
    return MessageDialog(title, text, parent, question=True, yes_text=yes_text).exec() == QDialog.DialogCode.Accepted
