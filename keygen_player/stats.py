"""Coleção pessoal do visitante: favoritos, contagem de plays, histórico e arquivos locais.

Fica em %LOCALAPPDATA%\\KeygenPlayer2000\\stats.json.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .catalog import data_dir

HISTORY_MAX = 200


class Stats:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (data_dir() / "stats.json")
        self.favorites: list[str] = []
        self.plays: dict[str, int] = {}
        self.history: list[dict] = []        # [{"p": caminho, "at": epoch}]
        self.local: list[dict] = []          # registros de faixas locais
        self.tour_done: list[str] = []
        self._load()

    def _load(self) -> None:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        self.favorites = list(raw.get("favorites", []))
        self.plays = dict(raw.get("plays", {}))
        self.history = list(raw.get("history", []))[:HISTORY_MAX]
        self.local = [t for t in raw.get("local", []) if Path(t.get("file", "")).is_file()]
        self.tour_done = list(raw.get("tour_done", []))

    def save(self) -> None:
        data = {"favorites": self.favorites, "plays": self.plays, "history": self.history,
                "local": self.local, "tour_done": self.tour_done}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    # ---- operações ---------------------------------------------------------
    def played(self, track: dict) -> None:
        key = track["p"]
        self.plays[key] = self.plays.get(key, 0) + 1
        self.history = [h for h in self.history if h["p"] != key]
        self.history.insert(0, {"p": key, "at": int(time.time())})
        del self.history[HISTORY_MAX:]
        self.save()

    def is_fav(self, track: dict) -> bool:
        return track["p"] in self.favorites

    def toggle_fav(self, track: dict) -> bool:
        key = track["p"]
        if key in self.favorites:
            self.favorites.remove(key)
            on = False
        else:
            self.favorites.insert(0, key)
            on = True
        self.save()
        return on

    def add_local(self, track: dict) -> None:
        if not any(t["file"] == track["file"] for t in self.local):
            self.local.append({k: v for k, v in track.items() if not k.startswith("_")})
            self.save()

    def top(self, n: int = 100) -> list[tuple[str, int]]:
        return sorted(self.plays.items(), key=lambda kv: -kv[1])[:n]
