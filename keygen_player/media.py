"""Integração com o Windows: teclas de mídia e o painel de mídia do sistema (SMTC).

Com o SMTC, o app aparece no overlay de volume/mídia do Windows com título e
artista, e as teclas ⏯ ⏭ ⏮ do teclado passam a controlá-lo. Se o SMTC não
estiver disponível, registra as teclas de mídia como atalhos globais.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes

from PySide6.QtCore import QAbstractNativeEventFilter, QObject, Signal

WM_HOTKEY = 0x0312
VK = {"play": 0xB3, "next": 0xB0, "prev": 0xB1, "stop": 0xB2}


class MediaKeys(QObject):
    play_pause = Signal()
    next = Signal()
    prev = Signal()
    stop = Signal()
    _button = Signal(int)

    def __init__(self, hwnd: int, parent=None):
        super().__init__(parent)
        self.mode = "off"
        self._smtc = None
        self._token = None
        self._filter = None
        self._button.connect(self._dispatch)
        try:
            self._init_smtc(hwnd)
            self.mode = "smtc"
        except Exception:
            self._smtc = None
            if self._init_hotkeys():
                self.mode = "hotkeys"

    # ---- SMTC ----------------------------------------------------------------
    def _init_smtc(self, hwnd: int) -> None:
        from winrt.windows.media.interop import get_for_window

        smtc = get_for_window(hwnd)
        smtc.is_enabled = True
        smtc.is_play_enabled = True
        smtc.is_pause_enabled = True
        smtc.is_stop_enabled = True
        smtc.is_next_enabled = True
        smtc.is_previous_enabled = True
        self._token = smtc.add_button_pressed(self._on_button)
        self._smtc = smtc
        self.set_info("KEYGEN PLAYER 2000", "Museu da música de keygen", "")

    def _on_button(self, _sender, args) -> None:
        # chamado numa thread do Windows: repassa para a thread da interface via sinal
        self._button.emit(int(args.button))

    def _dispatch(self, button: int) -> None:
        # SystemMediaTransportControlsButton: PLAY=0, PAUSE=1, STOP=2, NEXT=6, PREVIOUS=7
        if button in (0, 1):
            self.play_pause.emit()
        elif button == 2:
            self.stop.emit()
        elif button == 6:
            self.next.emit()
        elif button == 7:
            self.prev.emit()

    def set_info(self, title: str, artist: str, album: str) -> None:
        if self._smtc is None:
            return
        try:
            from winrt.windows.media import MediaPlaybackType
            du = self._smtc.display_updater
            du.type = MediaPlaybackType.MUSIC
            du.music_properties.title = title
            du.music_properties.artist = artist
            du.music_properties.album_title = album
            du.update()
        except Exception:
            pass

    def set_state(self, state: str) -> None:
        if self._smtc is None:
            return
        try:
            from winrt.windows.media import MediaPlaybackStatus
            self._smtc.playback_status = {
                "play": MediaPlaybackStatus.PLAYING, "pause": MediaPlaybackStatus.PAUSED,
            }.get(state, MediaPlaybackStatus.STOPPED)
        except Exception:
            pass

    # ---- alternativa: atalhos globais -------------------------------------
    def _init_hotkeys(self) -> bool:
        user32 = ctypes.windll.user32
        ok = False
        for i, name in enumerate(("play", "next", "prev", "stop"), start=1):
            ok |= bool(user32.RegisterHotKey(None, 0x4B50 + i, 0, VK[name]))
        if ok:
            self._filter = _HotkeyFilter(self)
            from PySide6.QtCore import QCoreApplication
            QCoreApplication.instance().installNativeEventFilter(self._filter)
        return ok

    def close(self) -> None:
        if self._smtc is not None and self._token is not None:
            try:
                self._smtc.remove_button_pressed(self._token)
                self._smtc.is_enabled = False
            except Exception:
                pass
        if self.mode == "hotkeys":
            for i in range(1, 5):
                ctypes.windll.user32.UnregisterHotKey(None, 0x4B50 + i)


class _HotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, keys: MediaKeys):
        super().__init__()
        self.keys = keys

    def nativeEventFilter(self, event_type, message):
        if event_type == b"windows_generic_MSG":
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY:
                idx = msg.wParam - 0x4B50
                {1: self.keys.play_pause, 2: self.keys.next, 3: self.keys.prev,
                 4: self.keys.stop}.get(idx, lambda: None) and \
                    {1: self.keys.play_pause, 2: self.keys.next, 3: self.keys.prev,
                     4: self.keys.stop}[idx].emit()
                return True, 0
        return False, 0
