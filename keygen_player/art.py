"""Arte procedural estilo cracktro, única para cada faixa.

Renderiza em 320x200 (a resolução clássica do modo 13h) e amplia sem
suavização para o pixel ficar visível. O efeito, a paleta e o logo vêm de
uma semente tirada do caminho da faixa, então a mesma música sempre gera a
mesma arte, e o efeito reage ao volume de cada canal.
"""
from __future__ import annotations

import hashlib
import math

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QImage, QLinearGradient, QPainter,
                           QPainterPath, QPen)
from PySide6.QtWidgets import QWidget

W, H = 320, 200

PALETTES = [
    # (cor A, cor B, cor C) para gradientes/plasma
    ((255, 60, 180), (60, 20, 140), (0, 220, 255)),
    ((255, 200, 40), (200, 40, 0), (40, 0, 60)),
    ((0, 255, 140), (0, 60, 120), (200, 255, 255)),
    ((255, 120, 0), (120, 0, 200), (255, 240, 200)),
    ((120, 160, 255), (10, 10, 60), (255, 255, 255)),
    ((255, 40, 40), (30, 0, 0), (255, 220, 120)),
    ((180, 255, 60), (20, 60, 0), (255, 255, 120)),
    ((255, 150, 220), (40, 0, 80), (120, 255, 255)),
]

EFFECTS = ["plasma", "starfield", "tunnel", "checker", "rasters"]


def _seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8", "replace")).hexdigest()[:8], 16)


def _lut(pal) -> np.ndarray:
    """Tabela de 256 cores ciclando A -> B -> C -> A, em formato 0xFFRRGGBB."""
    a, b, c = (np.array(p, dtype=np.float32) for p in pal)
    x = np.linspace(0, 1, 256, endpoint=False)[:, None]
    seg = (x * 3).astype(int)
    f = (x * 3) % 1.0
    cols = np.where(seg == 0, a + (b - a) * f, np.where(seg == 1, b + (c - b) * f, c + (a - c) * f))
    cols = cols.clip(0, 255).astype(np.uint32)
    return (0xFF000000 | (cols[:, 0] << 16) | (cols[:, 1] << 8) | cols[:, 2]).astype(np.uint32)


def _pixel_font(size: int, bold: bool = True, family: str = "Arial Black") -> QFont:
    f = QFont(family)
    f.setPixelSize(size)
    f.setBold(bold)
    f.setStyleStrategy(QFont.StyleStrategy.NoAntialias)
    return f


