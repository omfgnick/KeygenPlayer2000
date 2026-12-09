"""Janela sem moldura que ainda se comporta como janela do Windows.

Sem isto, uma janela Qt com FramelessWindowHint perde o Aero Snap (arrastar
para a borda da tela), Win+setas, a animação de maximizar/minimizar e o
redimensionamento pelas bordas. Aqui devolvemos os estilos nativos e tratamos
WM_NCCALCSIZE (área cliente = janela inteira) e WM_NCHITTEST (bordas).
"""
from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes

IS_WINDOWS = sys.platform == "win32"

GWL_STYLE = -16
WS_CAPTION = 0x00C00000
WS_SYSMENU = 0x00080000
WS_THICKFRAME = 0x00040000
WS_MINIMIZEBOX = 0x00020000
WS_MAXIMIZEBOX = 0x00010000
WM_NCCALCSIZE = 0x0083
WM_NCHITTEST = 0x0084
WM_SYSCOMMAND = 0x0112
SC_MOVE = 0xF010
HTCAPTION = 2
HTLEFT, HTRIGHT, HTTOP, HTTOPLEFT, HTTOPRIGHT, HTBOTTOM, HTBOTTOMLEFT, HTBOTTOMRIGHT = 10, 11, 12, 13, 14, 15, 16, 17
SWP_FLAGS = 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020  # NOSIZE|NOMOVE|NOZORDER|NOACTIVATE|FRAMECHANGED
MONITOR_DEFAULTTONEAREST = 2


class _NCCALCSIZE_PARAMS(ctypes.Structure):
    _fields_ = [("rgrc", wintypes.RECT * 3), ("lppos", ctypes.c_void_p)]


class _MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


if IS_WINDOWS:
    _u = ctypes.windll.user32
    _u.GetWindowLongW.restype = ctypes.c_long
    _u.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    _u.SetWindowLongW.restype = ctypes.c_long
    _u.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
    _u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_uint]
    _u.IsZoomed.argtypes = [wintypes.HWND]
    _u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _u.MonitorFromWindow.restype = wintypes.HMONITOR
    _u.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    _u.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(_MONITORINFO)]
    _u.SendMessageW.argtypes = [wintypes.HWND, ctypes.c_uint, wintypes.WPARAM, wintypes.LPARAM]
    _u.SendMessageW.restype = wintypes.LPARAM


def enable(widget) -> bool:
    """Devolve os estilos nativos (snap, animações, bordas) a uma janela sem moldura."""
    if not IS_WINDOWS:
        return False
    hwnd = int(widget.winId())
    style = _u.GetWindowLongW(hwnd, GWL_STYLE)
    _u.SetWindowLongW(hwnd, GWL_STYLE,
                      style | WS_CAPTION | WS_SYSMENU | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX)
    _u.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_FLAGS)
    return True


def start_move(widget) -> bool:
    """Arrasta a janela pelo sistema (ativa o Aero Snap)."""
    if not IS_WINDOWS:
        handle = widget.window().windowHandle()
        return bool(handle and handle.startSystemMove())
    hwnd = int(widget.window().winId())
    _u.ReleaseCapture()
    _u.SendMessageW(hwnd, WM_SYSCOMMAND, SC_MOVE | HTCAPTION, 0)
    return True


def native_event(widget, event_type, message, border: int = 6):
    """Trata as mensagens de moldura. Devolve (True, resultado) ou None para o Qt seguir."""
    if not IS_WINDOWS or event_type != b"windows_generic_MSG":
        return None
    msg = wintypes.MSG.from_address(int(message))
    if msg.message == WM_NCCALCSIZE and msg.wParam:
        if _u.IsZoomed(msg.hWnd):
            # maximizada: ocupa a área de trabalho do monitor (sem cobrir a barra de tarefas)
            params = _NCCALCSIZE_PARAMS.from_address(int(msg.lParam))
            mi = _MONITORINFO()
            mi.cbSize = ctypes.sizeof(_MONITORINFO)
            mon = _u.MonitorFromWindow(msg.hWnd, MONITOR_DEFAULTTONEAREST)
            if mon and _u.GetMonitorInfoW(mon, ctypes.byref(mi)):
                params.rgrc[0] = mi.rcWork
        return True, 0
    if msg.message == WM_NCHITTEST:
        if _u.IsZoomed(msg.hWnd):
            return None
        x = ctypes.c_short(msg.lParam & 0xFFFF).value
        y = ctypes.c_short((msg.lParam >> 16) & 0xFFFF).value
        r = wintypes.RECT()
        _u.GetWindowRect(msg.hWnd, ctypes.byref(r))
        b = max(4, int(border * widget.devicePixelRatioF()))
        left, right = x < r.left + b, x >= r.right - b
        top, bottom = y < r.top + b, y >= r.bottom - b
        code = (HTTOPLEFT if top and left else HTTOPRIGHT if top and right else
                HTBOTTOMLEFT if bottom and left else HTBOTTOMRIGHT if bottom and right else
                HTLEFT if left else HTRIGHT if right else HTTOP if top else HTBOTTOM if bottom else 0)
        if code:
            return True, code
    return None
