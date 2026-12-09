"""Desenha o ícone do app (uma chave pixelada sobre um disquete-LCD) e salva assets/icon.ico."""
import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

ROOT = Path(__file__).resolve().parent.parent

KEY = [
    "................",
    "................",
    "...XXXX.........",
    "..X....X........",
    ".X..XX..X.......",
    ".X.X..X.XXXXXXX.",
    ".X.X..X.XXXXXXX.",
    ".X..XX..X..X.X..",
    "..X....X...X.X..",
    "...XXXX....X....",
    "................",
    "................",
]


def draw(size: int) -> QImage:
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    s = size / 16
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#2b3140"))
    p.drawRoundedRect(QRectF(0, 0, size, size), 3 * s, 3 * s)
    p.setBrush(QColor("#020604"))
    p.drawRect(QRectF(s, s, 14 * s, 14 * s))
    for y, row in enumerate(KEY):
        for x, ch in enumerate(row):
            if ch == "X":
                p.fillRect(QRectF(x * s, (y + 2) * s, s, s), QColor("#39ff7a"))
    p.fillRect(QRectF(s, 13 * s, 14 * s, 2 * s), QColor("#ff9a1f"))
    p.end()
    return img


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    draw(256).save(str(out / "icon.ico"), "ICO")
    draw(256).save(str(out / "icon.png"), "PNG")
    print("ok", out / "icon.ico")