class CracktroArt(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(W, H)
        self._frame = np.zeros((H, W), dtype=np.uint32)
        self._img = QImage(self._frame.data, W, H, QImage.Format.Format_RGB32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self._xx, self._yy = xx, yy
        dx, dy = xx - W / 2, yy - H / 2
        self._dist = (2048.0 / (np.sqrt(dx * dx + dy * dy) + 1)).astype(np.float32)
        self._ang = (np.arctan2(dy, dx) / math.pi * 128).astype(np.float32)
        self._t = 0.0
        self._energy = 0.0
        self._vu: list[float] = []
        self._scroll_x = float(W)
        self.set_track(None)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    # ---- dados ---------------------------------------------------------------
    def set_track(self, track: dict | None, scroller: str = "") -> None:
        key = track["p"] if track else "keygen-player-2000"
        s = _seed(key)
        self._rng = np.random.default_rng(s)
        self._pal = PALETTES[s % len(PALETTES)]
        self._lut = _lut(self._pal)
        self._effect = EFFECTS[(s >> 4) % len(EFFECTS)] if track else "starfield"
        self._logo_text = (track["g"] if track else "KEYGEN PLAYER").upper()
        self._sub_text = ((track["t"].strip(" '\"") or track["r"]) if track else "2000 EDITION")
        self._scroller = scroller or "WELCOME TO KEYGEN PLAYER 2000   ·   PICK A TUNE FROM THE LIBRARY   ·   "
        self._scroll_x = float(W)
        self._scroll_total = QFontMetrics(_pixel_font(16)).horizontalAdvance(self._scroller)
        n = 220
        self._stars = np.column_stack([
            self._rng.uniform(-1, 1, n), self._rng.uniform(-1, 1, n), self._rng.uniform(0.05, 1, n)
        ]).astype(np.float32)
        self._build_logo()

    def set_levels(self, vu: list[float], energy: float) -> None:
        self._vu = vu
        self._energy = self._energy * 0.7 + energy * 0.3

    def grab_art(self, scale: int = 3) -> QImage:
        return self._compose().scaled(W * scale, H * scale, Qt.AspectRatioMode.IgnoreAspectRatio,
                                      Qt.TransformationMode.FastTransformation)

    # ---- logo -----------------------------------------------------------------
    def _build_logo(self) -> None:
        text = self._logo_text[:14]
        size = 46 if len(text) <= 7 else max(22, int(46 * 7 / len(text)))
        font = _pixel_font(size)
        img = QImage(W, size + 16, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        p.setFont(font)
        path = QPainterPath()
        fm = p.fontMetrics()
        tw = fm.horizontalAdvance(text)
        path.addText(QPointF((W - tw) / 2, size + 2), font, text)
        a, b, c = self._pal
        grad = QLinearGradient(0, 4, 0, size + 10)
        grad.setColorAt(0.0, QColor(255, 255, 255))
        grad.setColorAt(0.35, QColor(*c))
        grad.setColorAt(0.5, QColor(*b))
        grad.setColorAt(0.65, QColor(*a))
        grad.setColorAt(1.0, QColor(255, 255, 255))
        p.setPen(QPen(QColor(0, 0, 0), 3))
        p.drawPath(path.translated(2, 2))
        p.setPen(QPen(QColor(0, 0, 0), 2))
        p.setBrush(grad)
        p.drawPath(path)
        p.end()
        self._logo = img

    # ---- efeitos de fundo --------------------------------------------------
    def _bg_plasma(self, t: float) -> None:
        x, y = self._xx, self._yy
        v = (np.sin(x * 0.045 + t) + np.sin(y * 0.06 - t * 1.3)
             + np.sin((x + y) * 0.03 + t * 0.7) + np.sin(np.hypot(x - 160 + 60 * math.sin(t * .5), y - 100) * 0.05))
        idx = ((v + 4) * 32 + t * 40).astype(np.int32) & 255
        self._frame[:] = self._lut[idx]

    def _bg_tunnel(self, t: float) -> None:
        u = (self._dist + t * 60).astype(np.int32)
        v = (self._ang + t * 25).astype(np.int32)
        idx = ((u ^ v) & 255)
        shade = np.clip(1.0 - 18.0 / (self._dist + 1), 0, 1)
        col = self._lut[idx]
        r = ((col >> 16) & 255) * shade
        g = ((col >> 8) & 255) * shade
        b = (col & 255) * shade
        self._frame[:] = 0xFF000000 | (r.astype(np.uint32) << 16) | (g.astype(np.uint32) << 8) | b.astype(np.uint32)

    def _bg_checker(self, t: float) -> None:
        self._frame[:] = self._lut[(self._yy.astype(np.int32) + int(t * 20)) & 255] & 0xFF3F3F3F
        horizon = 110
        y = self._yy[horizon:] - horizon + 1
        z = 1600.0 / y
        x = (self._xx[horizon:] - W / 2) * z / 160
        cx = ((x + math.sin(t) * 40).astype(np.int32) >> 4) & 1
        cz = ((z + t * 120).astype(np.int32) >> 4) & 1
        a, b, _ = self._pal
        ca = np.uint32(0xFF000000 | (a[0] << 16) | (a[1] << 8) | a[2])
        cb = np.uint32(0xFF000000 | (b[0] << 16) | (b[1] << 8) | b[2])
        self._frame[horizon:] = np.where((cx ^ cz) == 1, ca, cb)

    def _bg_rasters(self, t: float) -> None:
        self._frame[:] = 0xFF050510
        for i in range(7):
            y0 = int(100 + 80 * math.sin(t * 1.4 + i * 0.45))
            for d in range(-7, 8):
                yy = y0 + d
                if 0 <= yy < H:
                    k = 1 - abs(d) / 8
                    col = self._lut[(i * 36 + 20) & 255]
                    r = int(((col >> 16) & 255) * k)
                    g = int(((col >> 8) & 255) * k)
                    b = int((col & 255) * k)
                    self._frame[yy, :] = 0xFF000000 | (r << 16) | (g << 8) | b

    def _bg_starfield(self, t: float) -> None:
        self._frame[:] = 0xFF000008
        s = self._stars
        s[:, 2] -= 0.012 + 0.03 * self._energy
        dead = s[:, 2] <= 0.02
        s[dead, 2] = 1.0
        sx = (s[:, 0] / s[:, 2] * 160 + 160).astype(np.int32)
        sy = (s[:, 1] / s[:, 2] * 100 + 100).astype(np.int32)
        ok = (sx >= 0) & (sx < W - 1) & (sy >= 0) & (sy < H - 1)
        bright = (255 * (1 - s[ok, 2])).clip(40, 255).astype(np.uint32)
        col = 0xFF000000 | (bright << 16) | (bright << 8) | bright
        self._frame[sy[ok], sx[ok]] = col
        big = ok & (s[:, 2] < 0.3)
        self._frame[sy[big] + 1, sx[big]] = 0xFFFFFFFF
        self._frame[sy[big], sx[big] + 1] = 0xFFFFFFFF
        # copper bars no topo e na base
        for y in range(0, 6):
            c = self._lut[(y * 20 + int(t * 50)) & 255]
            self._frame[y] = c
            self._frame[H - 1 - y] = c

    # ---- composição --------------------------------------------------------
    def _compose(self) -> QImage:
        t = self._t
        getattr(self, f"_bg_{self._effect}")(t)
        img = self._img.copy()
        p = QPainter(img)
        # barras VU nas laterais
        vu = self._vu[:16]
        if vu:
            bw = 4
            for i, v in enumerate(vu):
                h = int(min(1.0, v) * 60)
                col = QColor.fromRgb(int(self._lut[(i * 16) & 255]) & 0xFFFFFF)
                p.fillRect(2 + i * (bw + 1) if i < 8 else W - 2 - (16 - i) * (bw + 1), 150 - h, bw, h, col)
        # logo com ondulação senoidal
        logo = self._logo
        lh = logo.height()
        base_y = 18 + int(4 * math.sin(t * 2.0)) - int(self._energy * 6)
        strip = 4
        for x in range(0, W, strip):
            off = int(6 * math.sin(t * 3 + x * 0.04))
            p.drawImage(x, base_y + off, logo, x, 0, strip, lh)
        # subtítulo
        p.setFont(_pixel_font(11, True, "Verdana"))
        sub = self._sub_text[:40]
        fm = p.fontMetrics()
        sw = fm.horizontalAdvance(sub)
        p.setPen(QColor(0, 0, 0))
        p.drawText(int((W - sw) / 2) + 1, base_y + lh + 13, sub)
        p.setPen(QColor(255, 255, 255))
        p.drawText(int((W - sw) / 2), base_y + lh + 12, sub)
        # scroller senoidal na base
        p.setFont(_pixel_font(16, True, "Arial Black"))
        fm = p.fontMetrics()
        x = self._scroll_x
        a, b, c = self._pal
        total = 0
        for i, ch in enumerate(self._scroller):
            cw = fm.horizontalAdvance(ch)
            if x + cw > 0 and x < W:
                y = 182 + 7 * math.sin(t * 4 + x * 0.035)
                p.setPen(QColor(0, 0, 0))
                p.drawText(QPointF(x + 1, y + 1), ch)
                p.setPen(QColor(*c) if (i // 3) % 2 else QColor(255, 255, 255))
                p.drawText(QPointF(x, y), ch)
            x += cw
            total += cw
            if x > W:
                break
        p.end()
        return img

    def _tick(self) -> None:
        self._t += 0.033
        self._scroll_x -= 2.2
        if self._scroll_x < -self._scroll_total:
            self._scroll_x = float(W)
        self.update()

    def paintEvent(self, _e):
        img = self._compose()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        r = self.rect()
        # mantém 16:10 com tarja preta
        scale = min(r.width() / W, r.height() / H)
        w, h = W * scale, H * scale
        p.fillRect(r, QColor(0, 0, 0))
        p.drawImage(QRectF((r.width() - w) / 2, (r.height() - h) / 2, w, h), img)
        # scanlines discretas
        p.setPen(QColor(0, 0, 0, 55))
        y = (r.height() - h) / 2
        step = max(2.0, scale)
        while y < (r.height() + h) / 2:
            p.drawLine(int((r.width() - w) / 2), int(y), int((r.width() + w) / 2), int(y))
            y += step
        p.end()
