"""Light and dark Qt palettes matching the web UI colours."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication

# Same colours as web/src/styles.css
COLORS = {
    "dark": {
        "window": "#0f141e",
        "base": "#151c28",
        "alt": "#1b2433",
        "text": "#e6edf6",
        "muted": "#94a3b8",
        "accent": "#63b3ed",
        "accent_text": "#0b1220",
        "border": "#2a3445",
    },
    "light": {
        "window": "#f4f6fa",
        "base": "#ffffff",
        "alt": "#eef1f6",
        "text": "#0f172a",
        "muted": "#526073",
        "accent": "#2b6cb0",
        "accent_text": "#ffffff",
        "border": "#d5dbe5",
    },
}


def system_theme() -> str:
    hints = QGuiApplication.styleHints()
    try:
        return "dark" if hints.colorScheme() == Qt.ColorScheme.Dark else "light"
    except AttributeError:  # Qt < 6.5
        return "dark"


def resolve(theme: str) -> str:
    """Map ``system`` to the current OS scheme."""
    return system_theme() if theme == "system" else ("light" if theme == "light" else "dark")


def apply(app: QApplication, theme: str) -> str:
    """Apply the palette for ``theme`` and return the effective theme."""
    effective = resolve(theme)
    c = COLORS[effective]
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor(c["window"]))
    pal.setColor(QPalette.ColorRole.WindowText, QColor(c["text"]))
    pal.setColor(QPalette.ColorRole.Base, QColor(c["base"]))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor(c["alt"]))
    pal.setColor(QPalette.ColorRole.Text, QColor(c["text"]))
    pal.setColor(QPalette.ColorRole.Button, QColor(c["alt"]))
    pal.setColor(QPalette.ColorRole.ButtonText, QColor(c["text"]))
    pal.setColor(QPalette.ColorRole.ToolTipBase, QColor(c["base"]))
    pal.setColor(QPalette.ColorRole.ToolTipText, QColor(c["text"]))
    pal.setColor(QPalette.ColorRole.Highlight, QColor(c["accent"]))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor(c["accent_text"]))
    pal.setColor(QPalette.ColorRole.Link, QColor(c["accent"]))
    pal.setColor(QPalette.ColorRole.PlaceholderText, QColor(c["muted"]))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText, QPalette.ColorRole.ButtonText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, QColor(c["muted"]))
    app.setPalette(pal)
    app.setStyleSheet(
        f"""
        QLabel#footer {{ color: {c["muted"]}; font-size: 11px; padding: 4px 8px;
                         border-top: 1px solid {c["border"]}; }}
        QStatusBar {{ border-top: 1px solid {c["border"]}; }}
        QMenuBar {{ background: {c["window"]}; }}
        """
    )
    return effective
