"""Janela principal do Keygen Player 2000.

Modo exposição: à esquerda, as salas do museu e do acervo; no centro, a obra
(cracktro ou pattern) com o texto de parede ao lado, a faixa de navegação da
sala e, embaixo, as obras da sala e o NFO técnico; o player fica numa barra no
rodapé.
"""
from __future__ import annotations

import random
import sys
import traceback
from html import escape
from pathlib import Path
from urllib.parse import unquote

import numpy as np
from PySide6.QtCore import QEvent, QObject, QRectF, QRunnable, QSettings, Qt, QThreadPool, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QFileDialog, QHBoxLayout, QHeaderView,
                               QLabel, QLineEdit, QStackedWidget, QTextBrowser, QTextEdit, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout, QWidget)

from . import content_en as EN
from . import i18n, lore, museum, openmpt, winframe
from .about import AboutDialog
from .art import CracktroArt
from .catalog import Catalog, cache_dir, local_track, resource
from .engine import Engine
from .exhibit import RoomRail, RoomStrip
from .i18n import pick, tr
from .pattern import PatternView
from .skin import (ACCENT, EDGE_HI, EDGE_LO, LcdDisplay, Panel, SkinButton, SkinSlider, TitleBar,
                   spectrum_bins)
from .stats import Stats

APP_TITLE = "KEYGEN PLAYER 2000"
ROLE = Qt.ItemDataRole.UserRole
NFO_WIDTH = 700   # largura máxima da linha do NFO (px), para não virar uma linha de 180 caracteres


def _nf(n: int) -> str:
    if i18n.is_en():
        return f"{n} track" if n == 1 else f"{n} tracks"
    return f"{n} faixa" if n == 1 else f"{n} faixas"


def _title(t: dict) -> str:
    return t["t"].strip(" '\"") or t["r"]


def _sentence(text: str) -> str:
    """'O PC ASSUME' -> 'O PC assume' (mantém siglas)."""
    keep = {"PC", "DRM", "P2P", "MOD", "XM", "IT", "S3M"}
    words = [w if w in keep else w.lower() for w in text.split()]
    out = " ".join(words)
    return out[:1].upper() + out[1:]


QSS = """
QWidget { color: #d6dfd0; font-family: Tahoma; font-size: 12px; }
QLineEdit {
  background: #020604; color: #39ff7a; border: 1px solid #07080b; border-top-color: #000;
  border-bottom-color: #5b6478; padding: 4px 6px; font-family: Consolas; font-size: 12px;
  selection-background-color: #39ff7a; selection-color: #000;
}
QTreeWidget, QTextBrowser {
  background: #020604; color: #39ff7a; border: 1px solid #07080b;
  border-bottom-color: #5b6478; border-right-color: #5b6478;
  font-family: Consolas; font-size: 12px; outline: 0;
  selection-background-color: #0f4a26; selection-color: #e8ffe8;
}
QTextBrowser#wall { background: #0a0f0b; color: #d6dfd0; font-family: Verdana; font-size: 13px; }
QTreeWidget::item { padding: 2px 0; }
QTreeWidget::item:hover { background: #0a2414; }
QTreeWidget::branch { background: #020604; }
QHeaderView::section {
  background: qlineargradient(y1:0, y2:1, stop:0 #4a5368, stop:1 #1b1f2a); color: #c4cde0;
  border: 0; border-right: 1px solid #07080b; padding: 3px 6px; font-family: Tahoma; font-size: 11px;
  font-weight: bold;
}
QScrollBar:vertical { background: #10131a; width: 12px; margin: 0; border-left: 1px solid #07080b; }
QScrollBar::handle:vertical {
  background: qlineargradient(x1:0, x2:1, stop:0 #8a94ab, stop:1 #3a4152); min-height: 24px;
  border: 1px solid #07080b; border-radius: 2px;
}
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: #10131a; height: 12px; border-top: 1px solid #07080b; }
QScrollBar::handle:horizontal {
  background: qlineargradient(y1:0, y2:1, stop:0 #8a94ab, stop:1 #3a4152); min-width: 24px;
  border: 1px solid #07080b; border-radius: 2px;
}
QToolTip { background: #020604; color: #39ff7a; border: 1px solid #39ff7a; font-size: 12px; }
QLabel#status { color: #aebba6; font-family: Consolas; font-size: 11px; }
QLabel#ctl { color: #c4cde0; font-family: Tahoma; font-size: 11px; font-weight: bold; }
"""


# ---------------------------------------------------------------------------
class _Signals(QObject):
    done = Signal(object, object)   # track, Path
    failed = Signal(object, str)


class DownloadJob(QRunnable):
    def __init__(self, track: dict):
        super().__init__()
        self.track = track
        self.signals = _Signals()

    def run(self):
        try:
            path = Catalog.download(self.track)
            self.signals.done.emit(self.track, path)
        except Exception as exc:  # rede fora, 404 etc.
            self.signals.failed.emit(self.track, str(exc))


class CappedBrowser(QTextBrowser):
    """QTextBrowser cuja linha nunca passa de `cap` px (texto longo em tela larga cansa a leitura)."""

    def __init__(self, cap: int, parent=None):
        super().__init__(parent)
        self.cap = cap
        self.setLineWrapMode(QTextEdit.LineWrapMode.FixedPixelWidth)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def resizeEvent(self, e):
        self.setLineWrapColumnOrWidth(max(200, min(self.cap, self.viewport().width() - 8)))
        super().resizeEvent(e)


class Frame(QWidget):
    """Moldura externa da janela sem bordas do sistema."""

    def paintEvent(self, _e):
        p = QPainter(self)
        r = QRectF(self.rect())
        p.fillRect(r, QColor("#1b1f2a"))
        if not self.isMaximized():
            p.setPen(QPen(EDGE_HI, 1))
            p.drawRect(r.adjusted(0.5, 0.5, -1.5, -1.5))
            p.setPen(QPen(EDGE_LO, 1))
            p.drawRect(r.adjusted(1.5, 1.5, -0.5, -0.5))
        p.end()


