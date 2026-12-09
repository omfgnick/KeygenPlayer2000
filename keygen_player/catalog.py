"""Catálogo de faixas, playlist de clássicos e cache de downloads."""
from __future__ import annotations

import gzip
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from . import games, museum

RAW_BASE = "https://raw.githubusercontent.com/sxiii/keygen-music/master/music/"
APP_NAME = "KeygenPlayer2000"


def resource(*parts: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base.joinpath(*parts)


def data_dir() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / APP_NAME
    root.mkdir(parents=True, exist_ok=True)
    return root


def cache_dir() -> Path:
    d = data_dir() / "cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


# Clássicos: arquivos verificados no acervo (título real lido de dentro do módulo).
CLASSICS = [
    ("!Others/DYNAMITE - Winamp 5.0RC8 crk.xm", "unreal-superhero-3"),
    ("!Others/Black Squadron - Photofiltre Studio 7.2.1 kg.xm", "unreal-superhero-2"),
    ("PARADOX/PARADOX - nVidia DVD Decoder 1.00.58 kg.xm", "paradox-3"),
    ("AGAiN/AGAiN - AutoShutdown kg.xm", "moonflight"),
    ("!Others/ECG - OfflineExplorerEnterprise4.0.2272 crk.xm", "toilet-story"),
    ("AiR/AiR - Overloud All Product crk.xm", "black-lipstick"),
    ("!Others/Shad0w - AnyReader 3.0 crk.mod", "her-10"),
    ("DEViANCE/DEViANCE - Age Of Empires III 1.06 +16 trn.xm", "a-sad-touch"),
    ("FFF/FFF - Astro FLASH Creator 1.10 crk.xm", "grannys-mambo"),
    ("h4x0r/h4x0r - L.A. Noire 1.0.2396 +6 trn.xm", "tuborg-heaven"),
    ("tPORt/tPORt - Privacy Defender 7.0.2 crk.xm", "synergetic"),
    ("CFF/CFF - Amor All-to-Video kg.xm", "little-computer-boy"),
    ("Under SEH/Under SEH - Babylon 7.5.2 r10 crk.xm", "spineless"),
    ("JMP/JMP - Bricks of Atlantis 1.01 +2 trn_1.it", "nelly-8bit"),
    ("tRUE/tRUE - Error Repair Professional 3.7.7 crk.xm", "ninja-bolognese"),
    ("DiGERATi/DiGERATi - Preeminence All crk.xm", "tekilla-groove"),
    ("TSRh/TSRh - Keyboard Layout Manager 2000 2.84 XP kg.xm", "broken-heart"),
    ("TSRh/TSRh - Code Charge Studio 4.3 kg.xm", "alone-in-the-scene"),
    ("CORE/CORE - Irfan View kg.xm", "core-1992"),
    ("!Others/HTB - Total Commander6.53 crk.xm", "fairlight-cracktro"),
    ("!Others/MANtiCORE - IRLink 3.xxx crk.s3m", "minimum-velocity"),
    ("CHAOS!/CHAOS! - Image Line Deckadance 1.94 crk.s3m", "mangrove"),
    ("AGAiN/AGAiN - Total Commander 6.0 kg+crk.mod", "lotus-2"),
    ("AiR/AiR - Propellerheads ReCycle 2.1.2 kg.xm", "r2d2"),
]


_KIND_RE = [
    (re.compile(r"\+\s?\d+\s?trn|\btrn\b|trainer", re.I), "trainer"),
    (re.compile(r"\b(intro|inro|cracktro)\b", re.I), "cracktro"),
    (re.compile(r"\b(installer|setup|autorun)\b|installer$", re.I), "instalador"),
    (re.compile(r"\b(kg|keygen|serial changer)\b|serial$", re.I), "keygen"),
    (re.compile(r"\b(crk|crack|multicrk|no-?cd|fix|cheats?|enabler|selector|killer|level selector)\b",
                re.I), "crack"),
    (re.compile(r"\blauncher\b", re.I), "launcher"),
]


def guess_kind(release: str) -> str:
    """Tipo do release quando o índice não conseguiu ler (ex.: 'Quake 4 installer_2')."""
    name = re.sub(r"_\d+$", "", release)
    for rx, kind in _KIND_RE:
        if rx.search(name):
            return kind
    return ""


class Catalog:
    def __init__(self) -> None:
        with gzip.open(resource("data", "catalog.json.gz"), "rt", encoding="utf-8") as f:
            raw = json.load(f)
        self.tracks: list[dict] = raw["tracks"]
        self.by_path = {t["p"]: t for t in self.tracks}
        self.groups: dict[str, list[dict]] = {}
        self.musicians: dict[str, list[dict]] = {}
        for t in self.tracks:
            t["src"] = "repo"
            g = t["g"].strip(" -_.)(")
            if len(g) < 2 or not g[0].isalnum():
                g = "Diversos"
            t["g"] = g
            if not t["k"]:
                t["k"] = guess_kind(t["r"])
            self.groups.setdefault(t["g"], []).append(t)
            for m in t.get("mu", []):
                self.musicians.setdefault(m, []).append(t)
        for lst in self.groups.values():
            lst.sort(key=lambda t: t["r"].lower())

        # jogo x aplicativo (deduzido, ver games.py)
        gg = games.game_groups(self.tracks)
        self.games: dict[str, list[dict]] = {label: [] for label, _ in games.SECTIONS}
        kind_to_section = {k: label for label, kinds in games.SECTIONS for k in kinds}
        for t in self.tracks:
            t["game"] = games.classify(t, gg)
            if t["game"]:
                self.games[kind_to_section.get(t["k"], games.SECTIONS[-1][0])].append(t)
        for lst in self.games.values():
            lst.sort(key=lambda t: (t["r"].lower(), t["g"].lower()))

        # museu: ano/era de cada faixa e sala dos formatos
        self.eras: dict[str, list[dict]] = {e["key"]: [] for e in museum.ERAS}
        self.formats: dict[str, list[dict]] = {}
        for t in self.tracks:
            year, src = museum.track_year(t)
            t["_year"], t["_year_src"] = year, src
            era = museum.era_of(year)
            if era:
                self.eras[era].append(t)
            self.formats.setdefault(t["x"], []).append(t)
        for lst in self.eras.values():
            lst.sort(key=lambda t: (t["_year"], t["g"].lower(), t["r"].lower()))

    def classics(self) -> list[dict]:
        out = []
        for path, key in CLASSICS:
            t = self.by_path.get(path)
            if t:
                t["classic"] = key
                out.append(t)
        return out

    def search(self, text: str) -> list[dict]:
        q = text.lower().strip()
        if not q:
            return []
        res = []
        for t in self.tracks:
            hay = t.get("_hay")
            if hay is None:
                hay = t["_hay"] = " ".join(
                    [t["g"], t["r"], t["t"], " ".join(t.get("mu", [])), " ".join(t["txt"])]).lower()
            if q in hay:
                res.append(t)
        return res

    # ---- arquivos ----------------------------------------------------------
    @staticmethod
    def local_path(track: dict) -> Path:
        if track.get("src") == "local":
            return Path(track["file"])
        safe = track["p"].replace("/", os.sep)
        return cache_dir() / safe

    @staticmethod
    def is_cached(track: dict) -> bool:
        return Catalog.local_path(track).is_file()

    @staticmethod
    def download(track: dict, timeout: float = 30.0) -> Path:
        dest = Catalog.local_path(track)
        if dest.is_file():
            return dest
        url = RAW_BASE + urllib.parse.quote(track["p"])
        req = urllib.request.Request(url, headers={"User-Agent": "KeygenPlayer2000"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(data)
        tmp.replace(dest)
        return dest


LOCAL_KINDS = {"kg": "keygen", "keygen": "keygen", "crk": "crack", "crack": "crack",
               "trn": "trainer", "trainer": "trainer", "intro": "cracktro", "cracktro": "cracktro",
               "installer": "instalador", "launcher": "launcher", "patch": "patch", "loader": "loader"}


def local_track(path: Path, info: dict) -> dict:
    """Monta um registro de faixa para um arquivo aberto do disco."""
    stem = path.stem
    group, release = ("Arquivo local", stem)
    if " - " in stem:
        group, release = stem.split(" - ", 1)
    kind = ""
    parts = release.rsplit(" ", 1)
    if len(parts) == 2 and parts[1].lower().rstrip("0123456789") in LOCAL_KINDS:
        kind = LOCAL_KINDS[parts[1].lower().rstrip("0123456789")]
        release = parts[0]
    texts = []
    for s in info["instruments"] + info["samples"]:
        s = s.rstrip()
        if s.strip() and s not in texts:
            texts.append(s)
    return {
        "p": str(path), "file": str(path), "src": "local",
        "g": group.strip(), "r": release.strip(), "k": kind, "x": path.suffix.lstrip(".").lower(),
        "t": info["title"], "a": info["artist"], "tr": info["tracker"], "ty": info["type_long"],
        "ch": info["channels"], "pt": info["patterns"], "d": info["duration"],
        "sz": path.stat().st_size, "txt": texts[:80], "msg": info["message"][:2000],
        "cr": [info["artist"]] if info["artist"] else [], "mu": [], "rip": "",
    }
