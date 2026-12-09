"""Wrapper ctypes mínimo para a libopenmpt (motor de reprodução de módulos tracker).

Toca .mod, .xm, .s3m, .it, .mo3, .mptm e dezenas de outros formatos de tracker.
"""
from __future__ import annotations

import ctypes as C
import os
import sys
from pathlib import Path

RENDER_MASTERGAIN_MILLIBEL = 1
RENDER_STEREOSEPARATION_PERCENT = 2
RENDER_INTERPOLATIONFILTER_LENGTH = 3
RENDER_VOLUMERAMPING_STRENGTH = 4


def _lib_dir() -> Path:
    # PyInstaller extrai os binários em sys._MEIPASS
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "lib"


def _load() -> C.CDLL:
    d = _lib_dir()
    if hasattr(os, "add_dll_directory") and d.is_dir():
        os.add_dll_directory(str(d))
    lib = C.CDLL(str(d / "libopenmpt.dll"))

    vp, i32, sz, dbl, flt, cp = C.c_void_p, C.c_int32, C.c_size_t, C.c_double, C.c_float, C.c_char_p
    sig = {
        "openmpt_get_library_version": (C.c_uint32, []),
        "openmpt_free_string": (None, [vp]),
        "openmpt_get_supported_extensions": (vp, []),
        "openmpt_module_create_from_memory2": (
            vp, [vp, sz, vp, vp, vp, vp, C.POINTER(C.c_int), C.POINTER(vp), vp]),
        "openmpt_module_destroy": (None, [vp]),
        "openmpt_module_set_repeat_count": (C.c_int, [vp, i32]),
        "openmpt_module_get_duration_seconds": (dbl, [vp]),
        "openmpt_module_set_position_seconds": (dbl, [vp, dbl]),
        "openmpt_module_get_position_seconds": (dbl, [vp]),
        "openmpt_module_set_render_param": (C.c_int, [vp, C.c_int, i32]),
        "openmpt_module_read_interleaved_float_stereo": (sz, [vp, i32, sz, vp]),
        "openmpt_module_get_metadata_keys": (vp, [vp]),
        "openmpt_module_get_metadata": (vp, [vp, cp]),
        "openmpt_module_get_current_speed": (i32, [vp]),
        "openmpt_module_get_current_tempo2": (dbl, [vp]),
        "openmpt_module_get_current_order": (i32, [vp]),
        "openmpt_module_get_current_pattern": (i32, [vp]),
        "openmpt_module_get_current_row": (i32, [vp]),
        "openmpt_module_get_current_channel_vu_mono": (flt, [vp, i32]),
        "openmpt_module_get_num_channels": (i32, [vp]),
        "openmpt_module_get_num_orders": (i32, [vp]),
        "openmpt_module_get_num_patterns": (i32, [vp]),
        "openmpt_module_get_num_instruments": (i32, [vp]),
        "openmpt_module_get_num_samples": (i32, [vp]),
        "openmpt_module_get_instrument_name": (vp, [vp, i32]),
        "openmpt_module_get_sample_name": (vp, [vp, i32]),
        "openmpt_module_ctl_set_text": (C.c_int, [vp, cp, cp]),
        "openmpt_module_ctl_set_boolean": (C.c_int, [vp, cp, C.c_int]),
        "openmpt_module_ctl_set_floatingpoint": (C.c_int, [vp, cp, dbl]),
        "openmpt_module_get_num_subsongs": (i32, [vp]),
        "openmpt_module_select_subsong": (C.c_int, [vp, i32]),
        "openmpt_module_get_subsong_name": (vp, [vp, i32]),
        "openmpt_module_get_pattern_num_rows": (i32, [vp, i32]),
        "openmpt_module_format_pattern_row_channel": (vp, [vp, i32, i32, i32, sz, C.c_int]),
        "openmpt_module_highlight_pattern_row_channel": (vp, [vp, i32, i32, i32, sz, C.c_int]),
        "openmpt_module_ext_create_from_memory": (
            vp, [vp, sz, vp, vp, vp, vp, C.POINTER(C.c_int), C.POINTER(vp), vp]),
        "openmpt_module_ext_destroy": (None, [vp]),
        "openmpt_module_ext_get_module": (vp, [vp]),
        "openmpt_module_ext_get_interface": (C.c_int, [vp, cp, vp, sz]),
    }
    for name, (res, args) in sig.items():
        f = getattr(lib, name)
        f.restype = res
        f.argtypes = args
    return lib


_lib: C.CDLL | None = None


def lib() -> C.CDLL:
    global _lib
    if _lib is None:
        _lib = _load()
    return _lib


def _take_string(ptr: int | None) -> str:
    if not ptr:
        return ""
    try:
        raw = C.string_at(ptr)
    finally:
        lib().openmpt_free_string(ptr)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp437", errors="replace")


