#!/usr/bin/env python3
"""Render packaging/assets/orbitrack.svg into orbitrack.ico (+ a 256 px PNG).

Requires PySide6 (already a dependency) and Pillow (build dependency).
Usage: python scripts/make_icon.py
"""

from pathlib import Path

from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ASSETS = Path(__file__).resolve().parents[1] / "packaging" / "assets"


def render(size: int) -> Image.Image:
    renderer = QSvgRenderer(str(ASSETS / "orbitrack.svg"))
    image = QImage(size, size, QImage.Format.Format_RGBA8888)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    return Image.frombytes("RGBA", (size, size), bytes(image.constBits()))


def main() -> None:
    QGuiApplication([])
    big = render(256)
    big.save(ASSETS / "orbitrack.png")
    big.save(ASSETS / "orbitrack.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("Wrote", ASSETS / "orbitrack.ico")


if __name__ == "__main__":
    main()
