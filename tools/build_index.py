"""Gera data/catalog.json a partir de um clone do repositório sxiii/keygen-music.

Uso:  python tools/build_index.py <pasta music/ do clone>

Lê cada módulo com a libopenmpt e guarda os metadados embutidos: título,
tracker, canais, duração e principalmente os nomes de instrumentos/samples,
onde os músicos da cena escondiam créditos, saudações e recados.
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from keygen_player import openmpt  # noqa: E402

KINDS = {
    "kg": "keygen", "keygen": "keygen", "kg+crk": "keygen", "crk": "crack", "crack": "crack",
    "trn": "trainer", "trainer": "trainer", "intro": "cracktro", "cracktro": "cracktro",
    "installer": "instalador", "inst": "instalador", "launcher": "launcher", "patch": "patch",
    "loader": "loader", "dox": "dox", "nfo": "nfo viewer", "unpacker": "unpacker",
}

CREDIT_RE = re.compile(
    r"(?:music|musix|muzak|tune|song|composed|written|made|tracked|code|zik|msx|sfx)?"
    r"\s*(?:by|by:|bY|BY)\s+([A-Za-z0-9_.\-!\[\]/&' ]{2,28})", re.I)


def parse_name(group: str, stem: str) -> tuple[str, str]:
    name = stem
    for sep in (" - ", "- ", " -"):
        if sep in name:
            left, right = name.split(sep, 1)
            if left.strip().lower().replace(" ", "") == group.lower().replace(" ", "") or len(left) <= 24:
                name = right
                break
    name = re.sub(r"_(converted|original)$", "", name)
    kind = ""
    tokens = name.rsplit(" ", 1)
    if len(tokens) == 2:
        tail = tokens[1].lower().strip("()[]")
        tail = re.sub(r"\d+$", "", tail)
        if tail in KINDS:
            kind = KINDS[tail]
            name = tokens[0]
    if not kind:
        low = name.lower()
        for key, val in KINDS.items():
            if re.search(rf"\b{re.escape(key)}\b", low):
                kind = val
                break
    return name.strip(" -_"), kind


MUSICIANS = {
    r"dubmood": "Dubmood", r"zalza": "Zalza", r"4-?mat": "4mat", r"estrayk": "Estrayk",
    r"dualtrax": "Dualtrax", r"xtd": "Xtd", r"svenzzon": "SvenZZon", r"jakim": "Jakim",
    r"ken[eë]t": "Kenët", r"rez": "Rez", r"lizardking": "Lizardking", r"beathawk": "Beathawk",
    r"uctumi": "Uctumi", r"graff": "Graff", r"h[o0]ffman": "Hoffman", r"jogeir": "Jogeir Liljedahl",
    r"purple motion": "Purple Motion", r"skaven": "Skaven", r"elwood": "Elwood", r"necros": "Necros",
    r"ghidorah": "Ghidorah", r"maktone": "Maktone", r"lhs": "LHS", r"gryzor": "Gryzor",
    r"crome": "Crome", r"cerror": "Cerror", r"arachno": "Arachno", r"loonie": "Loonie",
    r"seablue": "Seablue", r"aceman": "AceMan", r"malmen": "Malmen", r"josss": "JosSs",
    r"fatdad": "FatDad", r"clawz": "Clawz", r"darkman007": "Darkman007", r"mel o'dee": "Mel O'Dee",
    r"thomas mogensen|drax": "Drax", r"barry leitch": "Barry Leitch", r"anachro": "Anachro",
    r"laamaa": "Laamaa", r"chavez": "Chavez", r"nagz": "Nagz", r"motherchip": "Motherchip",
    r"skuter": "Skuter", r"saxxon pike": "Saxxon Pike", r"funky fish": "Funky Fish",
    r"radix": "Radix", r"emax": "Emax", r"soft maniac": "Soft Maniac", r"borgert": "Borgert",
    r"dj bourg": "DJ Bourg", r"noiseless": "Noiseless", r"ceekayed": "Ceekayed",
    r"deejay jones": "Deejay Jones", r"martin wall": "Martin Wall", r"unstruct": "Unstruct",
    r"hyochan": "Hyochan", r"laxity": "Laxity", r"mrgamer": "MrGamer", r"nightbeat": "Nightbeat",
    r"silo7": "Silo7", r"bboll": "bboll", r"raina": "Raina", r"falcon": "Falcon",
}
_MU_RE = [(re.compile(rf"(?<![a-z0-9]){k}(?![a-z0-9])", re.I), v) for k, v in MUSICIANS.items()]
NOT_CREDIT = re.compile(r"extract|ripp?ed|converted|trained|cracked|crack|keygen|patch|group|team", re.I)


def musicians_from(text: str) -> list[str]:
    found: list[str] = []
    for rx, name in _MU_RE:
        if rx.search(text) and name not in found:
            found.append(name)
    return found


def credits_from(lines: list[str], artist: str) -> list[str]:
    found: list[str] = []
    if artist:
        found.append(artist)
    for ln in lines:
        if NOT_CREDIT.search(ln):
            continue
        for m in CREDIT_RE.finditer(ln):
            who = m.group(1).strip(" .-/")
            if len(who) >= 2 and not who.lower().startswith(("the ", "a ")) and who not in found:
                found.append(who)
    return found[:4]


def main(music_dir: str) -> None:
    music = Path(music_dir)
    exts = openmpt.supported_extensions()
    out, skipped = [], 0
    files = sorted(p for p in music.rglob("*") if p.is_file())
    for n, path in enumerate(files, 1):
        rel = path.relative_to(music).as_posix()
        group = rel.split("/", 1)[0] if "/" in rel else "?"
        if group.startswith("!"):
            m = re.match(r"\s*(.+?)\s*-\s*", path.stem)
            group = m.group(1).strip() if m and len(m.group(1)) <= 28 else "Diversos"
        ext = path.suffix.lower().lstrip(".")
        if ext not in exts:
            skipped += 1
            continue
        try:
            mod = openmpt.Module.from_file(path)
            info = mod.info()
            mod.close()
        except Exception:
            skipped += 1
            continue
        release, kind = parse_name(group, path.stem)
        texts = []
        for s in info["instruments"] + info["samples"]:
            s = s.rstrip()
            if s.strip() and s not in texts:
                texts.append(s)
        msg = info["message"][:2000]
        out.append({
            "p": rel,
            "g": group,
            "r": release,
            "k": kind,
            "x": ext,
            "t": info["title"],
            "a": info["artist"],
            "tr": info["tracker"],
            "ty": info["type_long"],
            "ch": info["channels"],
            "pt": info["patterns"],
            "d": info["duration"],
            "sz": path.stat().st_size,
            "txt": texts[:80],
            "msg": msg,
            "cr": credits_from(texts + msg.splitlines(), info["artist"]),
            "mu": musicians_from(" | ".join([info["title"], info["artist"], msg] + texts)),
            "rip": next((t.strip() for t in texts if re.search(r"extracted by|ripped by", t, re.I)), ""),
        })
        if n % 500 == 0:
            print(f"{n}/{len(files)}", flush=True)

    dest = ROOT / "data" / "catalog.json.gz"
    dest.parent.mkdir(exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump({"source": "https://github.com/sxiii/keygen-music", "tracks": out}, f,
                  ensure_ascii=False, separators=(",", ":"))
    print(f"ok: {len(out)} faixas indexadas, {skipped} ignoradas -> {dest}")


if __name__ == "__main__":
    main(sys.argv[1])