def library_version() -> str:
    v = lib().openmpt_get_library_version()
    return f"{v >> 24}.{(v >> 16) & 0xFF}.{v & 0xFFFF}"


def supported_extensions() -> set[str]:
    return {e.lower() for e in _take_string(lib().openmpt_get_supported_extensions()).split(";") if e}


class ModuleError(Exception):
    pass


_EXT_INT = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int32)
_EXT_INT_D = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_double)
_EXT_D = C.CFUNCTYPE(C.c_double, C.c_void_p)
_EXT_INT_CH_D = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int32, C.c_double)
_EXT_D_CH = C.CFUNCTYPE(C.c_double, C.c_void_p, C.c_int32)
_EXT_INT_CH_I = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int32, C.c_int)
_EXT_NOTE = C.CFUNCTYPE(C.c_int32, C.c_void_p, C.c_int32, C.c_int32, C.c_double, C.c_double)


class _Interactive(C.Structure):
    """openmpt_module_ext_interface_interactive (libopenmpt_ext.h), na mesma ordem do header."""
    _fields_ = [
        ("set_current_speed", _EXT_INT),
        ("set_current_tempo", _EXT_INT),
        ("set_tempo_factor", _EXT_INT_D),
        ("get_tempo_factor", _EXT_D),
        ("set_pitch_factor", _EXT_INT_D),
        ("get_pitch_factor", _EXT_D),
        ("set_global_volume", _EXT_INT_D),
        ("get_global_volume", _EXT_D),
        ("set_channel_volume", _EXT_INT_CH_D),
        ("get_channel_volume", _EXT_D_CH),
        ("set_channel_mute_status", _EXT_INT_CH_I),
        ("get_channel_mute_status", _EXT_INT),
        ("set_instrument_mute_status", _EXT_INT_CH_I),
        ("get_instrument_mute_status", _EXT_INT),
        ("play_note", _EXT_NOTE),
        ("stop_note", _EXT_INT),
    ]


