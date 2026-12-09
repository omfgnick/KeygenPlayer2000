"""Widgets da skin: metal escovado, LCD verde, botões chanfrados, sliders."""
from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, Signal, QPoint
from PySide6.QtGui import (QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF)
from PySide6.QtWidgets import QAbstractButton, QWidget

# Paleta da skin
METAL_HI = QColor("#5b6478")
METAL = QColor("#2b3140")
METAL_LO = QColor("#151922")
EDGE_HI = QColor("#8a94ab")
EDGE_LO = QColor("#07080b")
LCD_BG = QColor("#020604")
LCD_ON = QColor("#39ff7a")
LCD_DIM = QColor("#0d2a17")
ACCENT = QColor("#ff9a1f")
TEXT = QColor("#cdd6e8")


def mono_font(px: int, bold: bool = False) -> QFont:
    f = QFont("Consolas")
    f.setStyleHint(QFont.StyleHint.Monospace)
    f.setPixelSize(px)
    f.setBold(bold)
    return f


def small_caps_font(px: int) -> QFont:
    f = QFont("Tahoma")
    f.setPixelSize(px)
    f.setBold(True)
    f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.2)
    return f


def draw_bevel(p: QPainter, r: QRectF, sunken: bool = False, radius: float = 3.0,
               top: QColor = METAL_HI, bottom: QColor = METAL_LO) -> None:
    g = QLinearGradient(r.topLeft(), r.bottomLeft())
    if sunken:
        g.setColorAt(0, bottom.darker(130))
        g.setColorAt(1, top.darker(160))
    else:
        g.setColorAt(0, top)
        g.setColorAt(0.5, METAL)
        g.setColorAt(1, bottom)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(g)
    p.drawRoundedRect(r, radius, radius)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(EDGE_LO if not sunken else EDGE_HI, 1))
    p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)
    p.setPen(QPen(EDGE_HI if not sunken else EDGE_LO, 1))
    p.drawLine(QPointF(r.left() + radius, r.top() + 1.5), QPointF(r.right() - radius, r.top() + 1.5))


class Panel(QWidget):
    """Painel de metal com borda chanfrada e um rótulo gravado opcional."""

    def __init__(self, label: str = "", parent=None):
        super().__init__(parent)
        self.label = label

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        draw_bevel(p, r, radius=4)
        # textura escovada
        p.setPen(QPen(QColor(255, 255, 255, 7), 1))
        for y in range(int(r.top()) + 3, int(r.bottom()) - 2, 2):
            p.drawLine(int(r.left()) + 3, y, int(r.right()) - 3, y)
        if self.label:
            p.setFont(small_caps_font(10))
            p.setPen(QColor(0, 0, 0, 160))
            p.drawText(QPointF(r.left() + 9, r.top() + 13), self.label)
            p.setPen(QColor("#b4bfd8"))
            p.drawText(QPointF(r.left() + 8, r.top() + 12), self.label)
        p.end()


