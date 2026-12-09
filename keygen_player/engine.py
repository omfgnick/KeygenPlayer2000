"""Motor de áudio: libopenmpt renderiza, sounddevice toca."""
from __future__ import annotations

import threading

import numpy as np
import sounddevice as sd

from . import openmpt

RATE = 44100
BLOCK = 1024
SCOPE = 4096  # amostras guardadas para o analisador de espectro


class Engine:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._mod: openmpt.Module | None = None
        self._playing = False
        self._ended = False
        self.volume = 0.8
        self.loop = False
        self.amiga = False
        self.tempo = 1.0
        self.separation = 100
        self._pattern_cache: dict[int, list[list[tuple[str, str]]]] = {}
        self._pat_mod: openmpt.Module | None = None   # cópia só para ler patterns (sem lock)
        self._buf = np.zeros(BLOCK * 2, dtype=np.float32)
        self._scope = np.zeros(SCOPE, dtype=np.float32)
        self._scope_pos = 0
        self._stream = sd.OutputStream(
            samplerate=RATE, channels=2, dtype="float32", blocksize=BLOCK,
            latency="low", callback=self._callback)
        self._stream.start()

    # ---- thread de áudio ------------------------------------------------
    def _callback(self, outdata, frames, _time, _status):
        with self._lock:
            mod = self._mod
            if mod is None or not self._playing:
                outdata.fill(0)
                return
            if self._buf.size < frames * 2:
                self._buf = np.zeros(frames * 2, dtype=np.float32)
            buf = self._buf[: frames * 2]
            n = mod.read_stereo(RATE, frames, buf)
            if n < frames:
                buf[n * 2:] = 0
                if n == 0:
                    self._playing = False
                    self._ended = True
            st = buf.reshape(-1, 2)
            outdata[:] = st * self.volume
            mono = st.mean(axis=1)
            k = len(mono)
            end = self._scope_pos + k
            if end <= SCOPE:
                self._scope[self._scope_pos:end] = mono
            else:
                cut = SCOPE - self._scope_pos
                self._scope[self._scope_pos:] = mono[:cut]
                self._scope[: k - cut] = mono[cut:]
            self._scope_pos = end % SCOPE

    # ---- controle -------------------------------------------------------
    def load(self, data: bytes) -> openmpt.Module:
        mod = openmpt.Module(data)
        mod.set_repeat(-1 if self.loop else 0)
        mod.set_amiga(self.amiga)
        mod.set_tempo_factor(self.tempo)
        mod.set_render(openmpt.RENDER_STEREOSEPARATION_PERCENT, self.separation)
        with self._lock:
            old, self._mod = self._mod, mod
            self._playing = False
            self._ended = False
            self._scope[:] = 0
            self._pattern_cache = {}
        old_pat, self._pat_mod = self._pat_mod, None
        if old_pat is not None:
            old_pat.close()
        try:
            self._pat_mod = openmpt.Module(data)
        except openmpt.ModuleError:
            self._pat_mod = None
        if old is not None:
            old.close()
        return mod

    def play(self) -> None:
        with self._lock:
            if self._mod is not None:
                if self._ended:
                    self._mod.seek(0)
                    self._ended = False
                self._playing = True

    def pause(self) -> None:
        with self._lock:
            self._playing = False

    def stop(self) -> None:
        with self._lock:
            self._playing = False
            self._ended = False
            if self._mod is not None:
                self._mod.seek(0)
            self._scope[:] = 0

    def seek(self, seconds: float) -> None:
        with self._lock:
            if self._mod is not None:
                self._mod.seek(seconds)

    def set_loop(self, on: bool) -> None:
        self.loop = on
        with self._lock:
            if self._mod is not None:
                self._mod.set_repeat(-1 if on else 0)

    def set_stereo_separation(self, percent: int) -> None:
        self.separation = percent
        with self._lock:
            if self._mod is not None:
                self._mod.set_render(openmpt.RENDER_STEREOSEPARATION_PERCENT, percent)

    def set_amiga(self, on: bool) -> None:
        self.amiga = on
        with self._lock:
            if self._mod is not None:
                self._mod.set_amiga(on)

    def set_tempo(self, factor: float) -> None:
        self.tempo = factor
        with self._lock:
            if self._mod is not None:
                self._mod.set_tempo_factor(factor)

    # ---- canais ------------------------------------------------------------
    def toggle_mute(self, ch: int) -> None:
        with self._lock:
            if self._mod is not None and 0 <= ch < self._mod.num_channels:
                self._mod.set_mute(ch, not self._mod.is_muted(ch))

    def solo(self, ch: int) -> None:
        """Solo no canal; se ele já estiver sozinho, reativa todos."""
        with self._lock:
            m = self._mod
            if m is None or not 0 <= ch < m.num_channels:
                return
            n = m.num_channels
            already = not m.is_muted(ch) and all(m.is_muted(c) for c in range(n) if c != ch)
            for c in range(n):
                m.set_mute(c, False if already else c != ch)

    def mutes(self) -> list[bool]:
        with self._lock:
            if self._mod is None:
                return []
            return [self._mod.is_muted(c) for c in range(self._mod.num_channels)]

    # ---- subsongs ----------------------------------------------------------
    def subsongs(self) -> int:
        with self._lock:
            return self._mod.num_subsongs if self._mod is not None else 0

    def select_subsong(self, index: int) -> None:
        with self._lock:
            if self._mod is not None:
                self._mod.select_subsong(index)
                self._ended = False

    # ---- patterns ------------------------------------------------------------
    def pattern(self, index: int) -> list[list[tuple[str, str]]]:
        """Todas as células de uma pattern (linhas x canais), com cache."""
        cached = self._pattern_cache.get(index)
        if cached is not None:
            return cached
        m = self._pat_mod
        if m is None or index < 0:
            return []
        rows = m.pattern_rows(index)
        n = m.num_channels
        data = [[m.format_cell(index, r, c) for c in range(n)] for r in range(rows)]
        self._pattern_cache[index] = data
        return data

    # ---- leitura de estado (thread da interface) ---------------------
    @property
    def module(self) -> openmpt.Module | None:
        return self._mod

    @property
    def playing(self) -> bool:
        return self._playing

    def take_ended(self) -> bool:
        with self._lock:
            e, self._ended = self._ended, False
            return e and not self._playing

    def snapshot(self) -> dict | None:
        with self._lock:
            if self._mod is None:
                return None
            st = self._mod.state()
            st["pos"] = self._mod.position
            st["dur"] = self._mod.duration
            st["vu"] = self._mod.channel_vu()
            return st

    def scope(self) -> np.ndarray:
        with self._lock:
            return np.roll(self._scope, -self._scope_pos).copy()

    def close(self) -> None:
        try:
            self._stream.stop()
            self._stream.close()
        finally:
            with self._lock:
                if self._mod is not None:
                    self._mod.close()
                    self._mod = None
            if self._pat_mod is not None:
                self._pat_mod.close()
                self._pat_mod = None
