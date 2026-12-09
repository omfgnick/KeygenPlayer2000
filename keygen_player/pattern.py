"""Visão de pattern: as notas rolando como na tela de um tracker.

Clique no número de um canal para silenciá-lo (mute); clique com o botão
direito para ouvir só ele (solo). A roda do mouse rola os canais quando não
cabem todos.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .i18n import tr

COLORS = {
    "n": QColor("#e8f5d0"),   # nota
    "m": QColor("#ff6a6a"),   # nota especial (note off / cut)
    "i": QColor("#7fdcff"),   # instrumento
    "u": QColor("#39ff7a"),   # efeito de volume
    "v": QColor("#39ff7a"),   # parâmetro de volume
    "e": QColor("#ffb347"),   # efeito
    "f": QColor("#ffd98a"),   # parâmetro do efeito
    ".": QColor("#35553f"),   # vazio (discreto, mas visível)
}
BG = QColor("#020604")
ROWNUM = QColor("#6fa883")
BEAT = QColor(57, 255, 122, 14)


class PatternView(QWidget):
    mute_clicked = Signal(int)
    solo_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 200)
        self.font_ = QFont("Consolas")
        self.font_.setStyleHint(QFont.StyleHint.Monospace)
        self.font_.setPixelSize(12)
        fm = QFontMetrics(self.font_)
        self.cw = fm.horizontalAdvance("0")
        self.lh = fm.height() + 1
        self.ascent = fm.ascent()
        self.header_h = 30
        self.rownum_w = self.cw * 3 + 6
        self._engine = None
        self._pattern = -1
        self._img: QImage | None = None
        self._cell_w = 0
        self._channels = 0
        self.row = 0
        self.vu: list[float] = []
        self.mutes: list[bool] = []
        self.ch_offset = 0
        self.title = ""

    def set_engine(self, engine) -> None:
        self._engine = engine

    def reset(self, title: str = "") -> None:
        self._pattern = -1
        self._img = None
        self.ch_offset = 0
        self.title = title
        self.update()

    def set_state(self, pattern: int, row: int, vu: list[float], mutes: list[bool]) -> None:
        if pattern != self._pattern and self._engine is not None:
            self._build(pattern)
        self.row = row
        self.vu = vu
        self.mutes = mutes
        if self.isVisible():
            self.update()

    # ---- imagem da pattern ---------------------------------------------------
    def _build(self, pattern: int) -> None:
        cells = self._engine.pattern(pattern)
        self._pattern = pattern
        if not cells or not cells[0]:
            self._img = None
            return
        width_chars = max(len(c[0]) for row in cells for c in row) or 1
        self._cell_w = (width_chars + 2) * self.cw
        self._channels = len(cells[0])
        img = QImage(self._channels * self._cell_w, len(cells) * self.lh, QImage.Format.Format_RGB32)
        img.fill(BG)
        p = QPainter(img)
        p.setFont(self.font_)
        for r, row in enumerate(cells):
            y = r * self.lh
            if r % 16 == 0:
                p.fillRect(0, y, img.width(), self.lh, QColor(57, 255, 122, 22))
            elif r % 4 == 0:
                p.fillRect(0, y, img.width(), self.lh, BEAT)
            for c, (text, hl) in enumerate(row):
                x = c * self._cell_w + self.cw
                # agrupa caracteres consecutivos da mesma cor
                i = 0
                while i < len(text):
                    code = hl[i] if i < len(hl) else "."
                    j = i + 1
                    while j < len(text) and (hl[j] if j < len(hl) else ".") == code:
                        j += 1
                    col = COLORS.get(code)
                    if col is not None and text[i:j].strip():
                        p.setPen(col)
                        p.drawText(x + i * self.cw, y + self.ascent, text[i:j])
                    i = j
            # divisórias de canal
        p.setPen(QPen(QColor("#0f2216"), 1))
        for c in range(1, self._channels):
            p.drawLine(c * self._cell_w, 0, c * self._cell_w, img.height())
        p.end()
        self._img = img

    def _visible_channels(self) -> int:
        if not self._cell_w:
            return 0
        return max(1, int((self.width() - self.rownum_w) // self._cell_w))

    # ---- interação ------------------------------------------------------------
    def _channel_at(self, x: float) -> int:
        if not self._cell_w or x < self.rownum_w:
            return -1
        c = int((x - self.rownum_w) // self._cell_w) + self.ch_offset
        return c if c < self._channels else -1

    def mousePressEvent(self, e):
        if e.position().y() > self.header_h:
            return
        ch = self._channel_at(e.position().x())
        if ch < 0:
            return
        if e.button() == Qt.MouseButton.RightButton:
            self.solo_clicked.emit(ch)
        else:
            self.mute_clicked.emit(ch)

    def wheelEvent(self, e):
        vis = self._visible_channels()
        if self._channels > vis:
            step = -1 if e.angleDelta().y() > 0 else 1
            self.ch_offset = max(0, min(self._channels - vis, self.ch_offset + step))
            self.update()

    # ---- desenho ---------------------------------------------------------------
    def paintEvent(self, _e):
        p = QPainter(self)
        r = self.rect()
        p.fillRect(r, BG)
        p.setFont(self.font_)
        if self._img is None:
            p.setPen(QColor("#2fcf68"))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter,
                       tr("VISÃO DE PATTERN\n\ntoque uma faixa para ver as notas rolando\n"
                          "clique num canal = mute · botão direito = solo",
                          "PATTERN VIEW\n\nplay a track to watch the notes scroll\n"
                          "click a channel = mute · right-click = solo"))
            p.end()
            return
        vis = self._visible_channels()
        first = self.ch_offset
        last = min(self._channels, first + vis)
        body_top = self.header_h
        body_h = r.height() - body_top
        center = body_top + body_h // 2 - self.lh // 2

        # corpo: a imagem rola para manter a linha atual no centro
        src_x = first * self._cell_w
        src_w = (last - first) * self._cell_w
        dst_y = center - self.row * self.lh
        p.setClipRect(0, body_top, r.width(), body_h)
        p.drawImage(self.rownum_w, dst_y, self._img, src_x, 0, src_w, self._img.height())
        # números das linhas
        rows = self._img.height() // self.lh
        for i in range(rows):
            y = dst_y + i * self.lh
            if body_top - self.lh <= y <= r.height():
                p.setPen(QColor("#ffb347") if i == self.row else ROWNUM)
                p.drawText(4, y + self.ascent, f"{i:02d}")
        # barra da linha atual
        p.fillRect(QRectF(0, center, r.width(), self.lh), QColor(57, 255, 122, 45))
        p.setPen(QPen(QColor(57, 255, 122, 120), 1))
        p.drawLine(0, center, r.width(), center)
        p.drawLine(0, center + self.lh, r.width(), center + self.lh)
        # canais silenciados ficam escuros
        for c in range(first, last):
            if c < len(self.mutes) and self.mutes[c]:
                x = self.rownum_w + (c - first) * self._cell_w
                p.fillRect(QRectF(x, body_top, self._cell_w, body_h), QColor(0, 0, 0, 170))
        p.setClipping(False)

        # cabeçalho: número do canal + VU
        p.fillRect(0, 0, r.width(), self.header_h, QColor("#0a120c"))
        for c in range(first, last):
            x = self.rownum_w + (c - first) * self._cell_w
            muted = c < len(self.mutes) and self.mutes[c]
            v = min(1.0, self.vu[c]) if c < len(self.vu) and not muted else 0.0
            p.fillRect(QRectF(x + 3, 20, (self._cell_w - 6) * v, 6),
                       QColor("#39ff7a") if v < 0.85 else QColor("#ff9a1f"))
            p.setPen(QColor("#ff6a6a") if muted else QColor("#c4cde0"))
            label = f"CH {c + 1:02d}" + ("  MUTE" if muted else "")
            p.drawText(int(x + self.cw), 4 + self.ascent, label)
        if self._channels > vis:
            p.setPen(QColor("#9fb39a"))
            p.drawText(QRectF(0, 0, r.width() - 6, self.header_h), Qt.AlignmentFlag.AlignRight |
                       Qt.AlignmentFlag.AlignBottom, f"{first + 1}-{last}/{self._channels} ⇕")
        p.end()