class TitleBar(QWidget):
    minimize = Signal()
    maximize = Signal()
    close = Signal()

    def __init__(self, title: str, parent=None, maximizable: bool = False):
        super().__init__(parent)
        self.title = title
        self.maximizable = maximizable
        self.setFixedHeight(22)
        self._drag: QPoint | None = None
        self._hover = None
        self.setMouseTracking(True)

    def _buttons(self):
        w = self.width()
        b = {"close": QRectF(w - 20, 4, 14, 14)}
        if self.maximizable:
            b["max"] = QRectF(w - 38, 4, 14, 14)
            b["min"] = QRectF(w - 56, 4, 14, 14)
        else:
            b["min"] = QRectF(w - 38, 4, 14, 14)
        return b

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        g = QLinearGradient(0, 0, 0, r.height())
        g.setColorAt(0, QColor("#3d4660"))
        g.setColorAt(1, QColor("#1a1f2c"))
        p.fillRect(r, g)
        # listras gravadas dos dois lados do título
        p.setFont(small_caps_font(10))
        fm = p.fontMetrics()
        tw = fm.horizontalAdvance(self.title)
        cx = r.width() / 2
        for y in (8, 11, 14):
            p.setPen(QPen(QColor(0, 0, 0, 150), 1))
            p.drawLine(QPointF(8, y + 1), QPointF(cx - tw / 2 - 10, y + 1))
            p.drawLine(QPointF(cx + tw / 2 + 10, y + 1), QPointF(r.width() - (64 if self.maximizable else 46), y + 1))
            p.setPen(QPen(QColor(255, 255, 255, 45), 1))
            p.drawLine(QPointF(8, y), QPointF(cx - tw / 2 - 10, y))
            p.drawLine(QPointF(cx + tw / 2 + 10, y), QPointF(r.width() - (64 if self.maximizable else 46), y))
        p.setPen(QColor(0, 0, 0))
        p.drawText(QPointF(cx - tw / 2 + 1, 16), self.title)
        p.setPen(ACCENT)
        p.drawText(QPointF(cx - tw / 2, 15), self.title)
        for name, br in self._buttons().items():
            draw_bevel(p, br, radius=2)
            p.setPen(QPen(ACCENT if self._hover == name else TEXT, 1.6))
            c = br.center()
            if name == "close":
                p.drawLine(c + QPointF(-3, -3), c + QPointF(3, 3))
                p.drawLine(c + QPointF(-3, 3), c + QPointF(3, -3))
            elif name == "max":
                p.setBrush(Qt.BrushStyle.NoBrush)
                if self.window().isMaximized():
                    p.drawRect(QRectF(c.x() - 3, c.y() - 1, 5, 5))
                    p.drawLine(c + QPointF(-1, -3), c + QPointF(4, -3))
                    p.drawLine(c + QPointF(4, -3), c + QPointF(4, 2))
                else:
                    p.drawRect(QRectF(c.x() - 3.5, c.y() - 3.5, 7, 7))
            else:
                p.drawLine(c + QPointF(-3, 3), c + QPointF(3, 3))
        p.end()

    def mousePressEvent(self, e):
        for name, br in self._buttons().items():
            if br.contains(e.position()):
                {"close": self.close, "min": self.minimize, "max": self.maximize}[name].emit()
                return
        if e.button() == Qt.MouseButton.LeftButton:
            from . import winframe
            if self.maximizable and winframe.start_move(self):
                return   # arrasto nativo: Aero Snap, Win+setas
            self._drag = e.globalPosition().toPoint() - self.window().frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(e.globalPosition().toPoint() - self._drag)
        else:
            hov = next((n for n, br in self._buttons().items() if br.contains(e.position())), None)
            if hov != self._hover:
                self._hover = hov
                self.update()

    def mouseReleaseEvent(self, _e):
        self._drag = None

    def mouseDoubleClickEvent(self, e):
        if not self.maximizable or any(br.contains(e.position()) for br in self._buttons().values()):
            return
        self.maximize.emit()


# ---------------------------------------------------------------------------
SEGMENTS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
    "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "",
}


def draw_7seg(p: QPainter, x: float, y: float, w: float, h: float, ch: str) -> None:
    t = max(2.0, w * 0.18)
    hh = h / 2
    segs = {
        "a": (x + t / 2, y, w - t, t, True), "d": (x + t / 2, y + h - t, w - t, t, True),
        "g": (x + t / 2, y + hh - t / 2, w - t, t, True),
        "f": (x, y + t / 2, t, hh - t / 2, False), "b": (x + w - t, y + t / 2, t, hh - t / 2, False),
        "e": (x, y + hh, t, hh - t / 2, False), "c": (x + w - t, y + hh, t, hh - t / 2, False),
    }
    on = SEGMENTS.get(ch, "")
    for name, (sx, sy, sw, sh, horiz) in segs.items():
        poly = QPolygonF()
        if horiz:
            poly += [QPointF(sx + t / 2, sy), QPointF(sx + sw - t / 2, sy), QPointF(sx + sw, sy + t / 2),
                     QPointF(sx + sw - t / 2, sy + t), QPointF(sx + t / 2, sy + t), QPointF(sx, sy + t / 2)]
        else:
            poly += [QPointF(sx + t / 2, sy), QPointF(sx + t, sy + t / 2), QPointF(sx + t, sy + sh - t / 2),
                     QPointF(sx + t / 2, sy + sh), QPointF(sx, sy + sh - t / 2), QPointF(sx, sy + t / 2)]
        p.setBrush(LCD_ON if name in on else LCD_DIM)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPolygon(poly)


