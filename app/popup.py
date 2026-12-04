"""Oyun dışı çevirinin küçük penceresi: seçilen metin, çevirisi ve Kopyala / Yerine yaz / Kapat.

Fare imlecinin yanında açılır, oyunun koyu ve altın görünümündedir. Esc, ✕ ya da başka bir
pencereye tıklamak kapatır. Çeviri metni seçilip bir kısmı da kopyalanabilir.
"""
from __future__ import annotations

import ctypes
import tkinter as tk
import tkinter.font as tkfont
from ctypes import wintypes
from tkinter import ttk

import theme
from i18n import tr

WIDTH = 440
ORIGINAL_PREVIEW = 160                               # seçilen metnin gösterilen kısmı (karakter)


def _cursor() -> tuple[int, int]:
    point = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y


def _text_height(text: str, font: tkfont.Font, width: int, most: int = 14) -> int:
    """Metnin width piksele sözcük sözcük sarıldığında kaç satır tuttuğu (en çok most)."""
    space = font.measure(" ")
    lines = 0
    for paragraph in text.split("\n"):
        lines += 1
        used = 0
        for word in paragraph.split(" "):
            size = font.measure(word)
            if used and used + space + size > width:
                lines += 1
                used = size
            else:
                used += (space if used else 0) + size
            while used > width:                      # tek başına satıra sığmayan uzun sözcük
                lines += 1
                used -= width
    return max(1, min(most, lines))


def show(root: tk.Tk, original: str, result: str, error: str, on_copy, on_replace) -> tk.Toplevel:
    """on_copy(result) ve on_replace(result) düğmelere basılınca çağrılır; on_replace None ise
    Yerine yaz düğmesi gösterilmez."""
    win = tk.Toplevel(root)
    win.withdraw()
    win.overrideredirect(True)                       # oyun penceresi gibi kenarlıksız, bronz çerçeveli
    win.attributes("-topmost", True)
    win.configure(bg=theme.BORDER)
    theme.apply(win)
    body = tk.Frame(win, bg=theme.BG)
    body.pack(fill="both", expand=True, padx=1, pady=1)

    header = tk.Frame(body, bg=theme.PANEL)
    header.pack(fill="x")
    tk.Label(header, text="TranslateForever", bg=theme.PANEL, fg=theme.GOLD,
             font=(theme.TITLE_FONT, 11, "bold")).pack(side="left", padx=8, pady=2)
    close = tk.Label(header, text="✕", bg=theme.CLOSE_BG, fg=theme.GOLD, font=(theme.BODY_FONT, 10, "bold"),
                     width=3, cursor="hand2")
    close.pack(side="right", padx=4, pady=3)

    preview = " ".join(original.split())
    if len(preview) > ORIGINAL_PREVIEW:
        preview = preview[:ORIGINAL_PREVIEW] + "…"
    tk.Label(body, text=preview, bg=theme.BG, fg=theme.DIM, font=(theme.BODY_FONT, 9), wraplength=WIDTH - 24,
             justify="left", anchor="w").pack(fill="x", padx=12, pady=(8, 2))

    shown = result if not error else tr("Çeviri yapılamadı: ") + error
    font = tkfont.Font(root=win, family=theme.BODY_FONT, size=11)
    text = tk.Text(body, bg=theme.BG, fg=theme.RED if error else theme.FG, bd=0, wrap="word",
                   font=font, height=_text_height(shown, font, WIDTH - 2 - 24 - 6), width=1,
                   highlightthickness=0, padx=0, pady=0, insertbackground=theme.FG)
    text.insert("1.0", shown)
    text.configure(state="disabled")                 # okunur; fareyle seçilip kopyalanabilir
    text.pack(fill="both", expand=True, padx=12, pady=(2, 6))

    note = tk.Label(body, text="", bg=theme.BG, fg=theme.NOTE, font=(theme.BODY_FONT, 9), anchor="w")
    note.pack(fill="x", padx=12)

    def close_popup(_event=None):
        if win.winfo_exists():
            win.destroy()

    buttons = ttk.Frame(body, style="TF.TFrame")
    buttons.pack(fill="x", padx=12, pady=(4, 10))
    ttk.Button(buttons, text=tr("Kapat"), command=close_popup, style="TF.TButton").pack(side="right")
    if not error:
        def replace():
            close_popup()
            on_replace(result)

        def copy():
            on_copy(result)
            note.configure(text=tr("✔ panoya kopyalandı (Ctrl+V ile yapıştırın)"))
            win.after(900, close_popup)

        if on_replace is not None:
            ttk.Button(buttons, text=tr("Yerine yaz"), command=replace, style="TF.TButton").pack(side="right", padx=6)
        copy_button = ttk.Button(buttons, text=tr("Kopyala"), command=copy, style="TF.Accent.TButton")
        copy_button.pack(side="right", padx=(0, 6) if on_replace is None else 0)
        win.bind("<Return>", lambda _e: copy())

    close.bind("<Button-1>", close_popup)
    win.bind("<Escape>", close_popup)

    def focus_left(_event=None):
        # Odak bu uygulamanın dışına çıktıysa (başka bir pencereye tıklandı) kapanır.
        win.after(150, lambda: win.winfo_exists() and win.focus_get() is None and close_popup())

    win.bind("<FocusOut>", focus_left)

    # İmlecin sağ altında aç; ekrandan taşmasın.
    win.update_idletasks()
    width, height = WIDTH, win.winfo_reqheight()
    x, y = _cursor()
    screen_w, screen_h = win.winfo_screenwidth(), win.winfo_screenheight()
    x = min(max(0, x + 12), screen_w - width - 8)
    y = y + 18 if y + 18 + height < screen_h - 40 else max(0, y - height - 12)
    win.geometry(f"{width}x{height}+{x}+{y}")
    win.deiconify()
    win.lift()
    win.focus_force()
    return win
