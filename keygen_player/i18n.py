"""Idioma da interface: português (padrão) ou inglês.

Uso: tr("Tocar", "Play") devolve o texto no idioma atual. Os textos longos do
museu e das histórias em inglês ficam em content_en.py.
"""
from __future__ import annotations

LANGS = ("pt", "en")
_lang = "pt"


def set_lang(lang: str) -> None:
    global _lang
    _lang = lang if lang in LANGS else "pt"


def lang() -> str:
    return _lang


def is_en() -> bool:
    return _lang == "en"


def tr(pt: str, en: str) -> str:
    return en if _lang == "en" else pt


def pick(pt_value, en_map: dict, key):
    """Versão em inglês de um item de conteúdo, se houver; senão a original."""
    if _lang == "en" and key in en_map:
        return en_map[key]
    return pt_value