def _label(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setObjectName("ctl")
    return lab


# ---------------------------------------------------------------------------
class MainWindow(Frame):
    MUSEUM_ROOMS = ("tour", "eras", "formats", "glossary")
    ARCHIVE_ROOMS = ("classics", "games", "groups", "musicians", "mine", "local")

    def room_label(self, key: str) -> str:
        return {
            "tour": tr("▶ Visita guiada", "▶ Guided tour"), "eras": tr("Linha do tempo", "Timeline"),
            "formats": tr("Formatos", "Formats"), "glossary": tr("Glossário", "Glossary"),
            "classics": tr("★ Clássicos", "★ Classics"), "games": tr("Jogos", "Games"),
            "groups": tr("Grupos", "Groups"), "musicians": tr("Músicos", "Musicians"),
            "mine": tr("♥ Sua coleção", "♥ Your collection"), "local": tr("Arquivos locais", "Local files"),
        }[key]

    def __init__(self, catalog: Catalog | None = None):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(1080, 720)
        self.settings = QSettings("KeygenPlayer2000", "KeygenPlayer2000")

        self.catalog = catalog or Catalog()
        self.classics = self.catalog.classics()
        self.stats = Stats()
        self.local: list[dict] = [dict(t) for t in self.stats.local]
        self.tour_tracks = [self.catalog.by_path[p] for p, _, _ in museum.TOUR if p in self.catalog.by_path]
        self.tour_on = False
        self.room = "tour"
        self.sub_index = 0
        self.media = None
        self._media_state = ""
        self.engine = Engine()
        self.pool = QThreadPool.globalInstance()
        self.current: dict | None = None
        self.queue: list[dict] = []
        self.pending: dict | None = None
        self.peaks = np.zeros(28)
        self.wall_more = False
        self._wall_redo = None
        self._wall_actions: dict = {}
        self.strip_keys: list = []

        self._build()
        self._restore()
        self.select_room("tour", show=False)
        self._welcome()
        self.setAcceptDrops(True)
        winframe.enable(self)
        QTimer.singleShot(0, self._init_media)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)

    # ---- moldura nativa ------------------------------------------------------
    def nativeEvent(self, event_type, message):
        res = winframe.native_event(self, event_type, message)
        if res is not None:
            return res
        return super().nativeEvent(event_type, message)

    def toggle_max(self):
        self.showNormal() if self.isMaximized() else self.showMaximized()

    def changeEvent(self, e):
        if e.type() == QEvent.Type.WindowStateChange:
            m = 0 if self.isMaximized() else 3
            self.layout().setContentsMargins(m, m, m, m)
            self.titlebar.update()
        super().changeEvent(e)

    # ---- construção ---------------------------------------------------------
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(3, 3, 3, 3)
        root.setSpacing(0)
        self.titlebar = TitleBar(APP_TITLE, maximizable=True)
        self.titlebar.close.connect(self.close)
        self.titlebar.minimize.connect(self.showMinimized)
        self.titlebar.maximize.connect(self.toggle_max)
        root.addWidget(self.titlebar)

        body = QHBoxLayout()
        body.setContentsMargins(5, 5, 5, 3)
        body.setSpacing(6)
        root.addLayout(body, 1)

        # ---- trilho de salas
        railp = Panel(tr("SALAS", "ROOMS"))
        railp.setFixedWidth(214)
        rl = QVBoxLayout(railp)
        rl.setContentsMargins(8, 20, 8, 8)
        rl.setSpacing(6)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("buscar no acervo…", "search the archive…"))
        self.search.setToolTip(tr("Grupo, software, título, músico ou recado (Ctrl+F)",
                                  "Group, software, title, musician or message (Ctrl+F)"))
        self.search.textChanged.connect(self._on_search)
        rl.addWidget(self.search)
        self.rail = RoomRail()
        self.rail.set_sections([
            (tr("MUSEU", "MUSEUM"), [(k, self.room_label(k)) for k in self.MUSEUM_ROOMS]),
            (tr("ACERVO", "ARCHIVE"), [(k, self.room_label(k)) for k in self.ARCHIVE_ROOMS]),
        ])
        self.rail.room_selected.connect(self.select_room)
        rl.addWidget(self.rail)
        rl.addStretch(1)
        self.status = QLabel()
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        rl.addWidget(self.status)
        brow = QHBoxLayout()
        brow.setSpacing(4)
        b_about = SkinButton("", tr("Sobre e créditos (F1)", "About and credits (F1)"), w=70, h=24,
                             text=tr("SOBRE", "ABOUT"))
        b_about.clicked.connect(self.show_about)
        b_lang = SkinButton("", tr("Switch to English", "Mudar para português"), w=44, h=24,
                            text=tr("EN", "PT"))
        b_lang.clicked.connect(self.switch_language)
        brow.addWidget(b_about)
        brow.addWidget(b_lang)
        brow.addStretch(1)
        rl.addLayout(brow)
        body.addWidget(railp)

        # ---- centro
        center = QVBoxLayout()
        center.setSpacing(6)
        body.addLayout(center, 1)

        top = QHBoxLayout()
        top.setSpacing(6)
        artp = Panel(tr("A OBRA", "THE PIECE"))
        al = QVBoxLayout(artp)
        al.setContentsMargins(8, 20, 8, 8)
        al.setSpacing(4)
        self.art = CracktroArt()
        self.art.setMinimumSize(400, 250)
        self.patview = PatternView()
        self.patview.set_engine(self.engine)
        self.patview.mute_clicked.connect(self.engine.toggle_mute)
        self.patview.solo_clicked.connect(self.engine.solo)
        self.view = QStackedWidget()
        self.view.addWidget(self.art)
        self.view.addWidget(self.patview)
        al.addWidget(self.view, 1)
        arow = QHBoxLayout()
        self.b_view_art = SkinButton("", tr("Arte de cracktro gerada para cada faixa (P alterna)",
                                            "Cracktro art generated for each track (P toggles)"),
                                     w=56, h=24, checkable=True, text=tr("ARTE", "ART"))
        self.b_view_pat = SkinButton("", tr("Partitura do tracker rolando (P alterna).\n"
                                            "Clique num canal = mute · botão direito = solo",
                                            "The tracker score scrolling (P toggles).\n"
                                            "Click a channel = mute · right-click = solo"),
                                     w=72, h=24, checkable=True, text="PATTERN")
        self.b_view_art.clicked.connect(lambda: self.set_view(0))
        self.b_view_pat.clicked.connect(lambda: self.set_view(1))
        arow.addWidget(self.b_view_art)
        arow.addWidget(self.b_view_pat)
        arow.addSpacing(6)
        self.art_label = QLabel("")
        self.art_label.setObjectName("status")
        arow.addWidget(self.art_label, 1)
        b_save = SkinButton("", tr("Salvar a arte desta faixa como PNG", "Save this track's art as PNG"),
                            w=100, h=24, text=tr("SALVAR ARTE", "SAVE ART"))
        b_save.clicked.connect(self.save_art)
        arow.addWidget(b_save)
        al.addLayout(arow)
        top.addWidget(artp, 3)

        wallp = Panel(tr("TEXTO DE PAREDE", "WALL TEXT"))
        wallp.setMinimumWidth(360)
        wallp.setMaximumWidth(470)
        wl = QVBoxLayout(wallp)
        wl.setContentsMargins(8, 20, 8, 8)
        wl.setSpacing(6)
        self.wall = CappedBrowser(560)
        self.wall.setObjectName("wall")
        self.wall.setOpenLinks(False)
        self.wall.anchorClicked.connect(self._on_anchor)
        wl.addWidget(self.wall, 1)
        nav = QHBoxLayout()
        nav.setSpacing(4)
        self.b_wprev = SkinButton("prev", tr("Anterior", "Previous"), w=36, h=26)
        self.b_wmain = SkinButton("", "", w=150, h=26, text="")
        self.b_wnext = SkinButton("next", tr("Próxima", "Next"), w=36, h=26)
        self.b_wprev.clicked.connect(lambda: self._wall_do("prev"))
        self.b_wmain.clicked.connect(lambda: self._wall_do("main"))
        self.b_wnext.clicked.connect(lambda: self._wall_do("next"))
        nav.addWidget(self.b_wprev)
        nav.addWidget(self.b_wmain)
        nav.addWidget(self.b_wnext)
        nav.addStretch(1)
        wl.addLayout(nav)
        top.addWidget(wallp, 2)
        center.addLayout(top, 5)

        self.stripp = Panel("")
        sl = QVBoxLayout(self.stripp)
        sl.setContentsMargins(6, 6, 6, 6)
        self.strip = RoomStrip()
        self.strip.clicked.connect(self._on_strip)
        self.strip.activated.connect(self._on_strip_activate)
        sl.addWidget(self.strip)
        center.addWidget(self.stripp)

        bottom = QHBoxLayout()
        bottom.setSpacing(6)
        self.listp = Panel(tr("OBRAS NESTA SALA", "WORKS IN THIS ROOM"))
        ll = QVBoxLayout(self.listp)
        ll.setContentsMargins(8, 20, 8, 8)
        ll.setSpacing(4)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(3)
        self.tree.setHeaderLabels([tr("TÍTULO", "TITLE"), "RELEASE", tr("TEMPO", "TIME")])
        self.tree.setRootIsDecorated(True)
        self.tree.setUniformRowHeights(True)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        hdr = self.tree.header()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        hdr.setStretchLastSection(False)
        self.tree.setColumnWidth(0, 230)
        self.tree.setColumnWidth(2, 54)
        self.tree.itemDoubleClicked.connect(self._on_activate)
        self.tree.itemActivated.connect(self._on_activate)
        self.tree.currentItemChanged.connect(self._on_select)
        self.tree.itemExpanded.connect(self._on_expand)
        ll.addWidget(self.tree, 1)
        lrow = QHBoxLayout()
        self.list_hint = QLabel(tr("dois cliques para tocar", "double-click to play"))
        self.list_hint.setObjectName("status")
        lrow.addWidget(self.list_hint, 1)
        self.b_nfo = SkinButton("", tr("Mostrar/ocultar o NFO técnico da faixa (N)",
                                       "Show/hide the track's technical NFO (N)"),
                                w=64, h=22, checkable=True, text="NFO")
        self.b_nfo.setChecked(True)
        self.b_nfo.toggled.connect(self._set_nfo_visible)
        lrow.addWidget(self.b_nfo)
        ll.addLayout(lrow)
        bottom.addWidget(self.listp, 1)

        self.nfop = Panel(tr("NFO // FICHA E RECADOS", "NFO // RECORD AND MESSAGES"))
        nl = QVBoxLayout(self.nfop)
        nl.setContentsMargins(8, 20, 8, 8)
        self.nfo = CappedBrowser(NFO_WIDTH)
        self.nfo.setOpenLinks(False)
        self.nfo.anchorClicked.connect(self._on_anchor)
        nl.addWidget(self.nfo)
        bottom.addWidget(self.nfop, 1)
        center.addLayout(bottom, 4)

        # ---- player (rodapé)
        player = Panel("PLAYER")
        player.setFixedHeight(132)
        pl = QHBoxLayout(player)
        pl.setContentsMargins(8, 20, 8, 8)
        pl.setSpacing(10)
        self.lcd = LcdDisplay()
        self.lcd.setFixedSize(430, 104)
        pl.addWidget(self.lcd)
        ctl = QVBoxLayout()
        ctl.setSpacing(6)
        self.seek = SkinSlider()
        self.seek.released.connect(self._on_seek)
        ctl.addWidget(self.seek)

        row = QHBoxLayout()
        row.setSpacing(3)
        self.b_prev = SkinButton("prev", tr("Anterior (Z)", "Previous (Z)"), h=24)
        self.b_play = SkinButton("play", tr("Tocar (X)", "Play (X)"), h=24)
        self.b_pause = SkinButton("pause", tr("Pausar (C)", "Pause (C)"), h=24)
        self.b_stop = SkinButton("stop", tr("Parar (V)", "Stop (V)"), h=24)
        self.b_next = SkinButton("next", tr("Próxima (B)", "Next (B)"), h=24)
        self.b_open = SkinButton("eject", tr("Abrir arquivos do disco (Ctrl+O)", "Open files from disk (Ctrl+O)"),
                                 w=28, h=24)
        for b, fn in ((self.b_prev, self.prev), (self.b_play, self.play), (self.b_pause, self.pause),
                      (self.b_stop, self.stop), (self.b_next, self.next), (self.b_open, self.open_files)):
            b.clicked.connect(fn)
            row.addWidget(b)
        row.addSpacing(10)
        self.b_shuffle = SkinButton("", tr("Aleatório", "Shuffle"), w=48, h=24, checkable=True, text="SHUF")
        self.b_loop = SkinButton("", tr("Repetir faixa", "Repeat track"), w=48, h=24, checkable=True, text="LOOP")
        self.b_loop.toggled.connect(self.engine.set_loop)
        self.b_fav = SkinButton("", tr("Favoritar esta faixa (F)", "Favorite this track (F)"), w=44, h=24,
                                checkable=True, text="FAV")
        self.b_fav.clicked.connect(self.toggle_fav)
        for b in (self.b_shuffle, self.b_loop, self.b_fav):
            row.addWidget(b)
        row.addSpacing(10)
        self.b_amiga = SkinButton("", tr("Som de Amiga (A): emula o filtro e o resampler do chip Paula.\n"
                                         "Só muda módulos de Amiga (MOD de 4 canais).",
                                         "Amiga sound (A): emulates the Paula chip's filter and resampler.\n"
                                         "Only affects Amiga modules (4-channel MOD)."),
                                  w=60, h=24, checkable=True, text="AMIGA")
        self.b_amiga.toggled.connect(self.engine.set_amiga)
        self.b_sub = SkinButton("", tr("Trocar de subsong (S): alguns módulos guardam mais de uma música",
                                       "Switch subsong (S): some modules hold more than one song"),
                                w=68, h=24, text="SUB 1/1")
        self.b_sub.clicked.connect(self.next_subsong)
        self.b_sub.setEnabled(False)
        row.addWidget(self.b_amiga)
        row.addWidget(self.b_sub)
        row.addStretch(1)
        ctl.addLayout(row)

        srow = QHBoxLayout()
        srow.setSpacing(8)
        srow.addWidget(_label(tr("VEL", "SPEED")))
        self.tempo = SkinSlider(0.5)
        self.tempo.setToolTip(tr("Velocidade da música (0.5x a 2x). Perto do meio volta a 1x.",
                                 "Music speed (0.5x to 2x). Near the middle snaps back to 1x."))
        self.tempo.moved.connect(self._on_tempo)
        srow.addWidget(self.tempo, 2)
        self.tempo_lab = QLabel("1.00x")
        self.tempo_lab.setObjectName("status")
        self.tempo_lab.setFixedWidth(40)
        srow.addWidget(self.tempo_lab)
        srow.addWidget(_label("VOL"))
        self.vol = SkinSlider(0.8)
        self.vol.moved.connect(self._on_volume)
        srow.addWidget(self.vol, 3)
        srow.addWidget(_label(tr("ESTÉREO", "STEREO")))
        self.sep = SkinSlider(0.5)
        self.sep.setToolTip(tr("Separação estéreo (mods de Amiga soam melhor com menos)",
                               "Stereo separation (Amiga mods sound better with less)"))
        self.sep.moved.connect(lambda v: self.engine.set_stereo_separation(int(v * 200)))
        srow.addWidget(self.sep, 2)
        ctl.addLayout(srow)
        pl.addLayout(ctl, 1)
        prow = QHBoxLayout()
        prow.setContentsMargins(5, 0, 5, 5)
        prow.addWidget(player)
        root.addLayout(prow)

        # atalhos
        for key, fn in (("Z", self.prev), ("X", self.play), ("C", self.pause), ("V", self.stop),
                        ("B", self.next), ("Space", self.toggle), ("Ctrl+O", self.open_files),
                        ("Ctrl+F", self.search.setFocus), ("F", self.toggle_fav),
                        ("P", lambda: self.set_view(1 - self.view.currentIndex())),
                        ("A", self.b_amiga.toggle), ("S", self.next_subsong), ("F1", self.show_about),
                        ("N", self.b_nfo.toggle),
                        ("Left", lambda: self._nudge(-5)), ("Right", lambda: self._nudge(5))):
            sc = QShortcut(QKeySequence(key), self)
            sc.setContext(Qt.ShortcutContext.WindowShortcut)
            sc.activated.connect(fn)

    def _set_nfo_visible(self, on: bool):
        self.nfop.setVisible(on)

    # ---- boas-vindas ---------------------------------------------------------
    def _welcome(self):
        n, g = len(self.catalog.tracks), len(self.catalog.groups)
        if i18n.is_en():
            kicker, title = "WELCOME", "A museum of keygen and cracktro music"
            paras = [
                "From the late 90s through the 2000s, every keygen, crack and trainer came with a styled "
                "little window and a chiptune playing loud. They were tracker modules of a few KB, heirs "
                "of the Commodore 64 and Amiga cracktros and of the demoscene.",
                f"The archive has {n} tracks from {g} groups. Start with the guided tour, or walk through "
                "the rooms on the left.",
            ]
            main = "▶ START THE TOUR"
        else:
            kicker, title = "BEM-VINDO", "Museu da música de keygen e cracktro"
            paras = [
                "Entre o fim dos anos 90 e os anos 2000, todo keygen, crack e trainer vinha com uma "
                "janelinha estilizada e uma música chiptune tocando alto. Eram módulos tracker de poucos "
                "KB, herdeiros das cracktros do Commodore 64 e do Amiga e da demoscene.",
                f"O acervo tem {n} faixas de {g} grupos. Comece pela visita guiada ou percorra as salas à "
                "esquerda.",
            ]
            main = "▶ INICIAR VISITA"
        meta = tr("Atalhos: Espaço tocar/pausar · Z/B anterior/próxima · P arte/pattern · F favorito · "
                  "N NFO · F1 sobre",
                  "Shortcuts: Space play/pause · Z/B previous/next · P art/pattern · F favorite · "
                  "N NFO · F1 about")
        self._set_wall(museum.wall_html(kicker, title, paras, meta=escape(meta)),
                       {"main": (main, lambda: self.start_tour(0))}, redo=self._welcome)
        self.nfo.setHtml(
            "<div style='font-family:Consolas; color:#c8d3c0'><pre style='color:#39ff7a; font-family:Consolas; margin:0'>"
            " ╔══════════════════════════════════════════════╗\n"
            " ║  K E Y G E N   P L A Y E R   2 0 0 0  · NFO  ║\n"
            " ╚══════════════════════════════════════════════╝</pre>"
            f"<p>{tr('Aqui aparece a ficha técnica de cada faixa e os recados que os músicos escondiam nos nomes dos instrumentos.', 'This is where each track shows its technical record and the messages musicians hid in the instrument names.')}</p>"
            f"<p style='color:#9fb39a'>{tr('Motor de áudio', 'Audio engine')}: libopenmpt {openmpt.library_version()}</p></div>")

    # ---- parede (texto + botões) --------------------------------------------
    def _set_wall(self, html: str, actions: dict, redo=None):
        self.wall.setHtml(html)
        self.wall.verticalScrollBar().setValue(0)
        self._wall_actions = actions
        self._wall_redo = redo
        self.b_wprev.setVisible("prev" in actions)
        self.b_wnext.setVisible("next" in actions)
        main = actions.get("main")
        self.b_wmain.setVisible(main is not None)
        if main is not None:
            self.b_wmain.label = main[0]
            self.b_wmain.setFixedWidth(max(110, 14 + 8 * len(main[0])))
            self.b_wmain.update()

    def _wall_do(self, which: str):
        act = self._wall_actions.get(which)
        if act is None:
            return
        fn = act[1] if isinstance(act, tuple) else act
        fn()

    def _play_list(self, tracks: list[dict]):
        if tracks:
            self.tour_on = False
            self.queue = list(tracks)
            self.start(random.choice(tracks) if self.b_shuffle.isChecked() else tracks[0])

    def show_room_intro(self, key: str):
        kicker, title, text = museum.room_intro(key)
        actions: dict = {}
        meta = ""
        if key == "tour":
            done = len(self.stats.tour_done)
            meta = tr(f"Você já visitou {done} de {len(museum.TOUR)} paradas.",
                      f"You have visited {done} of {len(museum.TOUR)} stops.")
            actions["main"] = (tr("▶ INICIAR VISITA", "▶ START THE TOUR"), lambda: self.start_tour(0))
        elif key == "eras":
            meta = museum.era_stats([t for v in self.catalog.eras.values() for t in v]).split("<br>")[0]
        elif key == "classics":
            actions["main"] = (tr("▶ TOCAR CLÁSSICOS", "▶ PLAY CLASSICS"), lambda: self._play_list(self.classics))
        elif key == "mine":
            meta = self._collection_meta()
        elif key == "local":
            actions["main"] = (tr("⏏ ABRIR ARQUIVOS", "⏏ OPEN FILES"), self.open_files)
        self._set_wall(museum.wall_html(kicker, title, [text], meta=meta), actions,
                       redo=lambda: self.show_room_intro(key))

    def _collection_meta(self) -> str:
        st = self.stats
        explored = 100 * len(st.plays) / max(1, len(self.catalog.tracks))
        top = [f"{n}× {escape(_title(t))}" for p, n in st.top(5) if (t := self._resolve(p))]
        lines = [tr(f"Faixas ouvidas: <span class='v'>{len(st.plays)}</span> · plays: {sum(st.plays.values())} · "
                    f"favoritas: {len(st.favorites)}",
                    f"Tracks heard: <span class='v'>{len(st.plays)}</span> · plays: {sum(st.plays.values())} · "
                    f"favorites: {len(st.favorites)}"),
                 tr(f"Visita guiada: {len(st.tour_done)}/{len(museum.TOUR)} · acervo explorado: {explored:.1f}%",
                    f"Guided tour: {len(st.tour_done)}/{len(museum.TOUR)} · archive explored: {explored:.1f}%")]
        if top:
            lines.append(tr("Mais tocadas: ", "Most played: ") + " · ".join(top))
        return "<br>".join(lines)

    def show_tour_stop(self, i: int):
        if not 0 <= i < len(self.tour_tracks):
            return
        title, text = museum.tour_stop(i)
        t = self.tour_tracks[i]
        era = museum.era_of(t.get("_year"))
        era_lbl = next((museum.era_label(e) for e in museum.ERAS if e["key"] == era), "")
        kicker = f"{tr('PARADA', 'STOP')} {i + 1}/{len(self.tour_tracks)}" + (f" · {era_lbl}" if era_lbl else "")
        who = " & ".join(t.get("mu", [])) or (t["cr"][0] if t.get("cr") else "")
        meta = escape(f"♪ {_title(t)}{' · ' + who if who else ''} · {t['g']} · {t['r']}")
        actions = {"main": (tr("▶ OUVIR ESTA PARADA", "▶ PLAY THIS STOP"), lambda: self.start_tour(i))}
        if i > 0:
            actions["prev"] = lambda: self.show_tour_stop(i - 1)
        if i < len(self.tour_tracks) - 1:
            actions["next"] = lambda: self.show_tour_stop(i + 1)
        self._set_wall(museum.wall_html(kicker, title, [text], meta=meta), actions,
                       redo=lambda: self.show_tour_stop(i))
        if self.room == "tour":
            self.strip.set_current(i)
        self.nfo.setHtml(lore.nfo_html(t, self.catalog))

    def show_era(self, key: str):
        idx = next((n for n, e in enumerate(museum.ERAS) if e["key"] == key), -1)
        if idx < 0:
            return
        era = museum.ERAS[idx]
        tracks = self.catalog.eras.get(key, [])
        paras = [museum.era_lead(era)]
        if self.wall_more:
            paras = museum.era_text(era)
        actions = {"main": (tr("▶ OUVIR ESTA ERA", "▶ PLAY THIS ERA"), lambda: self._play_list(tracks))}
        if idx > 0:
            actions["prev"] = lambda: self._pick_era(museum.ERAS[idx - 1]["key"])
        if idx < len(museum.ERAS) - 1:
            actions["next"] = lambda: self._pick_era(museum.ERAS[idx + 1]["key"])
        self._set_wall(museum.wall_html(museum.era_label(era), museum.era_title(era), paras,
                                        meta=museum.era_stats(tracks), more=not self.wall_more),
                       actions, redo=lambda: self.show_era(key))

    def _pick_era(self, key: str):
        """Escolhe uma era: mostra o texto e lista as faixas dela."""
        self.wall_more = False
        if self.room != "eras":
            self.select_room("eras", show=False)
        i = next((n for n, e in enumerate(museum.ERAS) if e["key"] == key), -1)
        self.strip.set_current(i)
        self.show_era(key)
        self._fill_tracks(self.catalog.eras.get(key, []), year=True)

    def _format_tracks(self, ext: str) -> list[dict]:
        exts = ("fc13", "fc14") if ext == "fc14" else (ext,)
        return [t for x in exts for t in self.catalog.formats.get(x, [])]

    def show_format(self, ext: str):
        title, text = museum.format_room(ext)
        tracks = self._format_tracks(ext)
        actions = {"main": (tr("▶ OUVIR EXEMPLOS", "▶ PLAY EXAMPLES"), lambda: self._play_list(tracks))}
        self._set_wall(museum.wall_html(tr("SALA DOS FORMATOS", "FORMATS ROOM"), title, [text],
                                        meta=museum.format_stats(ext, tracks)),
                       actions, redo=lambda: self.show_format(ext))

    def show_term(self, term: str):
        if term not in museum.GLOSSARY:
            return
        self._set_wall(museum.wall_html(tr("GLOSSÁRIO", "GLOSSARY"), museum.term_name(term),
                                        [museum.term_def(term)], extra=museum.related_terms(term)),
                       {}, redo=lambda: self.show_term(term))

    def show_track(self, t: dict):
        ckey = t.get("classic", "")
        note = pick(lore.CLASSIC_NOTES.get(ckey), EN.CLASSIC_NOTES, ckey)
        group_bio = pick(lore.GROUPS.get(t["g"]), EN.GROUPS, t["g"])
        info = lore.kind_info(t.get("k") or "")
        paras = [note or group_bio or (info[1] if info else "")]
        extra_paras = []
        if note and group_bio:
            extra_paras.append(group_bio)
        if info and paras[0] != info[1]:
            extra_paras.append(info[1])
        for m in t.get("mu") or []:
            bio = pick(lore.MUSICIANS.get(m), EN.MUSICIANS, m)
            if bio:
                extra_paras.append(bio)
        if self.wall_more:
            paras += extra_paras
        if not paras[0]:
            paras = [tr("Ainda não há texto de curadoria para esta faixa. Veja ao lado os dados gravados "
                        "dentro do arquivo e os recados nos instrumentos.",
                        "There is no curator's text for this track yet. See the data stored inside the "
                        "file and the messages in the instruments.")] + paras[1:]
        who = ", ".join(t.get("mu") or t.get("cr") or []) or tr("autor não identificado", "unidentified author")
        bits = [who]
        if t.get("_year"):
            bits.append(str(t["_year"]))
        bits.append(f"{t['x'].upper()} · {lore.fmt_time(t['d'])}")
        kicker = f"{t['g']} · {lore.kind_label(t.get('k') or '')}"
        queue = self._visible_tracks(self.tree.currentItem()) if self.tree.currentItem() else [t]
        actions = {"main": (tr("▶ TOCAR", "▶ PLAY"), lambda: (self._set_queue(queue), self.start(t)))}
        self._set_wall(museum.wall_html(kicker, _title(t), paras, meta=escape(" · ".join(bits)),
                                        more=bool(extra_paras) and not self.wall_more),
                       actions, redo=lambda: self.show_track(t))

    def _set_queue(self, q: list[dict]):
        self.tour_on = False
        self.queue = list(q)

    def show_group(self, name: str, tracks: list[dict]):
        st = lore.group_stats(tracks)
        bio = pick(lore.GROUPS.get(name), EN.GROUPS, name)
        mus = ", ".join(m for m, _ in st["mus"].most_common(5))
        text = bio or tr(f"Grupo com {_nf(len(tracks))} no acervo. Ainda não há texto de curadoria sobre ele.",
                         f"A group with {_nf(len(tracks))} in the archive. There is no curator's text "
                         f"about it yet.")
        meta = f"<span class='v'>{_nf(len(tracks))}</span>" + (
            f"<br>{tr('Músicos', 'Musicians')}: {escape(mus)}" if mus else "")
        self._set_wall(museum.wall_html(tr("GRUPO", "GROUP"), name, [text], meta=meta),
                       {"main": (tr("▶ OUVIR O GRUPO", "▶ PLAY GROUP"), lambda: self._play_list(tracks))},
                       redo=lambda: self.show_group(name, tracks))

    def show_musician(self, name: str, tracks: list[dict]):
        bio = pick(lore.MUSICIANS.get(name), EN.MUSICIANS, name)
        groups = ", ".join(sorted({t["g"] for t in tracks})[:6])
        text = bio or tr(f"Aparece em {_nf(len(tracks))} do acervo, segundo os créditos gravados nos arquivos.",
                         f"Appears in {_nf(len(tracks))} of the archive, according to the credits stored "
                         f"in the files.")
        meta = f"<span class='v'>{_nf(len(tracks))}</span><br>{tr('Grupos', 'Groups')}: {escape(groups)}"
        self._set_wall(museum.wall_html(tr("MÚSICO", "MUSICIAN"), name, [text], meta=meta),
                       {"main": (tr("▶ OUVIR", "▶ PLAY"), lambda: self._play_list(tracks))},
                       redo=lambda: self.show_musician(name, tracks))

    # ---- salas ---------------------------------------------------------------
    def select_room(self, key: str, show: bool = True):
        self.room = key
        self.rail.set_current(key)
        self.wall_more = False
        if self.search.text().strip():
            self.search.blockSignals(True)
            self.search.clear()
            self.search.blockSignals(False)
        self.listp.label = (tr("PARADAS DA VISITA", "TOUR STOPS") if key == "tour" else
                            tr("OBRAS NESTA SALA", "WORKS IN THIS ROOM"))
        self.listp.update()
        self._fill_list(key)
        self._setup_strip(key)
        if show:
            self.show_room_intro(key)
        self._update_status()

    def _setup_strip(self, key: str):
        cat = self.catalog
        items, keys, label = [], [], ""
        if key == "tour":
            label = tr("PARADAS · clique para ler, dois cliques para ouvir",
                       "STOPS · click to read, double-click to listen")
            for i, t in enumerate(self.tour_tracks):
                items.append({"top": f"{i + 1:02d}", "label": museum.tour_stop(i)[0],
                              "done": t["p"] in self.stats.tour_done, "tip": _title(t)})
                keys.append(i)
        elif key == "eras":
            label = tr("ERAS · clique para entrar na sala", "ERAS · click to enter the room")
            top = max(len(v) for v in cat.eras.values()) or 1
            for e in museum.ERAS:
                lbl = museum.era_label(e)
                items.append({"top": lbl.split(" · ")[0], "label": _sentence(lbl.split(" · ")[-1]),
                              "value": len(cat.eras.get(e["key"], [])) / top,
                              "tip": _nf(len(cat.eras.get(e["key"], [])))})
                keys.append(e["key"])
        elif key == "formats":
            label = tr("FORMATOS · clique para entrar na sala", "FORMATS · click to enter the room")
            counts = {ext: len(self._format_tracks(ext)) for ext, _t, _x in museum.FORMAT_ROOM}
            top = max(counts.values()) or 1
            for ext, _t, _x in museum.FORMAT_ROOM:
                if counts[ext]:
                    title = museum.format_room(ext)[0]
                    items.append({"top": title.split(" · ")[0], "label": title.split(" · ")[-1],
                                  "value": counts[ext] / top, "tip": _nf(counts[ext])})
                    keys.append(ext)
        self.strip_keys = keys
        self.strip.set_items(items, -1)
        self.stripp.label = label
        self.stripp.setContentsMargins(0, 12, 0, 0)
        self.stripp.setVisible(bool(items))
        self.stripp.update()
        self.strip.set_playing(self._playing_stop())

    def _playing_stop(self) -> int:
        if self.room == "tour" and self.tour_on and self.current is not None:
            return next((i for i, x in enumerate(self.tour_tracks) if x is self.current), -1)
        return -1

    def _on_strip(self, i: int):
        if not 0 <= i < len(self.strip_keys):
            return
        k = self.strip_keys[i]
        self.wall_more = False
        if self.room == "tour":
            self.show_tour_stop(k)
            it = self.tree.topLevelItem(k + 1)
            if it is not None:
                self.tree.blockSignals(True)
                self.tree.setCurrentItem(it)
                self.tree.blockSignals(False)
        elif self.room == "eras":
            self._pick_era(k)
        elif self.room == "formats":
            self.strip.set_current(i)
            self.show_format(k)
            self._fill_tracks(self._format_tracks(k))

    def _on_strip_activate(self, i: int):
        if not 0 <= i < len(self.strip_keys):
            return
        k = self.strip_keys[i]
        if self.room == "tour":
            self.start_tour(k)
        elif self.room == "eras":
            self._play_list(self.catalog.eras.get(k, []))
        elif self.room == "formats":
            self._play_list(self._format_tracks(k))

    # ---- lista de obras ------------------------------------------------------
    def _track_item(self, t: dict, parent=None) -> QTreeWidgetItem:
        title = t["t"].strip(" '\"") or tr("(sem título)", "(untitled)")
        it = QTreeWidgetItem([("● " if Catalog.is_cached(t) else "○ ") + title, t["r"],
                              lore.fmt_time(t["d"])])
        it.setData(0, ROLE, t)
        it.setToolTip(0, f"{t['g']} · {t['r']}\n{', '.join(t.get('mu', [])) or ''}")
        it.setForeground(2, QColor("#2fcf68"))
        if parent is not None:
            parent.addChild(it)
        return it

    def _folder_item(self, name: str, tracks: list[dict], page: tuple | None = None) -> QTreeWidgetItem:
        it = QTreeWidgetItem([name, _nf(len(tracks)), ""])
        it.setForeground(0, ACCENT)
        it.setData(0, ROLE, None)
        it.setData(1, ROLE, tracks)
        if page is not None:
            it.setData(2, ROLE, page)
        it.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
        return it

    def _add_wide(self, it: QTreeWidgetItem, text: str):
        it.setText(0, text)
        it.setText(1, "")
        self.tree.addTopLevelItem(it)
        it.setFirstColumnSpanned(True)

    def _tour_item(self, i: int, t: dict) -> QTreeWidgetItem:
        title = museum.tour_stop(i)[0]
        it = self._track_item(t)
        done = t["p"] in self.stats.tour_done
        it.setText(0, f"{'✓' if done else '·'} {i + 1:02d} {title}")
        it.setText(1, f"{_title(t)} · {t['g']}")
        it.setForeground(0, QColor("#39ff7a") if done else ACCENT)
        it.setData(2, ROLE, ("tour", i))
        return it

    def _fill_tracks(self, tracks: list[dict], year: bool = False):
        self.tree.clear()
        self.tree.setUpdatesEnabled(False)
        for t in tracks:
            it = self._track_item(t)
            if year and t.get("_year"):
                it.setText(1, f"{t['_year']} · {t['g']} · {t['r']}")
            else:
                it.setText(1, f"{t['g']} · {t['r']}")
            self.tree.addTopLevelItem(it)
        self.tree.setUpdatesEnabled(True)
        self.list_hint.setText(f"{_nf(len(tracks))} · {tr('dois cliques para tocar', 'double-click to play')}")

    def _fill_list(self, key: str):
        self.tree.clear()
        self.tree.setUpdatesEnabled(False)
        cat = self.catalog
        try:
            if key == "tour":
                start = QTreeWidgetItem([tr("▶ INICIAR VISITA GUIADA", "▶ START THE GUIDED TOUR"),
                                         f"{len(self.tour_tracks)} {tr('paradas', 'stops')}", ""])
                start.setForeground(0, QColor("#39ff7a"))
                start.setData(2, ROLE, ("tour_start",))
                self.tree.addTopLevelItem(start)
                for i, t in enumerate(self.tour_tracks):
                    self.tree.addTopLevelItem(self._tour_item(i, t))
            elif key == "eras":
                for e in museum.ERAS:
                    lst = cat.eras.get(e["key"], [])
                    self._add_wide(self._folder_item(museum.era_label(e), lst, ("era", e["key"])),
                                   f"{museum.era_label(e)}  ·  {_nf(len(lst))}")
            elif key == "formats":
                known = set()
                for ext, _t, _x in museum.FORMAT_ROOM:
                    title = museum.format_room(ext)[0]
                    known.update(("fc13", "fc14") if ext == "fc14" else (ext,))
                    lst = self._format_tracks(ext)
                    if lst:
                        self._add_wide(self._folder_item(title, lst, ("format", ext)), f"{title}  ·  {_nf(len(lst))}")
                rest = [t for x, lst in cat.formats.items() if x not in known for t in lst]
                if rest:
                    other = tr("OUTROS FORMATOS", "OTHER FORMATS")
                    self._add_wide(self._folder_item(other, rest), f"{other}  ·  {_nf(len(rest))}")
            elif key == "glossary":
                for term in museum.GLOSSARY:
                    text = museum.term_def(term)
                    it = QTreeWidgetItem([museum.term_name(term), text[:80] + ("…" if len(text) > 80 else ""), ""])
                    it.setForeground(0, QColor("#7fdcff"))
                    it.setData(2, ROLE, ("term", term))
                    it.setToolTip(1, text)
                    self.tree.addTopLevelItem(it)
            elif key == "classics":
                for t in self.classics:
                    self.tree.addTopLevelItem(self._track_item(t))
            elif key == "games":
                for label, lst in cat.games.items():
                    if lst:
                        name = pick(label, EN.SECTIONS, label)
                        self.tree.addTopLevelItem(self._folder_item(name, lst, ("section", name)))
            elif key == "groups":
                for g in sorted(cat.groups, key=lambda x: (not x[0].isalpha(), x.lower())):
                    self.tree.addTopLevelItem(self._folder_item(g, cat.groups[g], ("group", g)))
            elif key == "musicians":
                for m, lst in sorted(cat.musicians.items(), key=lambda kv: -len(kv[1])):
                    self.tree.addTopLevelItem(self._folder_item(m, lst, ("musician", m)))
            elif key == "mine":
                favs = [t for t in map(self._resolve, self.stats.favorites) if t]
                top = [t for t in (self._resolve(p) for p, _ in self.stats.top()) if t]
                hist = [t for t in (self._resolve(h["p"]) for h in self.stats.history) if t]
                for label, lst, kind in ((tr("♥ FAVORITOS", "♥ FAVORITES"), favs, "favs"),
                                         (tr("▲ MAIS TOCADAS", "▲ MOST PLAYED"), top, "top"),
                                         (tr("⟲ HISTÓRICO", "⟲ HISTORY"), hist, "hist")):
                    it = self._folder_item(label, lst, ("mine", kind))
                    self.tree.addTopLevelItem(it)
                    if kind == "favs" and lst:
                        it.setExpanded(True)
            else:
                for t in self.local:
                    self.tree.addTopLevelItem(self._track_item(t))
        finally:
            self.tree.setUpdatesEnabled(True)
        hints = {"tour": tr("clique para ler · dois cliques para ouvir", "click to read · double-click to listen"),
                 "glossary": tr("clique num termo para ler", "click a term to read it")}
        self.list_hint.setText(hints.get(key, tr("dois cliques para tocar", "double-click to play")))

    def _resolve(self, path: str) -> dict | None:
        t = self.catalog.by_path.get(path)
        if t is None:
            t = next((x for x in self.local if x["p"] == path), None)
        return t

    def _on_expand(self, item: QTreeWidgetItem):
        if item.childCount() == 0:
            page = item.data(2, ROLE) or ("",)
            for t in item.data(1, ROLE) or []:
                child = self._track_item(t, item)
                if page[0] == "era":
                    child.setText(1, f"{t['_year']} · {t['r']}")
                elif tuple(page) == ("mine", "top"):
                    child.setText(1, f"{self.stats.plays.get(t['p'], 0)}× · {t['r']}")

    def _on_search(self, text: str):
        q = text.strip()
        if len(q) < 2:
            if not q:
                self._fill_list(self.room)
                self._setup_strip(self.room)
            return
        res = self.catalog.search(q) + [t for t in self.local if q.lower() in
                                        (t["g"] + t["r"] + t["t"]).lower()]
        self.stripp.setVisible(False)
        self._fill_tracks(res[:1500])
        kicker, title, text_ = museum.room_intro("search")
        self._set_wall(museum.wall_html(kicker, f"“{q}”", [text_],
                                        meta=tr(f"{len(res)} resultado(s)", f"{len(res)} result(s)")),
                       {"main": (tr("▶ TOCAR RESULTADOS", "▶ PLAY RESULTS"), lambda: self._play_list(res[:1500]))}
                       if res else {})

    def _visible_tracks(self, item: QTreeWidgetItem | None) -> list[dict]:
        if item is None:
            return []
        parent = item.parent()
        if parent is not None:
            return list(parent.data(1, ROLE) or [])
        out = []
        for i in range(self.tree.topLevelItemCount()):
            t = self.tree.topLevelItem(i).data(0, ROLE)
            if t:
                out.append(t)
        return out

    def _on_select(self, item: QTreeWidgetItem | None, _prev=None):
        if item is None:
            return
        self.wall_more = False
        page = item.data(2, ROLE)
        if page:
            kind = page[0]
            if kind == "tour":
                self.show_tour_stop(page[1])
            elif kind == "tour_start":
                self.show_room_intro("tour")
            elif kind == "era":
                self.strip.set_current(next((n for n, e in enumerate(museum.ERAS) if e["key"] == page[1]), -1))
                self.show_era(page[1])
            elif kind == "format":
                self.strip.set_current(self.strip_keys.index(page[1]) if page[1] in self.strip_keys else -1)
                self.show_format(page[1])
            elif kind == "term":
                self.show_term(page[1])
            elif kind == "group":
                self.show_group(page[1], item.data(1, ROLE) or [])
            elif kind == "musician":
                self.show_musician(page[1], item.data(1, ROLE) or [])
            elif kind in ("mine", "section"):
                self.show_room_intro("mine" if kind == "mine" else "games")
            return
        t = item.data(0, ROLE)
        if t:
            self.show_track(t)
            self.nfo.setHtml(lore.nfo_html(t, self.catalog))
            self.nfo.verticalScrollBar().setValue(0)

    def _on_activate(self, item: QTreeWidgetItem, _col: int = 0):
        page = item.data(2, ROLE) or ("",)
        if page[0] == "tour_start":
            self.start_tour(0)
            return
        if page[0] == "tour":
            self.start_tour(page[1])
            return
        t = item.data(0, ROLE)
        if not t:
            return
        self.tour_on = False
        self.queue = self._visible_tracks(item)
        self.start(t)

    def _on_anchor(self, url: QUrl):
        s = url.toString()
        if s == "museu:more":
            self.wall_more = True
            if self._wall_redo:
                self._wall_redo()
        elif s == "museu:tour":
            self.select_room("tour", show=False)
            self.start_tour(0)
        elif s.startswith("museu:term/"):
            self.show_term(unquote(s[len("museu:term/"):]))
        elif s.startswith("museu:era/"):
            self._pick_era(s[len("museu:era/"):])
        elif url.scheme() in ("http", "https"):
            QDesktopServices.openUrl(url)

    def start_tour(self, i: int):
        if not self.tour_tracks:
            return
        if self.room != "tour":
            self.select_room("tour", show=False)
        self.tour_on = True
        self.queue = list(self.tour_tracks)
        self.show_tour_stop(i)
        self.start(self.tour_tracks[i])

    def _update_status(self):
        cached = sum(1 for _ in cache_dir().rglob("*") if _.is_file())
        self.status.setText(tr(f"{len(self.catalog.tracks)} faixas · {len(self.catalog.groups)} grupos\n"
                               f"{cached} em cache · ♥ {len(self.stats.favorites)} · {len(self.local)} locais",
                               f"{len(self.catalog.tracks)} tracks · {len(self.catalog.groups)} groups\n"
                               f"{cached} cached · ♥ {len(self.stats.favorites)} · {len(self.local)} local"))

    # ---- reprodução ---------------------------------------------------------
    def start(self, t: dict):
        self.pending = t
        self.lcd.set_marquee(f"{tr('CARREGANDO', 'LOADING')}… {t['g']} - {t['r']}")
        self.lcd.info = (tr("baixando do acervo…", "downloading from the archive…") if not Catalog.is_cached(t)
                         else tr("carregando…", "loading…"))
        if Catalog.is_cached(t):
            self._load(t, Catalog.local_path(t))
            return
        job = DownloadJob(t)
        job.signals.done.connect(self._load)
        job.signals.failed.connect(self._failed)
        self.pool.start(job)

    def _failed(self, t: dict, err: str):
        if t is not self.pending:
            return
        self.lcd.set_marquee(tr(f"ERRO: não foi possível baixar {t['r']}", f"ERROR: could not download {t['r']}"))
        self.lcd.info = err[:60]
        self.nfo.setHtml(lore.nfo_html(t, self.catalog) +
                         f"<p style='color:#ff6a6a'>{tr('Falha no download', 'Download failed')}: {escape(err)}</p>")

    def _load(self, t: dict, path: Path):
        if t is not self.pending:
            return
        try:
            data = Path(path).read_bytes()
            self.engine.load(data)
            self.engine.set_stereo_separation(int(self.sep.value * 200))
        except Exception as exc:
            self.lcd.set_marquee(tr(f"ERRO: formato não suportado ({exc})", f"ERROR: unsupported format ({exc})"))
            return
        self.current = t
        self.stats.played(t)
        self.engine.play()
        n_sub = self.engine.subsongs()
        self.sub_index = 0
        self.b_sub.label = f"SUB 1/{max(1, n_sub)}"
        self.b_sub.setEnabled(n_sub > 1)
        self.b_sub.update()
        self.b_fav.setChecked(self.stats.is_fav(t))
        self.patview.reset(t["t"])
        title = _title(t)
        who = " & ".join(t.get("mu", [])) or (t["cr"][0] if t.get("cr") else "")
        self.lcd.set_marquee(f"{title}{' - ' + who if who else ''}  ·  {t['g']} · {t['r']}")
        self.lcd.info = f"{t['x'].upper()} · {t['ch']}ch · 44kHz · {t['tr'][:22]}"
        self.art.set_track(t, lore.scroller_text(t))
        self.art_label.setText(f"{t['g']} · {tr('efeito', 'effect')}: {self.art._effect}")
        self.nfo.setHtml(lore.nfo_html(t, self.catalog))
        self.nfo.verticalScrollBar().setValue(0)
        stop = next((i for i, x in enumerate(self.tour_tracks) if x is t), -1) if self.tour_on else -1
        if stop >= 0:
            if t["p"] not in self.stats.tour_done:
                self.stats.tour_done.append(t["p"])
                self.stats.save()
            self.lcd.set_marquee(f"{tr('VISITA', 'TOUR')} {stop + 1}/{len(self.tour_tracks)} · "
                                 f"{museum.tour_stop(stop)[0]}  ·  {title}{' - ' + who if who else ''}")
            if self.room == "tour":
                self.show_tour_stop(stop)
                self._setup_strip("tour")
                self.strip.set_current(stop)
                item = self.tree.topLevelItem(stop + 1)
                if item is not None:
                    done = self._tour_item(stop, t)
                    item.setText(0, done.text(0))
                    item.setForeground(0, done.foreground(0))
        else:
            self.tour_on = False
            self.strip.set_playing(-1)
        self.setWindowTitle(f"{title} - {APP_TITLE}")
        if self.media is not None:
            self.media.set_info(title, who or t["g"], f"{t['g']} · {t['r']}")
        self._refresh_marks(t)

    def _refresh_marks(self, t: dict):
        """Marca a faixa como baixada (●) e a seleciona, sem trocar o texto da parede."""
        self.tree.blockSignals(True)
        stack = [self.tree.topLevelItem(i) for i in range(self.tree.topLevelItemCount())]
        while stack:
            it = stack.pop()
            if it.data(0, ROLE) is t:
                if it.text(0).startswith("○"):
                    it.setText(0, "●" + it.text(0)[1:])
                self.tree.setCurrentItem(it)
                self.tree.scrollToItem(it)
            stack.extend(it.child(j) for j in range(it.childCount()))
        self.tree.blockSignals(False)
        self._update_status()

    def play(self):
        if self.engine.module is None:
            it = self.tree.currentItem()
            if it is not None and (it.data(0, ROLE) or it.data(2, ROLE)):
                self._on_activate(it)
            elif self.room == "tour":
                self.start_tour(0)
            elif self.classics:
                self._play_list(self.classics)
            return
        self.engine.play()

    def pause(self):
        if self.engine.playing:
            self.engine.pause()
        else:
            self.engine.play()

    def toggle(self):
        if self.engine.module is None:
            self.play()
        else:
            self.pause()

    def stop(self):
        self.engine.stop()

    def _index(self) -> int:
        try:
            return next(i for i, t in enumerate(self.queue) if t is self.current)
        except StopIteration:
            return -1

    def next(self):
        if not self.queue:
            return
        if self.tour_on and self._index() == len(self.queue) - 1:
            self.tour_on = False
            self.engine.stop()
            self.strip.set_playing(-1)
            self.lcd.set_marquee(tr("FIM DA VISITA GUIADA · explore a LINHA DO TEMPO, os GRUPOS e os MÚSICOS",
                                    "END OF THE GUIDED TOUR · explore the TIMELINE, the GROUPS and the MUSICIANS"))
            return
        if self.b_shuffle.isChecked() and len(self.queue) > 1 and not self.tour_on:
            choices = [t for t in self.queue if t is not self.current]
            self.start(random.choice(choices))
            return
        i = self._index()
        self.start(self.queue[(i + 1) % len(self.queue)])

    def prev(self):
        if not self.queue:
            return
        snap = self.engine.snapshot()
        if snap and snap["pos"] > 3:
            self.engine.seek(0)
            return
        i = self._index()
        self.start(self.queue[(i - 1) % len(self.queue)])

    def _nudge(self, d: float):
        snap = self.engine.snapshot()
        if snap:
            self.engine.seek(snap["pos"] + d)

    def _on_seek(self, v: float):
        snap = self.engine.snapshot()
        if snap and snap["dur"] > 0:
            self.engine.seek(v * snap["dur"])

    def _on_volume(self, v: float):
        self.engine.volume = v * v * 1.2

    def _on_tempo(self, v: float):
        f = 0.5 * 4 ** v
        if abs(f - 1.0) < 0.06:
            f = 1.0
        self.engine.set_tempo(f)
        self.tempo_lab.setText(f"{f:.2f}x")

    def next_subsong(self):
        n = self.engine.subsongs()
        if n <= 1:
            return
        self.sub_index = (self.sub_index + 1) % n
        self.engine.select_subsong(self.sub_index)
        self.engine.play()
        self.b_sub.label = f"SUB {self.sub_index + 1}/{n}"
        self.b_sub.update()
        self.patview.reset()

    def toggle_fav(self):
        if self.current is None:
            self.b_fav.setChecked(False)
            return
        on = self.stats.toggle_fav(self.current)
        self.b_fav.setChecked(on)
        self.lcd.info = (tr("♥ adicionada à coleção", "♥ added to the collection") if on
                         else tr("removida da coleção", "removed from the collection"))
        self._update_status()

    def set_view(self, idx: int):
        idx = 1 if idx == 1 else 0
        self.view.setCurrentIndex(idx)
        self.b_view_art.setChecked(idx == 0)
        self.b_view_pat.setChecked(idx == 1)

    # ---- sobre / idioma -------------------------------------------------------
    def show_about(self):
        AboutDialog(self).exec()

    def switch_language(self):
        """Troca PT <-> EN recriando a janela; a música continua de onde estava."""
        new = "en" if i18n.lang() == "pt" else "pt"
        self.settings.setValue("lang", new)
        i18n.set_lang(new)
        snap = self.engine.snapshot()
        state = {"track": self.current, "pos": snap["pos"] if snap else 0.0,
                 "playing": self.engine.playing, "queue": list(self.queue), "tour_on": self.tour_on,
                 "room": self.room, "view": self.view.currentIndex(), "max": self.isMaximized()}
        self._save_settings()
        self.engine.stop()
        win = MainWindow(catalog=self.catalog)
        QApplication.instance().main_window = win
        win.showMaximized() if state["max"] else win.show()
        win.resume(state)
        self.close()

    def resume(self, state: dict):
        self.select_room(state["room"])
        self.set_view(state["view"])
        t = state["track"]
        if t is None:
            return
        fix = lambda x: self._resolve(x["p"]) or x  # noqa: E731 (faixas locais são recriadas)
        t = fix(t)
        self.queue = [fix(x) for x in state["queue"]]
        self.tour_on = state["tour_on"]
        if not Catalog.is_cached(t):
            return
        self.start(t)
        if self.current is t:
            self.engine.seek(state["pos"])
            if not state["playing"]:
                self.engine.pause()

    # ---- teclas de mídia ------------------------------------------------------
    def _init_media(self):
        try:
            from .media import MediaKeys
            self.media = MediaKeys(int(self.winId()), self)
        except Exception:
            self.media = None
            return
        self.media.play_pause.connect(self.toggle)
        self.media.next.connect(self.next)
        self.media.prev.connect(self.prev)
        self.media.stop.connect(self.stop)

    # ---- arquivos locais ----------------------------------------------------
    def open_files(self):
        exts = " ".join(f"*.{e}" for e in sorted(openmpt.supported_extensions()))
        files, _ = QFileDialog.getOpenFileNames(self, tr("Abrir módulos tracker", "Open tracker modules"), "",
                                                tr(f"Módulos tracker ({exts});;Todos (*.*)",
                                                   f"Tracker modules ({exts});;All files (*.*)"))
        self._add_files(files)

    def _add_files(self, files: list[str]):
        added = []
        for f in files:
            p = Path(f)
            if not p.is_file():
                continue
            known = next((t for t in self.local if t["file"] == str(p)), None)
            if known is not None:
                added.append(known)
                continue
            try:
                mod = openmpt.Module.from_file(p)
                info = mod.info()
                mod.close()
            except Exception:
                continue
            t = local_track(p, info)
            self.local.append(t)
            self.stats.add_local(t)
            added.append(t)
        if added:
            self.select_room("local")
            self.tour_on = False
            self.queue = list(self.local)
            self.start(added[0])

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        self._add_files([u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()])

    def save_art(self):
        name = (self.current["r"] if self.current else "keygen-player-2000")
        safe = "".join(c if c.isalnum() or c in " -_." else "_" for c in name)[:60]
        path, _ = QFileDialog.getSaveFileName(self, tr("Salvar arte", "Save art"), f"{safe}.png", "PNG (*.png)")
        if path:
            self.art.grab_art(3).save(path, "PNG")

    # ---- laço da interface ---------------------------------------------------
    def _tick(self):
        if self.engine.take_ended():
            if self.engine.loop and self.current:
                self.engine.play()
            else:
                self.next()
        snap = self.engine.snapshot()
        if snap:
            pos, dur = snap["pos"], snap["dur"]
            self.lcd.time_text = f"{int(pos) // 60:2d}:{int(pos) % 60:02d}"
            self.seek.set_value(pos / dur if dur > 0 else 0)
            vu = snap["vu"]
            self.lcd.vu = vu
            self.lcd.pattern = (f"ord {snap['order']:03d}  pat {snap['pattern']:03d}  row {snap['row']:02d}"
                                f"  spd {snap['speed']}  bpm {snap['tempo']:.0f}")
            self.lcd.state = "play" if self.engine.playing else ("pause" if pos > 0 else "stop")
            energy = float(np.mean(vu)) if vu else 0.0
            self.art.set_levels(vu if self.engine.playing else [], energy if self.engine.playing else 0)
            if self.view.currentIndex() == 1:
                self.patview.set_state(snap["pattern"], snap["row"], vu, self.engine.mutes())
            if self.media is not None and self.lcd.state != self._media_state:
                self._media_state = self.lcd.state
                self.media.set_state(self.lcd.state)
        self.strip.set_playing(self._playing_stop())
        bins = spectrum_bins(self.engine.scope()) if self.engine.playing else np.zeros(28)
        self.lcd.bins = np.maximum(bins, self.lcd.bins * 0.82)
        self.peaks = np.maximum(self.lcd.bins, self.peaks - 0.015)
        self.lcd.peaks = self.peaks
        self.lcd.tick()

    # ---- estado salvo -------------------------------------------------------
    def _restore(self):
        geo = self.settings.value("geometry")
        if geo:
            self.restoreGeometry(geo)
        else:
            self.resize(1360, 860)
        vol = float(self.settings.value("volume", 0.8))
        self.vol.set_value(vol)
        self._on_volume(vol)
        self.sep.set_value(float(self.settings.value("separation", 0.5)))
        self.b_shuffle.setChecked(self.settings.value("shuffle", "false") == "true")
        self.b_amiga.setChecked(self.settings.value("amiga", "false") == "true")
        self.set_view(int(self.settings.value("view", 0)))
        self.b_nfo.setChecked(self.settings.value("nfo", "true") == "true")

    def closeEvent(self, e):
        self._save_settings()
        self.timer.stop()
        if self.media is not None:
            self.media.close()
        try:
            self.stats.save()
        except OSError:
            pass
        self.engine.close()
        super().closeEvent(e)

    def _save_settings(self):
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("volume", self.vol.value)
        self.settings.setValue("separation", self.sep.value)
        self.settings.setValue("shuffle", "true" if self.b_shuffle.isChecked() else "false")
        self.settings.setValue("amiga", "true" if self.b_amiga.isChecked() else "false")
        self.settings.setValue("view", self.view.currentIndex())
        self.settings.setValue("nfo", "true" if self.b_nfo.isChecked() else "false")


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)
    app.setStyleSheet(QSS)
    icon = resource("assets", "icon.ico")
    if icon.is_file():
        app.setWindowIcon(QIcon(str(icon)))
    i18n.set_lang(str(QSettings("KeygenPlayer2000", "KeygenPlayer2000").value("lang", "pt")))
    try:
        win = MainWindow()
        app.main_window = win
    except Exception:
        traceback.print_exc()
        raise
    win.show()
    return app.exec()
