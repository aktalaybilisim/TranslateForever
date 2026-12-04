"""Oyun dışı çeviri için genel kısayol tuşu (Windows RegisterHotKey).

Kısayol kendi iş parçacığında kaydedilir; Windows tuşa basılınca o iş parçacığının mesaj kuyruğuna
WM_HOTKEY koyar. Basılınca on_press çağrılır (arayüze dokunmamalı, olayı kuyruğa koymalı).
Kısayol başka bir programda kayıtlıysa kayıt başarısız olur: registered False kalır.
"""
from __future__ import annotations

import ctypes
import threading
from ctypes import wintypes

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_NOREPEAT = 0x0001, 0x0002, 0x0004, 0x4000
WM_HOTKEY, WM_QUIT = 0x0312, 0x0012
HOTKEY_ID = 1

# Ayarlarda seçilebilen kısayollar. Ctrl+Alt kullanılmaz: Türkçe klavyede Ctrl+Alt AltGr'dir
# (AltGr+T = ₺), kısayol olarak kaydedilirse o karakter yazılamaz olur.
CHOICES = [
    ("", "Kapalı"),
    ("ctrl+shift+space", "Ctrl+Shift+Space"),
    ("ctrl+shift+y", "Ctrl+Shift+Y"),
    ("ctrl+f12", "Ctrl+F12"),
]
DEFAULT = "ctrl+shift+space"
LABELS = dict(CHOICES)

_MODIFIERS = {"ctrl": MOD_CONTROL, "shift": MOD_SHIFT, "alt": MOD_ALT}
_KEYS = {"space": 0x20, **{f"f{n}": 0x6F + n for n in range(1, 13)}}

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
_user32.RegisterHotKey.restype = wintypes.BOOL
_user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
_user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
_user32.GetMessageW.restype = wintypes.BOOL
_user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
_kernel32.GetCurrentThreadId.restype = wintypes.DWORD


def parse(combo: str) -> tuple[int, int] | None:
    """'ctrl+shift+space' -> (MOD_CONTROL | MOD_SHIFT, VK_SPACE). Tanınmazsa None."""
    parts = [part.strip().lower() for part in (combo or "").split("+") if part.strip()]
    if len(parts) < 2:
        return None
    modifiers = 0
    for part in parts[:-1]:
        if part not in _MODIFIERS:
            return None
        modifiers |= _MODIFIERS[part]
    key = parts[-1]
    if key in _KEYS:
        vk = _KEYS[key]
    elif len(key) == 1 and key.isascii() and key.isalnum():
        vk = ord(key.upper())
    else:
        return None
    return modifiers, vk


def label(combo: str) -> str:
    return LABELS.get(combo, combo)


class Hotkey(threading.Thread):
    def __init__(self, combo: str, on_press):
        super().__init__(daemon=True, name="hotkey")
        self.combo = combo
        self.on_press = on_press
        self.registered = False
        self.ready = threading.Event()               # kayıt denendi (başarılı ya da değil)
        self._thread_id = 0

    def run(self) -> None:
        self._thread_id = _kernel32.GetCurrentThreadId()
        parsed = parse(self.combo)
        if parsed:
            modifiers, vk = parsed
            self.registered = bool(_user32.RegisterHotKey(None, HOTKEY_ID, modifiers | MOD_NOREPEAT, vk))
        self.ready.set()
        if not self.registered:
            return
        try:
            msg = wintypes.MSG()
            while _user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                    self.on_press()
        finally:
            _user32.UnregisterHotKey(None, HOTKEY_ID)

    def stop(self) -> None:
        if self._thread_id:
            _user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)


def start(combo: str, on_press, timeout: float = 1.0) -> Hotkey:
    """Kısayolu kaydeder; kayıt sonucunu bekleyip döner (registered ile bakılır)."""
    thread = Hotkey(combo, on_press)
    thread.start()
    thread.ready.wait(timeout)
    return thread
