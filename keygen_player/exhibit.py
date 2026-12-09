"""Componentes do modo exposição: trilho de salas e faixa de navegação (paradas, eras, formatos)."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .skin import ACCENT

BG = QColor("#020604")
GREEN = QColor("#39ff7a")
TEXT = QColor("#d6dfd0")
DIM = QColor("#9fb39a")
SECTION = QColor("#ffb347")


def _font(px: int, bold: bool = False, family: str = "Tahoma") -> QFont:
    f = QFont(family)
    f.setPixelSize(px)
    f.setBold(bold)
    return f


class RoomRail(QWidget):
    """Lista vertical de salas, com títulos de seção. Emite a chave da sala escolhida."""
    room_selected = Signal(str)
    ROW = 26
    HEAD = 28

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sections: list[tuple[str, list[tuple[str, str]]]] = []
        self.current = ""
        self._hover = ""
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_sections(self, sections):
        self.sections = sections
        self.setMinimumHeight(self._height())
        self.update()

    def set_current(self, key: str):
        self.current = key
        self.update()

    def _rows(self):
        y = 2
        for title, items in self.sections:
            yield ("head", title, None, QRectF(0, y, self.width(), self.HEAD))
            y += self.HEAD
            for key, label in items:
                yield ("item", label, key, QRectF(0, y, self.width(), self.ROW))
                y += self.ROW
            y += 6

    def _height(self) -> int:
        return 2 + sum(self.HEAD + self.ROW * len(items) + 6 for _t, items in self.sections)

    def _keys(self) -> list[str]:
        return [k for _t, items in self.sections for k, _l in items]

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for kind, label, key, r in self._rows():
            if kind == "head":
                p.setFont(_font(11, True))
                p.setPen(SECTION)
                p.drawText(r.adjusted(8, 8, 0, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, label)
                continue
            sel = key == self.current
            if sel:
                p.fillRect(r.adjusted(2, 1, -2, -1), QColor("#0f3a20"))
                p.fillRect(QRectF(r.left() + 2, r.top() + 1, 3, r.height() - 2), GREEN)
            elif key == self._hover:
                p.fillRect(r.adjusted(2, 1, -2, -1), QColor(57, 255, 122, 22))
            p.setFont(_font(13, sel))
            p.setPen(GREEN if sel else TEXT)
            p.drawText(r.adjusted(14, 0, -4, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)
        if self.hasFocus():
            for kind, _l, key, r in self._rows():
                if kind == "item" and key == self.current:
                    p.setPen(QPen(QColor(57, 255, 122, 140), 1, Qt.PenStyle.DotLine))
                    p.drawRect(r.adjusted(2.5, 1.5, -2.5, -1.5))
        p.end()

    def _key_at(self, pos) -> str:
        for kind, _l, key, r in self._rows():
            if kind == "item" and r.contains(pos):
                return key
        return ""

    def mouseMoveEvent(self, e):
        k = self._key_at(e.position())
        if k != self._hover:
            self._hover = k
            self.update()

    def leaveEvent(self, _e):
        self._hover = ""
        self.update()

    def mousePressEvent(self, e):
        k = self._key_at(e.position())
        if k:
            self.room_selected.emit(k)

    def keyPressEvent(self, e):
        keys = self._keys()
        if self.current in keys and e.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            i = keys.index(self.current) + (1 if e.key() == Qt.Key.Key_Down else -1)
            if 0 <= i < len(keys):
                self.room_selected.emit(keys[i])
            return
        super().keyPressEvent(e)


class RoomStrip(QWidget):
    """Faixa horizontal clicável: paradas da visita, eras da linha do tempo ou formatos.

    Cada item: {"top": texto de cima, "label": texto principal, "value": 0..1 (barra), "done": bool}.
    """
    clicked = Signal(int)
    activated = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items: list[dict] = []
        self.current = -1
        self.playing = -1
        self._hover = -1
        self.setFixedHeight(70)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_items(self, items: list[dict], current: int = -1):
        self.items = items
        self.current = current
        self.update()

    def set_current(self, i: int):
        self.current = i
        self.update()

    def set_playing(self, i: int):
        if i != self.playing:
            self.playing = i
            self.update()

    def _rect(self, i: int) -> QRectF:
        n = max(1, len(self.items))
        w = (self.width() - 8) / n
        return QRectF(4 + i * w, 4, w - 4, self.height() - 8)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), BG)
        for i, it in enumerate(self.items):
            r = self._rect(i)
            sel = i == self.current
            base = QColor("#0f3a20") if sel else (QColor(57, 255, 122, 20) if i == self._hover else QColor("#07110a"))
            p.fillRect(r, base)
            p.setPen(QPen(GREEN if sel else QColor("#1d3a26"), 1))
            p.drawRect(r.adjusted(0.5, 0.5, -0.5, -0.5))
            v = it.get("value")
            if v is not None:
                bh = (r.height() - 32) * max(0.04, min(1.0, v))
                p.fillRect(QRectF(r.left() + 6, r.bottom() - 6 - bh, 5, bh), ACCENT if sel else QColor("#2fcf68"))
            p.setFont(_font(11, True))
            p.setPen(SECTION if sel else DIM)
            top = it.get("top", "")
            if it.get("done"):
                top = "✓ " + top
            if i == self.playing:
                top = "▶ " + top
            p.drawText(r.adjusted(16, 4, -4, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, top)
            p.setFont(_font(11, sel))
            p.setPen(GREEN if sel else TEXT)
            p.drawText(r.adjusted(16, 22, -4, -4), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop |
                       Qt.TextFlag.TextWordWrap, it.get("label", ""))
        p.end()

    def _index_at(self, pos) -> int:
        for i in range(len(self.items)):
            if self._rect(i).contains(pos):
                return i
        return -1

    def mouseMoveEvent(self, e):
        i = self._index_at(e.position())
        if i != self._hover:
            self._hover = i
            self.update()
            if 0 <= i < len(self.items):
                self.setToolTip(self.items[i].get("tip", ""))

    def leaveEvent(self, _e):
        self._hover = -1
        self.update()

    def mousePressEvent(self, e):
        i = self._index_at(e.position())
        if i >= 0:
            self.clicked.emit(i)

    def mouseDoubleClickEvent(self, e):
        i = self._index_at(e.position())
        if i >= 0:
            self.activated.emit(i)
