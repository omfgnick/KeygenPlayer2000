"""Janela "Sobre": créditos, tecnologias e autoria."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QDialog, QHBoxLayout, QTextBrowser, QVBoxLayout

from .art import CracktroArt
from .i18n import is_en, tr
from .skin import EDGE_HI, EDGE_LO, Panel, SkinButton, TitleBar

APP_VERSION = "2.0"
AUTHOR = "Nicolas Mesquita"
AUTHOR_URL = "https://github.com/omfgnick"
YEAR = "2026"

_SCROLLER = ("KEYGEN PLAYER 2000   ·   CODED BY NICOLAS MESQUITA   ·   GITHUB.COM/OMFGNICK   ·   "
             "MUSIC BY THE SCENE   ·   REPLAY: LIBOPENMPT   ·   COLLECTION: KEYGENMUSIC.NET   ·   "
             "GREETINGS TO ALL TRACKERS, CRACKERS AND CHIPPERS WHO KEPT THIS MUSIC ALIVE   ·   ")


def _link(url: str, text: str | None = None) -> str:
    return f"<a style='color:#7fdcff' href='{url}'>{text or url}</a>"


def credits_html() -> str:
    css = """<style>
      body { color:#c8d3c0; font-family:Consolas,'Lucida Console',monospace; font-size:12px; }
      h2 { color:#ffb347; font-size:12px; margin:10px 0 2px 0; }
      .v { color:#39ff7a; } .dim { color:#9fb39a; }
    </style>"""
    if is_en():
        body = f"""
        <p style='font-size:14px'><b class='v'>KEYGEN PLAYER 2000</b> · v{APP_VERSION}<br>
        <span class='dim'>a museum of keygen and cracktro music</span></p>
        <p>Developed by <b style='color:#ffb347'>{AUTHOR}</b> · {YEAR}<br>{_link(AUTHOR_URL)}</p>
        <h2>▓ MUSIC</h2>
        <p>Every tune belongs to its authors, the musicians of the tracker and chip scene. This app
        only plays the original files and shows the credits stored inside them.</p>
        <h2>▓ COLLECTION</h2>
        <p>KeygenMusic.net, and Rav3n, who extracted hundreds of these tracks.<br>
        Mirror: {_link("https://github.com/sxiii/keygen-music", "github.com/sxiii/keygen-music")}</p>
        <h2>▓ TECHNOLOGY</h2>
        <p>libopenmpt, OpenMPT project (BSD) · Qt / PySide6 (LGPLv3) · sounddevice + PortAudio (MIT)
        · NumPy (BSD) · PyWinRT (MIT) · PyInstaller</p>
        <h2>▓ REFERENCES</h2>
        <p>The texts and messages inside the modules, Demozoo, The Mod Archive, chipmusic.org,
        keygenmusic.tk.</p>
        <h2>▓ NOTE</h2>
        <p class='dim'>This app contains no cracks or keygens, only the music. The look is
        original, inspired by the skinned media players of the 2000s. The cracktro art is generated
        by code.</p>"""
    else:
        body = f"""
        <p style='font-size:14px'><b class='v'>KEYGEN PLAYER 2000</b> · v{APP_VERSION}<br>
        <span class='dim'>museu da música de keygen e cracktro</span></p>
        <p>Desenvolvido por <b style='color:#ffb347'>{AUTHOR}</b> · {YEAR}<br>{_link(AUTHOR_URL)}</p>
        <h2>▓ MÚSICA</h2>
        <p>Todas as músicas pertencem aos seus autores, os músicos da cena tracker e chip. Este app
        só toca os arquivos originais e mostra os créditos gravados neles.</p>
        <h2>▓ ACERVO</h2>
        <p>KeygenMusic.net, e Rav3n, que extraiu centenas destas faixas.<br>
        Espelho: {_link("https://github.com/sxiii/keygen-music", "github.com/sxiii/keygen-music")}</p>
        <h2>▓ TECNOLOGIA</h2>
        <p>libopenmpt, projeto OpenMPT (BSD) · Qt / PySide6 (LGPLv3) · sounddevice + PortAudio (MIT)
        · NumPy (BSD) · PyWinRT (MIT) · PyInstaller</p>
        <h2>▓ REFERÊNCIAS</h2>
        <p>Os textos e recados de dentro dos módulos, Demozoo, The Mod Archive, chipmusic.org,
        keygenmusic.tk.</p>
        <h2>▓ AVISO</h2>
        <p class='dim'>Este app não contém cracks nem keygens, só a música. O visual é original,
        inspirado nos players skinnados dos anos 2000. A arte de cracktro é gerada por código.</p>"""
    return css + body


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.resize(660, 640)
        root = QVBoxLayout(self)
        root.setContentsMargins(3, 3, 3, 3)
        root.setSpacing(0)
        bar = TitleBar(tr("SOBRE · KEYGEN PLAYER 2000", "ABOUT · KEYGEN PLAYER 2000"))
        bar.close.connect(self.accept)
        bar.minimize.connect(self.accept)
        root.addWidget(bar)

        panel = Panel(tr("CRÉDITOS", "CREDITS"))
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(8, 18, 8, 8)
        pl.setSpacing(6)
        self.art = CracktroArt()
        self.art.setFixedHeight(230)
        self.art.set_track({"p": "about-nicolas-mesquita", "g": "Keygen Player", "t": "by Nicolas Mesquita",
                            "r": ""}, _SCROLLER)
        pl.addWidget(self.art)
        text = QTextBrowser()
        text.setOpenExternalLinks(True)
        text.setHtml(credits_html())
        pl.addWidget(text, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        ok = SkinButton("", tr("Fechar", "Close"), w=70, text="OK")
        ok.clicked.connect(self.accept)
        row.addWidget(ok)
        pl.addLayout(row)
        wrap = QVBoxLayout()
        wrap.setContentsMargins(5, 5, 5, 5)
        wrap.addWidget(panel)
        root.addLayout(wrap, 1)

    def paintEvent(self, _e):
        p = QPainter(self)
        r = QRectF(self.rect())
        p.fillRect(r, QColor("#1b1f2a"))
        p.setPen(QPen(EDGE_HI, 1))
        p.drawRect(r.adjusted(0.5, 0.5, -1.5, -1.5))
        p.setPen(QPen(EDGE_LO, 1))
        p.drawRect(r.adjusted(1.5, 1.5, -0.5, -0.5))
        p.end()