class Module:
    """Um módulo tracker carregado na memória."""

    def __init__(self, data: bytes):
        L = lib()
        self._buf = C.create_string_buffer(data, len(data))
        err = C.c_int(0)
        msg = C.c_void_p()
        # módulo "ext" para ter acesso à interface interativa (mute/solo de canais)
        self._ext = L.openmpt_module_ext_create_from_memory(
            C.cast(self._buf, C.c_void_p), len(data), None, None, None, None,
            C.byref(err), C.byref(msg), None)
        if not self._ext:
            text = _take_string(msg.value) if msg.value else ""
            raise ModuleError(text or f"libopenmpt erro {err.value}")
        self._buf = None  # a libopenmpt copia os dados
        self._mod = L.openmpt_module_ext_get_module(self._ext)
        self._ia = _Interactive()
        if not L.openmpt_module_ext_get_interface(self._ext, b"interactive", C.byref(self._ia),
                                                  C.sizeof(self._ia)):
            self._ia = None
        L.openmpt_module_set_repeat_count(self._mod, 0)
        L.openmpt_module_set_render_param(self._mod, RENDER_INTERPOLATIONFILTER_LENGTH, 8)
        L.openmpt_module_set_render_param(self._mod, RENDER_STEREOSEPARATION_PERCENT, 100)

    @classmethod
    def from_file(cls, path: str | os.PathLike) -> "Module":
        return cls(Path(path).read_bytes())

    # ---- ciclo de vida -------------------------------------------------
    def close(self) -> None:
        if getattr(self, "_ext", None):
            lib().openmpt_module_ext_destroy(self._ext)
            self._ext = None
            self._mod = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    # ---- reprodução ------------------------------------------------------
    def read_stereo(self, rate: int, frames: int, out) -> int:
        """Renderiza `frames` quadros estéreo float32 intercalados em `out` (buffer numpy)."""
        return lib().openmpt_module_read_interleaved_float_stereo(
            self._mod, rate, frames, out.ctypes.data)

    @property
    def duration(self) -> float:
        return lib().openmpt_module_get_duration_seconds(self._mod)

    @property
    def position(self) -> float:
        return lib().openmpt_module_get_position_seconds(self._mod)

    def seek(self, seconds: float) -> float:
        return lib().openmpt_module_set_position_seconds(self._mod, max(0.0, seconds))

    def set_repeat(self, count: int) -> None:
        lib().openmpt_module_set_repeat_count(self._mod, count)

    def set_render(self, param: int, value: int) -> None:
        lib().openmpt_module_set_render_param(self._mod, param, value)

    def ctl(self, key: str, value: str) -> None:
        lib().openmpt_module_ctl_set_text(self._mod, key.encode(), value.encode())

    def ctl_bool(self, key: str, value: bool) -> None:
        lib().openmpt_module_ctl_set_boolean(self._mod, key.encode(), int(bool(value)))

    def ctl_float(self, key: str, value: float) -> None:
        lib().openmpt_module_ctl_set_floatingpoint(self._mod, key.encode(), float(value))

    # ---- som de Amiga, velocidade, subsongs ---------------------------
    def set_amiga(self, on: bool, model: str = "auto") -> None:
        """Emula o resampler do chip Paula (só afeta módulos de Amiga)."""
        self.ctl_bool("render.resampler.emulate_amiga", on)
        self.ctl("render.resampler.emulate_amiga_type", model)

    def set_tempo_factor(self, factor: float) -> None:
        self.ctl_float("play.tempo_factor", max(0.25, min(4.0, factor)))

    def set_pitch_factor(self, factor: float) -> None:
        self.ctl_float("play.pitch_factor", max(0.25, min(4.0, factor)))

    @property
    def num_subsongs(self) -> int:
        return lib().openmpt_module_get_num_subsongs(self._mod)

    def select_subsong(self, index: int) -> bool:
        return bool(lib().openmpt_module_select_subsong(self._mod, index))

    def subsong_name(self, index: int) -> str:
        return _take_string(lib().openmpt_module_get_subsong_name(self._mod, index))

    # ---- mute / solo ------------------------------------------------------
    def set_mute(self, channel: int, mute: bool) -> None:
        if self._ia is not None:
            self._ia.set_channel_mute_status(self._ext, channel, int(mute))

    def is_muted(self, channel: int) -> bool:
        if self._ia is None:
            return False
        return bool(self._ia.get_channel_mute_status(self._ext, channel))

    # ---- patterns (visão de tracker) ---------------------------------
    def pattern_rows(self, pattern: int) -> int:
        return lib().openmpt_module_get_pattern_num_rows(self._mod, pattern)

    def format_cell(self, pattern: int, row: int, channel: int) -> tuple[str, str]:
        """Texto da célula (ex.: 'C-5 01 v64 A0F') e o mapa de cores de cada caractere."""
        L = lib()
        text = _take_string(L.openmpt_module_format_pattern_row_channel(self._mod, pattern, row, channel, 0, 1))
        hl = _take_string(L.openmpt_module_highlight_pattern_row_channel(self._mod, pattern, row, channel, 0, 1))
        return text, hl

    # ---- estado em tempo real -------------------------------------------
    def state(self) -> dict:
        L = lib()
        m = self._mod
        return {
            "order": L.openmpt_module_get_current_order(m),
            "pattern": L.openmpt_module_get_current_pattern(m),
            "row": L.openmpt_module_get_current_row(m),
            "speed": L.openmpt_module_get_current_speed(m),
            "tempo": L.openmpt_module_get_current_tempo2(m),
        }

    def channel_vu(self) -> list[float]:
        L = lib()
        return [L.openmpt_module_get_current_channel_vu_mono(self._mod, c)
                for c in range(self.num_channels)]

    # ---- metadados -------------------------------------------------------
    def meta(self, key: str) -> str:
        return _take_string(lib().openmpt_module_get_metadata(self._mod, key.encode()))

    def meta_keys(self) -> list[str]:
        return [k for k in _take_string(lib().openmpt_module_get_metadata_keys(self._mod)).split(";") if k]

    @property
    def num_channels(self) -> int:
        return lib().openmpt_module_get_num_channels(self._mod)

    @property
    def num_orders(self) -> int:
        return lib().openmpt_module_get_num_orders(self._mod)

    @property
    def num_patterns(self) -> int:
        return lib().openmpt_module_get_num_patterns(self._mod)

    def instrument_names(self) -> list[str]:
        L = lib()
        return [_take_string(L.openmpt_module_get_instrument_name(self._mod, i))
                for i in range(L.openmpt_module_get_num_instruments(self._mod))]

    def sample_names(self) -> list[str]:
        L = lib()
        return [_take_string(L.openmpt_module_get_sample_name(self._mod, i))
                for i in range(L.openmpt_module_get_num_samples(self._mod))]

    def info(self) -> dict:
        """Tudo que o arquivo revela sobre si mesmo."""
        return {
            "title": self.meta("title").strip(),
            "artist": self.meta("artist").strip(),
            "tracker": self.meta("tracker").strip(),
            "type": self.meta("type").strip(),
            "type_long": self.meta("type_long").strip(),
            "date": self.meta("date").strip(),
            "message": self.meta("message_raw").rstrip(),
            "channels": self.num_channels,
            "patterns": self.num_patterns,
            "orders": self.num_orders,
            "duration": round(self.duration, 1),
            "instruments": self.instrument_names(),
            "samples": self.sample_names(),
        }