class LcdDisplay(QWidget):
    """Visor principal: tempo em 7 segmentos, letreiro rolando, infos e VU por canal."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(96)
        self.time_text = "  :  "
        self.marquee = "KEYGEN PLAYER 2000  ***  "
        self.info = ""
        self.state = "stop"
        self.pattern = ""
        self.vu: list[float] = []
        self.bins = np.zeros(28)
        self.peaks = np.zeros(28)
        self._mx = 0.0
        self._blink = 0

    def tick(self):
        self._mx += 1.2
        self._blink = (self._blink + 1) % 30
        self.update()

    def set_marquee(self, text: str):
        if text != self.marquee:
            self.marquee = text
            self._mx = 0.0

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        draw_bevel(p, r, sunken=True, radius=3)
        lcd = r.adjusted(4, 4, -4, -4)
        p.fillRect(lcd, LCD_BG)
        # grade de pixels do LCD
        p.setPen(QPen(QColor(57, 255, 122, 10), 1))
        for yy in range(int(lcd.top()), int(lcd.bottom()), 3):
            p.drawLine(int(lcd.left()), yy, int(lcd.right()), yy)

        # ícone de estado
        sx, sy = lcd.left() + 8, lcd.top() + 10
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(LCD_ON)
        if self.state == "play":
            p.drawPolygon(QPolygonF([QPointF(sx, sy), QPointF(sx + 9, sy + 5), QPointF(sx, sy + 10)]))
        elif self.state == "pause":
            if self._blink < 20:
                p.drawRect(QRectF(sx, sy, 3, 10))
                p.drawRect(QRectF(sx + 6, sy, 3, 10))
        else:
            p.drawRect(QRectF(sx, sy, 9, 9))

        # tempo em 7 segmentos
        x = lcd.left() + 26
        dw, dh = 15, 28
        for ch in self.time_text:
            if ch == ":":
                p.setBrush(LCD_ON)
                p.drawRect(QRectF(x + 2, lcd.top() + 13, 3, 3))
                p.drawRect(QRectF(x + 2, lcd.top() + 24, 3, 3))
                x += 9
            else:
                draw_7seg(p, x, lcd.top() + 6, dw, dh, ch)
                x += dw + 4

        # analisador de espectro
        spec = QRectF(lcd.left() + 8, lcd.top() + 42, 128, lcd.height() - 48)
        n = len(self.bins)
        bw = spec.width() / n
        for i in range(n):
            v = float(min(1.0, self.bins[i]))
            h = v * spec.height()
            g = QLinearGradient(0, spec.bottom(), 0, spec.top())
            g.setColorAt(0, QColor("#1fd65f"))
            g.setColorAt(0.6, QColor("#e8ff3a"))
            g.setColorAt(1, QColor("#ff3a2a"))
            p.fillRect(QRectF(spec.left() + i * bw, spec.bottom() - h, bw - 1, h), QBrush(g))
            pk = float(min(1.0, self.peaks[i])) * spec.height()
            p.fillRect(QRectF(spec.left() + i * bw, spec.bottom() - pk - 1, bw - 1, 1.5), QColor("#d9e6ff"))

        # letreiro rolando
        mrect = QRectF(lcd.left() + 150, lcd.top() + 6, lcd.width() - 156, 16)
        p.save()
        p.setClipRect(mrect)
        p.setFont(mono_font(13, True))
        fm = p.fontMetrics()
        text = self.marquee + "   ***   "
        tw = max(1, fm.horizontalAdvance(text))
        off = self._mx % tw
        p.setPen(LCD_ON)
        xx = mrect.left() - off
        while xx < mrect.right():
            p.drawText(QPointF(xx, mrect.top() + 13), text)
            xx += tw
        p.restore()

        # linha de info
        p.setFont(mono_font(11))
        p.setPen(QColor("#2fcf68"))
        p.drawText(QRectF(lcd.left() + 150, lcd.top() + 26, lcd.width() - 156, 14),
                   Qt.AlignmentFlag.AlignLeft, self.info)
        p.drawText(QRectF(lcd.left() + 150, lcd.top() + 40, lcd.width() - 156, 14),
                   Qt.AlignmentFlag.AlignLeft, self.pattern)

        # VU por canal
        vu = self.vu[:32]
        if vu:
            vr = QRectF(lcd.left() + 150, lcd.bottom() - 26, lcd.width() - 158, 22)
            cw = vr.width() / max(8, len(vu))
            for i, v in enumerate(vu):
                h = min(1.0, v) * vr.height()
                p.fillRect(QRectF(vr.left() + i * cw, vr.bottom() - h, cw - 2, h),
                           LCD_ON if v < 0.85 else ACCENT)
                p.fillRect(QRectF(vr.left() + i * cw, vr.bottom(), cw - 2, 1), LCD_DIM)
        p.end()


class SkinSlider(QWidget):
    """Slider horizontal pintado (seek, volume, separação estéreo)."""
    moved = Signal(float)      # durante o arraste
    released = Signal(float)   # ao soltar

    def __init__(self, value: float = 0.0, label: str = "", parent=None):
        super().__init__(parent)
        self.value = value
        self.label = label
        self.setFixedHeight(16)
        self._drag = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_value(self, v: float):
        if not self._drag:
            self.value = max(0.0, min(1.0, v))
            self.update()

    def _from_x(self, x: float) -> float:
        return max(0.0, min(1.0, (x - 6) / max(1, self.width() - 12)))

    def mousePressEvent(self, e):
        self._drag = True
        self.value = self._from_x(e.position().x())
        self.moved.emit(self.value)
        self.update()

    def mouseMoveEvent(self, e):
        if self._drag:
            self.value = self._from_x(e.position().x())
            self.moved.emit(self.value)
            self.update()

    def mouseReleaseEvent(self, _e):
        if self._drag:
            self._drag = False
            self.released.emit(self.value)

    def wheelEvent(self, e):
        self.value = max(0.0, min(1.0, self.value + (0.03 if e.angleDelta().y() > 0 else -0.03)))
        self.moved.emit(self.value)
        self.released.emit(self.value)
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        groove = QRectF(6, r.height() / 2 - 3, r.width() - 12, 6)
        draw_bevel(p, groove, sunken=True, radius=3)
        fill = QRectF(groove.left(), groove.top() + 1, groove.width() * self.value, groove.height() - 2)
        g = QLinearGradient(fill.topLeft(), fill.topRight())
        g.setColorAt(0, QColor("#1a6b3a"))
        g.setColorAt(1, LCD_ON)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(g)
        p.drawRoundedRect(fill, 2, 2)
        kx = groove.left() + groove.width() * self.value
        knob = QRectF(kx - 7, 1, 14, r.height() - 2)
        draw_bevel(p, knob, radius=3, top=QColor("#9aa4bd"), bottom=QColor("#3a4152"))
        p.setPen(QPen(QColor(0, 0, 0, 120), 1))
        for dx in (-3, 0, 3):
            p.drawLine(QPointF(kx + dx, 5), QPointF(kx + dx, r.height() - 5))
        p.end()


class SkinButton(QAbstractButton):
    """Botão chanfrado com ícone vetorial ('play', 'pause', 'stop', 'prev', 'next', 'eject'…)."""

    def __init__(self, glyph: str, tip: str = "", w: int = 30, h: int = 22, parent=None,
                 checkable: bool = False, text: str = ""):
        super().__init__(parent)
        self.glyph = glyph
        self.label = text
        self.setToolTip(tip)
        self.setFixedSize(w, h)
        self.setCheckable(checkable)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._hover = False

    def enterEvent(self, _e):
        self._hover = True
        self.update()

    def leaveEvent(self, _e):
        self._hover = False
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        down = self.isDown() or self.isChecked()
        draw_bevel(p, r, sunken=down, radius=3,
                   top=QColor("#6c7690") if self._hover else METAL_HI)
        col = ACCENT if (self.isChecked() or self._hover) else TEXT
        c = r.center() + (QPointF(0.5, 0.5) if down else QPointF(0, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(col)
        s = min(r.width(), r.height()) * 0.26
        g = self.glyph

        def tri(cx, cy, size, left=False):
            d = -1 if left else 1
            return QPolygonF([QPointF(cx - d * size * .8, cy - size), QPointF(cx + d * size * .9, cy),
                              QPointF(cx - d * size * .8, cy + size)])

        if g == "play":
            p.drawPolygon(tri(c.x(), c.y(), s))
        elif g == "pause":
            p.drawRect(QRectF(c.x() - s * .9, c.y() - s, s * .6, s * 2))
            p.drawRect(QRectF(c.x() + s * .3, c.y() - s, s * .6, s * 2))
        elif g == "stop":
            p.drawRect(QRectF(c.x() - s * .85, c.y() - s * .85, s * 1.7, s * 1.7))
        elif g == "prev":
            p.drawRect(QRectF(c.x() - s * 1.5, c.y() - s, s * .4, s * 2))
            p.drawPolygon(tri(c.x() - s * .2, c.y(), s, left=True))
            p.drawPolygon(tri(c.x() + s * 1.0, c.y(), s, left=True))
        elif g == "next":
            p.drawPolygon(tri(c.x() - s * 1.0, c.y(), s))
            p.drawPolygon(tri(c.x() + s * .2, c.y(), s))
            p.drawRect(QRectF(c.x() + s * 1.1, c.y() - s, s * .4, s * 2))
        elif g == "eject":
            p.drawPolygon(QPolygonF([QPointF(c.x() - s * 1.1, c.y() + s * .2), QPointF(c.x(), c.y() - s * 1.0),
                                     QPointF(c.x() + s * 1.1, c.y() + s * .2)]))
            p.drawRect(QRectF(c.x() - s * 1.1, c.y() + s * .5, s * 2.2, s * .45))
        if self.label:
            p.setFont(small_caps_font(10))
            p.setPen(col)
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, self.label)
        p.end()


def spectrum_bins(samples: np.ndarray, n: int = 28) -> np.ndarray:
    """FFT -> n bandas logarítmicas normalizadas 0..1."""
    if samples.size < 512 or not np.any(samples):
        return np.zeros(n)
    x = samples[-2048:] * np.hanning(min(2048, samples.size))
    mag = np.abs(np.fft.rfft(x))
    freqs = np.fft.rfftfreq(x.size, 1 / 44100)
    edges = np.geomspace(40, 16000, n + 1)
    out = np.zeros(n)
    for i in range(n):
        m = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if m.any():
            out[i] = mag[m].max()
    out = np.log10(1 + out * 2.0) / 2.2
    return np.clip(out, 0, 1)
