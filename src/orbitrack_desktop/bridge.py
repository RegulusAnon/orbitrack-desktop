"""Small HTTP bridge between the web UI and the Qt shell.

The web UI detects the desktop edition by calling ``GET /api/v1/desktop/info``
and reports user actions (theme toggle, WebGL failure) with POST requests.
Callbacks run on the server thread, so the Qt side connects them to signals
(which are delivered on the GUI thread).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from . import FOOTER_TEXT, __version__, paths


class ThemeBody(BaseModel):
    theme: Literal["light", "dark"]


class LanguageBody(BaseModel):
    language: Literal["en", "pt", "es", "fr", "ru"]


class ErrorBody(BaseModel):
    message: str = ""


@dataclass
class DesktopBridge:
    #: Effective theme ("light" or "dark") shown by both Qt and the web UI.
    theme: str = "dark"
    #: Interface language shared by Qt menus and the web UI.
    language: str = "en"
    on_theme: list[Callable[[str], None]] = field(default_factory=list)
    on_language: list[Callable[[str], None]] = field(default_factory=list)
    on_webgl_error: list[Callable[[str], None]] = field(default_factory=list)

    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api/v1/desktop", tags=["desktop"])

        @r.get("/info")
        def info() -> dict:
            """Identify the desktop edition and give the UI its initial state."""
            return {
                "edition": "desktop",
                "version": __version__,
                "theme": self.theme,
                "language": self.language,
                "footer": FOOTER_TEXT,
                "data_dir": str(paths.user_dir()),
            }

        @r.post("/theme")
        def set_theme(body: ThemeBody) -> dict:
            """Called by the UI when the user toggles light/dark."""
            self.theme = body.theme
            for cb in self.on_theme:
                cb(body.theme)
            return {"theme": self.theme}

        @r.post("/language")
        def set_language(body: LanguageBody) -> dict:
            """Called by the UI when the user picks another language."""
            self.language = body.language
            for cb in self.on_language:
                cb(body.language)
            return {"language": self.language}

        @r.post("/webgl-error")
        def webgl_error(body: ErrorBody) -> dict:
            """Called by the UI when the 3D globe cannot be created."""
            for cb in self.on_webgl_error:
                cb(body.message)
            return {"ok": True}

        return r
