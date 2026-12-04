"""World of Warcraft görünümü: ana pencerenin renkleri ve ayar penceresinin ttk biçemleri.

Koyu zemin, bronz kenar, altın başlık, parşömen yazı. Ayar penceresi Windows'un kendi başlık çubuğunu
kullanır (taşınır, klavye alır); Windows 11'de başlık çubuğu da aynı renklere boyanır.
"""
from __future__ import annotations

import ctypes
import tkinter as tk
from tkinter import ttk

BORDER, BG, PANEL = "#7a6a45", "#0e0c0a", "#1d1712"
GOLD, FG, DIM, NOTE, GREEN, RED, CLOSE_BG = "#ffd100", "#f1e7d0", "#9a8c74", "#e0c070", "#7fe07f", "#ff5a4a", "#7a1010"
HOVER, FIELD = "#2a2118", "#16120e"
TITLE_FONT, BODY_FONT = "Palatino Linotype", "Segoe UI"

# DwmSetWindowAttribute: koyu başlık çubuğu (Windows 10 20H1+), başlık/yazı/kenar rengi (Windows 11)
DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_BORDER_COLOR, DWMWA_CAPTION_COLOR, DWMWA_TEXT_COLOR = 20, 34, 35, 36
GA_ROOT = 2


def _colorref(color: str) -> int:
    """'#rrggbb' -> Windows COLORREF (0x00bbggrr)."""
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return r | (g << 8) | (b << 16)


def paint_title_bar(win: tk.Misc) -> None:
    """Pencerenin Windows başlık çubuğunu koyu ve altın yazılı yapar. Desteklenmiyorsa olduğu gibi kalır."""
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetAncestor(win.winfo_id(), GA_ROOT)
        dwm = ctypes.windll.dwmapi
        for attribute, value in ((DWMWA_USE_IMMERSIVE_DARK_MODE, 1), (DWMWA_CAPTION_COLOR, _colorref(PANEL)),
                                 (DWMWA_TEXT_COLOR, _colorref(GOLD)), (DWMWA_BORDER_COLOR, _colorref(BORDER))):
            data = ctypes.c_int(value)
            dwm.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(data), ctypes.sizeof(data))
    except (AttributeError, OSError):
        pass


def apply(win: tk.Misc) -> None:
    """Ayar penceresinin ttk biçemlerini kurar ("TF." ile başlayan adlar)."""
    style = ttk.Style(win)
    style.theme_use("clam")                          # renk ayarlarını dinleyen ttk teması
    body = (BODY_FONT, 10)
    style.configure("TF.TFrame", background=BG)
    style.configure("TF.TLabel", background=BG, foreground=FG, font=body)
    style.configure("TF.Heading.TLabel", background=BG, foreground=GOLD, font=(TITLE_FONT, 13, "bold"))
    style.configure("TF.Hint.TLabel", background=BG, foreground=DIM, font=(BODY_FONT, 9))
    style.configure("TF.Link.TLabel", background=BG, foreground=NOTE, font=(BODY_FONT, 9, "underline"))
    style.configure("TF.Result.TLabel", background=BG, foreground=GREEN, font=body)
    style.configure("TF.TSeparator", background=BORDER)

    field = dict(fieldbackground=FIELD, foreground=FG, bordercolor=BORDER, lightcolor=FIELD, darkcolor=FIELD,
                 insertcolor=GOLD, selectbackground=BORDER, selectforeground=GOLD, padding=4)
    style.configure("TF.TEntry", **field)
    style.map("TF.TEntry", fieldbackground=[("disabled", BG)], foreground=[("disabled", DIM)],
              bordercolor=[("focus", GOLD), ("disabled", PANEL)])
    style.configure("TF.TCombobox", background=PANEL, arrowcolor=GOLD, arrowsize=14, **field)
    style.map("TF.TCombobox",
              fieldbackground=[("disabled", BG), ("readonly", FIELD)],
              foreground=[("disabled", DIM), ("readonly", FG)],
              background=[("disabled", BG), ("active", HOVER), ("readonly", PANEL)],
              arrowcolor=[("disabled", DIM)],
              bordercolor=[("disabled", PANEL), ("focus", GOLD)],
              selectbackground=[("readonly", FIELD)], selectforeground=[("readonly", FG)])
    # Açılan liste ayrı bir pencere: renkleri seçenek veritabanından alır.
    win.option_add("*TCombobox*Listbox.background", PANEL)
    win.option_add("*TCombobox*Listbox.foreground", FG)
    win.option_add("*TCombobox*Listbox.selectBackground", BORDER)
    win.option_add("*TCombobox*Listbox.selectForeground", GOLD)
    win.option_add("*TCombobox*Listbox.font", body)

    button = dict(foreground=GOLD, bordercolor=BORDER, lightcolor=PANEL, darkcolor=PANEL, focuscolor=PANEL,
                  font=(BODY_FONT, 10, "bold"), padding=(14, 4))
    style.configure("TF.TButton", background=PANEL, **button)
    style.map("TF.TButton", background=[("disabled", BG), ("pressed", BG), ("active", HOVER)],
              foreground=[("disabled", DIM)], lightcolor=[("active", HOVER)], darkcolor=[("active", HOVER)])
    style.configure("TF.Accent.TButton", background=CLOSE_BG, **{**button, "lightcolor": CLOSE_BG,
                                                                     "darkcolor": CLOSE_BG})
    style.map("TF.Accent.TButton", background=[("pressed", "#5a0c0c"), ("active", "#962020")],
              lightcolor=[("active", "#962020")], darkcolor=[("active", "#962020")])

    style.configure("TF.TCheckbutton", background=BG, foreground=FG, font=body, focuscolor=BG,
                    indicatorbackground=FIELD, indicatorforeground=GOLD, upperbordercolor=BORDER,
                    lowerbordercolor=BORDER)
    style.map("TF.TCheckbutton", background=[("active", BG)], indicatorbackground=[("pressed", PANEL)])
