"""TranslateForever masaüstü köprüsü: oyundan gelen kareleri çevirir, sonucu oyuna geri yazar
ya da kendi penceresinde gösterir. Arka planda açık kalmalıdır; ✕ pencereyi yalnızca gizler."""
from __future__ import annotations

import ctypes
import json
import logging
import logging.handlers
import os
import queue
import sys
import threading
import winreg
import time
import tkinter as tk
import winsound
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, "frozen", False):                    # tek dosyalık .exe: ayarlar ve günlükler exe'nin yanında durur
    ROOT_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    ROOT_DIR = os.path.dirname(APP_DIR)
sys.path.insert(0, APP_DIR)

import bridge  # noqa: E402
import i18n  # noqa: E402
import settings  # noqa: E402
import shortcut  # noqa: E402
import translator  # noqa: E402
from i18n import tr  # noqa: E402
from translator import TranslationError, Translator  # noqa: E402

CONFIG_PATH = os.path.join(ROOT_DIR, "config.json")
LOG_PATH = os.path.join(ROOT_DIR, "app.log")
TRACE_PATH = os.path.join(ROOT_DIR, "bridge.log")    # sorun ayıklama: hangi kare geldi, ne oldu (metin yazılmaz)
SHOW_FLAG = os.path.join(ROOT_DIR, "show.flag")      # ikinci kez başlatılınca pencereyi geri çağırır
MUTEX_NAME = "TranslateForeverBridgeSingleInstance"
DEFAULT_CONFIG = {
    "my_language": "tr",
    "game_language": "en",
    "ui_language": "",                               # "tr" / "en"; boşsa Windows'un diline göre
    "provider": "google",
    "service": "google",
    "openai": {"base_url": "", "model": "", "api_key": "", "extra": {}},
    "sound": True,
    "opacity": 0.94,
    "font_size": 11,
    "game_window_title": "World of Warcraft",
    "window_auto_send": True,
    "style": "everyday",                             # yapay zekâ çevirisinin tarzı: everyday · plain · polite
    "window": {"x": 40, "y": 420, "w": 480, "h": 260},
}
# Ayar penceresinin ya da elle düzenlemenin değiştirdiği anahtarlar (yeniden okunurken bunlar alınır).
SETTINGS_KEYS = ("ui_language", "my_language", "game_language", "provider", "service", "openai", "sound",
                 "window_auto_send", "style")
CHAT_BYTE_LIMIT = 255
LANGUAGE_TARGET = "my:lang"                          # eklenti isteği: kendi dilime çevir, dilin kodunu da söyle
AUTO_MIN_SECONDS, AUTO_MAX_SECONDS = 0.20, 5.0       # eklenti köprünün yazmasını 6 sn bekler
RETURN_MIN_SECONDS, RETURN_MAX_SECONDS = 0.10, 3.3   # eklenti geri dönüşü 4 sn bekler

# World of Warcraft arayüzünün renkleri (theme.py): koyu zemin, bronz kenar, altın başlık, parşömen yazı
from theme import BG, BODY_FONT, BORDER, CLOSE_BG, DIM, FG, GOLD, GREEN, NOTE, PANEL, RED, TITLE_FONT  # noqa: E402,F401


# Sağ tık menüsü; None ayraçtır. Dil değişince aynı sırayla yeniden adlandırılır.
STARTUP_LABEL = "Windows açılınca başlat (oyun açılınca görünür)"
SHORTCUT_LABEL = "Masaüstüne ve Başlat menüsüne kısayol ekle"
SHORTCUT_KEY = "shortcut_for"                        # config.json: kısayolların yazıldığı exe
MENU_LABELS = ("Ayarlar (diller, çeviri servisi, anahtar)...", None, "Temizle", "Tanılama görüntüsü kaydet",
               "Ayar dosyasını aç", None, STARTUP_LABEL, SHORTCUT_LABEL, "Gizle (arka planda çalışır)",
               "Tamamen kapat")

# Windows açılışında başlatma: kullanıcının "Run" kaydı (yönetici izni gerekmez). Bu yolla başlayan
# köprü gizli bekler; oyun penceresi bulununca görünür, oyun kapanınca yine gizlenir.
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "TranslateForever"
WITH_GAME_ARG = "--with-game"


def startup_command() -> str:
    """Windows açılışında çalışacak komut: exe ya da (kaynaktan çalışırken) pythonw ile main.pyw."""
    if getattr(sys, "frozen", False):
        return f'"{os.path.abspath(sys.executable)}" {WITH_GAME_ARG}'
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    if os.path.exists(pythonw):
        python = pythonw
    return f'"{python}" "{os.path.abspath(__file__)}" {WITH_GAME_ARG}'


def shortcut_target() -> tuple[str, str, str]:
    """Kısayolun açacağı: program, argümanlar ve simge (exe ya da kaynaktan çalışırken pythonw)."""
    if getattr(sys, "frozen", False):
        exe = os.path.abspath(sys.executable)
        return exe, "", exe
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    return (pythonw if os.path.exists(pythonw) else python), f'"{os.path.abspath(__file__)}"', ""


def startup_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, RUN_NAME)
        return True
    except OSError:
        return False


def set_startup(on: bool) -> None:
    """Windows açılışında başlatmayı açar/kapatır. Hata olursa OSError fırlatır."""
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if on:
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            try:
                winreg.DeleteValue(key, RUN_NAME)
            except FileNotFoundError:
                pass


def placeholder() -> str:
    return tr("Yazmak için tıkla · kendi dilinde yaz, Enter → oyuna gönderilir (/1, /p, /w İsim)")


RAW_MARK = "[[TF>]]"                                 # eklenti bu işareti silip metni çevirmeden gönderir
WHISPER_NAME_WORDS = {"/w": 1, "/whisper": 1, "/t": 1, "/tell": 1, "/cw": 2}
GWL_EXSTYLE, WS_EX_NOACTIVATE, GA_ROOT, SW_HIDE, SW_SHOWNOACTIVATE = -20, 0x08000000, 2, 0, 4
HWND_TOPMOST, SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE = -1, 0x0001, 0x0002, 0x0010
MIN_WIDTH, MIN_HEIGHT = 300, 150


trace = logging.getLogger("bridge-trace")


def setup_trace() -> None:
    handler = logging.handlers.RotatingFileHandler(TRACE_PATH, maxBytes=200_000, backupCount=1, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%H:%M:%S"))
    trace.addHandler(handler)
    trace.setLevel(logging.INFO)
    trace.propagate = False


def split_command(text: str) -> tuple[str, str]:
    """'/1 merhaba' -> ('/1', 'merhaba');  '/w Jaina selam' -> ('/w Jaina', 'selam');  önek yoksa ('', metin)."""
    words = text.split()
    if not words or not words[0].startswith("/"):
        return "", text
    take = 1 + WHISPER_NAME_WORDS.get(words[0].lower(), 0)
    if len(words) <= take:
        return "", text
    return " ".join(words[:take]), " ".join(words[take:])


def read_config() -> dict | None:
    """config.json'u varsayılanların üzerine okur. Dosya bozuksa (yazım hatası) None döner."""
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            saved = json.load(f)
    except FileNotFoundError:
        save_config(config)
        return config
    except (OSError, ValueError):
        return None
    for key, value in saved.items():
        if isinstance(value, dict) and isinstance(config.get(key), dict):
            config[key].update(value)
        else:
            config[key] = value
    return config


def load_config() -> dict:
    config = read_config()
    if config is None:
        logging.error("config.json okunamadı; varsayılan ayarlar kullanılıyor")
        config = json.loads(json.dumps(DEFAULT_CONFIG))
    return config


def config_mtime() -> float:
    try:
        return os.path.getmtime(CONFIG_PATH)
    except OSError:
        return 0.0


def save_config(config: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


# ---- pano ----------------------------------------------------------------------------
_user32, _kernel32 = bridge.user32, bridge.kernel32
_user32.OpenClipboard.argtypes = [wintypes.HWND]
_user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
_user32.SetClipboardData.restype = wintypes.HANDLE
_user32.GetClipboardData.argtypes = [wintypes.UINT]
_user32.GetClipboardData.restype = wintypes.HANDLE
_user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
_kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
_kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
_kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
_kernel32.GlobalLock.restype = ctypes.c_void_p
_kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
_kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateMutexW.restype = wintypes.HANDLE
_user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * 4 + [wintypes.UINT]
CF_UNICODETEXT, GMEM_MOVEABLE, ERROR_ALREADY_EXISTS = 13, 0x0002, 183


def _open_clipboard() -> bool:
    for _ in range(10):
        if _user32.OpenClipboard(None):
            return True
        time.sleep(0.02)
    return False


def set_clipboard(text: str) -> bool:
    data = text.encode("utf-16-le") + b"\0\0"
    if not _open_clipboard():
        return False
    try:
        _user32.EmptyClipboard()
        handle = _kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        pointer = _kernel32.GlobalLock(handle)
        if not pointer:
            return False
        ctypes.memmove(pointer, data, len(data))
        _kernel32.GlobalUnlock(handle)
        return bool(_user32.SetClipboardData(CF_UNICODETEXT, handle))
    finally:
        _user32.CloseClipboard()


def get_clipboard() -> str | None:
    """Panodaki metni döndürür; metin yoksa None."""
    if not _user32.IsClipboardFormatAvailable(CF_UNICODETEXT) or not _open_clipboard():
        return None
    try:
        handle = _user32.GetClipboardData(CF_UNICODETEXT)
        pointer = _kernel32.GlobalLock(handle) if handle else None
        if not pointer:
            return None
        try:
            return ctypes.wstring_at(pointer)
        finally:
            _kernel32.GlobalUnlock(handle)
    finally:
        _user32.CloseClipboard()


class App:
    def __init__(self, with_game: bool = False):
        self.with_game = with_game                       # Windows açılışından: oyunla birlikte görün/gizlen
        self._shown_for_game = False
        self.config = load_config()
        i18n.set_language(self.config.get("ui_language"))
        self.translator = Translator(self.config)
        self.game_found = False
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.events: queue.Queue = queue.Queue()
        self.delivery_lock = threading.Lock()            # pano ve tuş gönderimi sırayla yapılır
        self.collapsed = False
        self.hidden = False
        self._ticks = 0
        self._config_mtime = config_mtime()

        self.root = root = tk.Tk()
        root.title("TranslateForever")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-alpha", float(self.config["opacity"]))
        root.configure(bg=BORDER)
        w = self.config["window"]
        self.expanded_height = max(MIN_HEIGHT, int(w["h"]))
        self.expanded_width = max(MIN_WIDTH, int(w["w"]))
        root.geometry(f"{max(MIN_WIDTH, int(w['w']))}x{self.expanded_height}+{w['x']}+{w['y']}")
        root.update_idletasks()
        self.hwnd = _user32.GetAncestor(root.winfo_id(), GA_ROOT)
        self._set_activatable(False)                     # tıklanınca klavyeyi oyundan almaz

        size = int(self.config["font_size"])
        font, small = (BODY_FONT, size), (BODY_FONT, max(size - 2, 8))

        self.body = body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=1, pady=1)

        self.header = header = tk.Frame(body, bg=PANEL)
        header.pack(fill="x")
        title = tk.Label(header, text="TranslateForever", bg=PANEL, fg=GOLD, font=(TITLE_FONT, size + 1, "bold"))
        title.pack(side="left", padx=(8, 8), pady=2)
        self.status = tk.Label(header, text=tr("● oyun aranıyor"), bg=PANEL, fg=DIM, font=small)
        self.status.pack(side="left")
        close = tk.Label(header, text="✕", bg=CLOSE_BG, fg=GOLD, font=(BODY_FONT, size, "bold"), width=3, cursor="hand2")
        close.pack(side="right", padx=(2, 4), pady=3)
        close.bind("<Button-1>", lambda _e: self.hide())
        self.collapse_button = tk.Label(header, text="—", bg=PANEL, fg=GOLD, font=(BODY_FONT, size, "bold"),
                                        width=3, cursor="hand2")
        self.collapse_button.pack(side="right", pady=3)
        self.collapse_button.bind("<Button-1>", lambda _e: self.toggle_collapse())
        self.gear = gear = tk.Label(header, text=tr("Ayarlar"), bg=PANEL, fg=GOLD, font=small, cursor="hand2")
        gear.pack(side="right", padx=(0, 6), pady=3)
        gear.bind("<Button-1>", lambda _e: self.open_settings())
        for widget in (header, title, self.status):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<Double-Button-1>", lambda _e: self.toggle_collapse())

        # Küçültülmüş hâl: yalnızca "TF ●" yazan küçük bir düğme. Tıklayınca açılır, sürükleyince taşınır.
        self.mini = mini = tk.Frame(body, bg=PANEL, cursor="hand2")
        mini_title = tk.Label(mini, text="TF", bg=PANEL, fg=GOLD, font=(TITLE_FONT, size + 1, "bold"))
        mini_title.pack(side="left", padx=(8, 2), pady=3)
        self.mini_dot = tk.Label(mini, text="●", bg=PANEL, fg=DIM, font=small)
        self.mini_dot.pack(side="left", padx=(0, 8), pady=3)
        for widget in (mini, mini_title, self.mini_dot):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<ButtonRelease-1>", self._mini_release)

        self.bottom = bottom = tk.Frame(body, bg=PANEL)
        bottom.pack(fill="x", side="bottom")
        grip = tk.Label(bottom, text="◢", bg=PANEL, fg=DIM, font=small, cursor="size_nw_se")
        grip.pack(side="right", padx=(0, 2))
        grip.bind("<ButtonPress-1>", self._drag_start)
        grip.bind("<B1-Motion>", self._resize)
        self.entry = tk.Entry(bottom, bg=PANEL, fg=DIM, insertbackground=FG, bd=0, font=font)
        self.entry.pack(fill="x", padx=8, pady=6)
        self.entry.insert(0, placeholder())
        self.entry.bind("<Button-1>", self._start_typing)
        self.entry.bind("<FocusOut>", self._stop_typing)
        self.entry.bind("<Escape>", lambda _e: self._leave_typing())
        self.entry.bind("<Return>", self._entry_submit)

        self.log = tk.Text(body, bg=BG, fg=FG, bd=0, wrap="word", font=font, padx=10, pady=6,
                           state="disabled", cursor="arrow", highlightthickness=0, spacing3=2)
        self.log.pack(fill="both", expand=True)
        self.log.tag_configure("meta", foreground=GOLD, font=small, spacing1=6)
        self.log.tag_configure("original", foreground=DIM)
        self.log.tag_configure("incoming", foreground=FG, lmargin1=12, lmargin2=12)
        self.log.tag_configure("outgoing", foreground=GREEN, lmargin1=12, lmargin2=12)
        self.log.tag_configure("note", foreground=NOTE, font=small, lmargin1=12, lmargin2=12)
        self.log.tag_configure("error", foreground=RED, lmargin1=12, lmargin2=12)

        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label=tr(MENU_LABELS[0]), command=self.open_settings)
        self.menu.add_separator()
        self.menu.add_command(label=tr(MENU_LABELS[2]), command=self._clear)
        self.menu.add_command(label=tr(MENU_LABELS[3]), command=self._save_diagnostic)
        self.menu.add_command(label=tr(MENU_LABELS[4]), command=lambda: os.startfile(CONFIG_PATH))
        self.menu.add_separator()
        self.startup_var = tk.BooleanVar(value=startup_enabled())
        self.menu.add_checkbutton(label=tr(MENU_LABELS[6]), variable=self.startup_var, command=self._toggle_startup)
        self.menu.add_command(label=tr(MENU_LABELS[7]), command=self._create_shortcuts)
        self.menu.add_command(label=tr(MENU_LABELS[8]), command=self.hide)
        self.menu.add_command(label=tr(MENU_LABELS[9]), command=self.quit)
        for widget in (self.log, header, title, self.status, mini, mini_title, self.mini_dot):
            widget.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        self._write([(tr("Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
                         "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
                         "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Esc vazgeçer."), "note")])

        self._write([self._provider_note()])
        self._auto_shortcuts()
        self.reader = bridge.BridgeReader(
            on_frame=lambda frame: self.events.put(("frame", frame)),
            on_status=lambda found: self.events.put(("status", found)),
            title=self.config["game_window_title"],
        )
        self.reader.start()
        if self.with_game:                               # oyun açılana kadar gizli bekler
            self.hide()
        root.after(40, self._drain)

    # ---- pencere -------------------------------------------------------------------
    def _drag_start(self, event):
        self._drag = (event.x_root, event.y_root, self.root.winfo_x(), self.root.winfo_y(),
                      self.root.winfo_width(), self.root.winfo_height())

    def _drag_move(self, event):
        x0, y0, wx, wy, _w, _h = self._drag
        self.root.geometry(f"+{wx + event.x_root - x0}+{wy + event.y_root - y0}")

    def _resize(self, event):
        x0, y0, _wx, _wy, w, h = self._drag
        self.expanded_height = max(MIN_HEIGHT, h + event.y_root - y0)
        self.root.geometry(f"{max(MIN_WIDTH, w + event.x_root - x0)}x{self.expanded_height}")

    def _mini_release(self, event):
        """Küçük düğmeye tıklandıysa (sürüklenmediyse) pencereyi açar."""
        x0, y0 = self._drag[0], self._drag[1]
        if abs(event.x_root - x0) < 4 and abs(event.y_root - y0) < 4:
            self.toggle_collapse()

    def toggle_collapse(self):
        """Pencereyi küçük bir "TF ●" düğmesine küçültür ya da eski boyutuna getirir. Sol üst köşe
        yerinde kalır: düğme başlığın ("TranslateForever") olduğu yerde durur. Açılırken pencere ekranın
        sağından taşacaksa sola kaydırılır."""
        x, y = self.root.winfo_x(), self.root.winfo_y()
        if self.collapsed:
            self.mini.pack_forget()
            self.header.pack(fill="x")
            self.bottom.pack(fill="x", side="bottom")
            self.log.pack(fill="both", expand=True)
            screen = self.root.winfo_screenwidth()
            if x < screen:                               # ana ekrandaysa sağdan taşmasın
                x = max(0, min(x, screen - self.expanded_width))
            self.root.geometry(f"{self.expanded_width}x{self.expanded_height}+{x}+{y}")
            self.log.see("end")
        else:
            self.expanded_width, self.expanded_height = self.root.winfo_width(), self.root.winfo_height()
            self.log.pack_forget()
            self.bottom.pack_forget()
            self.header.pack_forget()
            self.mini.pack(fill="both", expand=True)
            self.root.update_idletasks()
            w, h = self.mini.winfo_reqwidth() + 2, self.mini.winfo_reqheight() + 2
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.collapsed = not self.collapsed

    def _set_activatable(self, on: bool):
        """Pencere normalde odak almaz; yalnızca yazı kutusuna tıklanınca klavyeyi alır."""
        style = _user32.GetWindowLongPtrW(self.hwnd, GWL_EXSTYLE)
        style = style & ~WS_EX_NOACTIVATE if on else style | WS_EX_NOACTIVATE
        _user32.SetWindowLongPtrW(self.hwnd, GWL_EXSTYLE, style)

    def _follow_game(self, found: bool):
        """Windows açılışından başladıysa: oyun açılınca görün, kapanınca gizlen. Oyun açıkken ✕ ile
        gizlenen pencereye dokunulmaz."""
        if not self.with_game:
            return
        if found and not self._shown_for_game:
            self._shown_for_game = True
            self.show()
        elif not found and self._shown_for_game:
            self._shown_for_game = False
            self.hide()

    def _toggle_startup(self):
        want = bool(self.startup_var.get())
        try:
            set_startup(want)
        except OSError:
            logging.exception("Windows başlangıç ayarı değiştirilemedi")
            self.startup_var.set(startup_enabled())
            self._write([(tr("Windows başlangıç ayarı değiştirilemedi."), "error")])
            return
        self._write([(tr("Windows açılınca başlayacak; oyun açılınca pencere görünür.") if want
                      else tr("Windows açılışından kaldırıldı."), "note")])

    def _create_shortcuts(self) -> bool:
        """Program kapatılınca yeniden açmak için masaüstüne ve Başlat menüsüne kısayol koyar.
        Klasör taşındıysa yeniden seçmek kısayolu yeni yere günceller."""
        target, arguments, icon = shortcut_target()
        try:
            shortcut.create(target, arguments, ROOT_DIR, icon, "TranslateForever")
        except Exception:                                # pencereli exe'de yakalanmayan hata sessizce kaybolur
            logging.exception("Kısayol oluşturulamadı")
            self._write([(tr("Kısayol oluşturulamadı."), "error")])
            return False
        self._remember_shortcuts(target)
        self._write([(tr("Kısayol eklendi: masaüstünde ve Başlat menüsünde TranslateForever. "
                         "Programı kapattıktan sonra oradan açabilirsiniz."), "note")])
        return True

    def _remember_shortcuts(self, target: str) -> None:
        """Kısayolun hangi exe için yazıldığını saklar; aynı exe bir daha kendiliğinden yazmaz."""
        self.config[SHORTCUT_KEY] = target
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")

    def _auto_shortcuts(self):
        """İlk açılışta (ya da klasör taşınınca) kısayolları kendiliğinden ekler. Kullanıcı sonra
        silerse aynı exe yeniden eklemez; menüdeki seçenekle her zaman yeniden eklenebilir."""
        if not getattr(sys, "frozen", False):            # kaynaktan çalışırken masaüstüne bir şey konmaz
            return
        if self.config.get(SHORTCUT_KEY) != shortcut_target()[0]:
            self._create_shortcuts()

    def hide(self):
        self.hidden = True
        _user32.ShowWindow(self.hwnd, SW_HIDE)

    def show(self):
        self.hidden = False
        _user32.ShowWindow(self.hwnd, SW_SHOWNOACTIVATE)    # oyunun klavye odağına dokunmaz
        _user32.SetWindowPos(self.hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

    def quit(self):
        self.reader.stop()
        fresh = read_config()                            # elle yapılan son düzenlemeyi ezme
        if fresh is not None:
            for key in SETTINGS_KEYS:
                self.config[key] = fresh[key]
        x, y, w, h = self.root.winfo_x(), self.root.winfo_y(), self.root.winfo_width(), self.root.winfo_height()
        if self.collapsed:                               # açık hâlin yeri ve boyutu kaydedilir
            w, h = self.expanded_width, self.expanded_height
        self.config["window"] = {"x": x, "y": y, "w": w, "h": h}
        try:
            save_config(self.config)
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()

    # ---- günlük --------------------------------------------------------------------
    def _write(self, parts):
        self.log.configure(state="normal")
        for text, tag in parts:
            self.log.insert("end", text + "\n", tag)
        if int(self.log.index("end-1c").split(".")[0]) > 400:
            self.log.delete("1.0", "100.0")
        self.log.configure(state="disabled")
        self.log.see("end")

    def _clear(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def _save_diagnostic(self):
        hwnd = bridge.find_game_window(self.config["game_window_title"])
        if not hwnd:
            self._write([(tr("Oyun penceresi bulunamadı."), "error")])
            return
        pixels = bridge.Capture().grab(*bridge.client_origin(hwnd))
        if pixels is None:
            self._write([(tr("Ekran görüntüsü alınamadı."), "error")])
            return
        path = os.path.join(ROOT_DIR, "tanilama.bmp")
        bridge.save_bmp(path, pixels)
        self._write([(tr("Kaydedildi: {}").format(path), "note")])

    # ---- olaylar -------------------------------------------------------------------
    def _drain(self):
        try:
            while True:
                kind, data = self.events.get_nowait()
                if kind == "status":
                    self.game_found = bool(data)
                    self.status.configure(text=tr("● oyun bağlı" if data else "● oyun aranıyor"),
                                          fg=GREEN if data else DIM)
                    self.mini_dot.configure(fg=GREEN if data else DIM)
                    self._follow_game(bool(data))
                elif kind == "frame":
                    self._on_frame(data)
                elif kind == "done":
                    data()
        except queue.Empty:
            pass
        self._ticks += 1
        if self._ticks % 12 == 0 and os.path.exists(SHOW_FLAG):     # Baslat.bat yeniden çalıştırıldı
            try:
                os.remove(SHOW_FLAG)
            except OSError:
                pass
            self.show()
        if self._ticks % 25 == 0 and config_mtime() != self._config_mtime:    # ayar dosyası düzenlendi
            self._reload_config()
        self.root.after(40, self._drain)

    def _provider_note(self) -> tuple[str, str]:
        pair = f"{self.config['my_language']} ↔ {self.config['game_language']}"
        if self.translator.uses_llm():
            model = self.config["openai"].get("model")
            return tr("Çeviri ({}): yapay zekâ ({}); yanıt vermezse Google.").format(pair, model), "note"
        if self.config.get("provider") == "openai":
            return tr("Çeviri ({}): Google Translate. Yapay zekâ için Ayarlar'dan anahtar girin.").format(pair), "note"
        return tr("Çeviri ({}): Google Translate.").format(pair), "note"

    def _apply_language(self):
        """Arayüz dili değişince sabit yazıları (başlık, menü, yazı kutusu) yeniler."""
        old_placeholder = placeholder()
        i18n.set_language(self.config.get("ui_language"))
        self.gear.configure(text=tr("Ayarlar"))
        self.status.configure(text=tr("● oyun bağlı" if self.game_found else "● oyun aranıyor"))
        for index, label in enumerate(MENU_LABELS):
            if label:
                self.menu.entryconfigure(index, label=tr(label))
        if self.entry.get() == old_placeholder:
            self.entry.delete(0, "end")
            self.entry.insert(0, placeholder())

    def open_settings(self):
        settings.open_settings(self)

    def config_saved(self):
        """Ayar penceresinden Kaydet'e basıldı: dosyaya yaz, önbelleği boşalt, durumu göster."""
        try:
            save_config(self.config)
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
            self._write([(tr("Ayarlar kaydedilemedi (config.json yazılamadı)."), "error")])
            return
        self._config_mtime = config_mtime()
        self.translator.clear_cache()
        self._apply_language()
        self._write([(tr("Ayarlar kaydedildi."), "note"), self._provider_note()])

    def _reload_config(self):
        """config.json elle düzenlenince köprüyü yeniden başlatmaya gerek kalmadan yeni ayarları alır."""
        self._config_mtime = config_mtime()
        fresh = read_config()
        if fresh is None:
            self._write([(tr("config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor."), "error")])
            return
        for key in SETTINGS_KEYS:
            self.config[key] = fresh[key]
        self.translator.clear_cache()
        self._apply_language()
        self._write([(tr("Ayarlar yeniden yüklendi."), "note"), self._provider_note()])

    def _on_frame(self, frame: bridge.Frame):
        my, game = self.config["my_language"], self.config["game_language"]
        trace.info("kare tür=%d sıra=%d uzunluk=%d", frame.kind, frame.seq, len(frame.text))
        if frame.kind == bridge.KIND_PING:
            self._write([(tr("✔ Oyun bağlantısı çalışıyor."), "note")])
        elif frame.kind == bridge.KIND_APP_TOGGLE:
            command = frame.text.strip()
            if command == "settings":                    # oyundaki "Çeviri servisi ve diller" düğmesi
                self.show()
                self.open_settings()
                return
            want = {"show": True, "hide": False}.get(command, self.hidden)
            self.show() if want else self.hide()
        elif frame.kind == bridge.KIND_INCOMING:
            label, author, text = (frame.text.split("\n", 2) + ["", ""])[:3]
            self._translate(text, my, f"[{label}] {author}".strip(), "incoming")
        elif frame.kind == bridge.KIND_OUTGOING:
            label, text = (frame.text.split("\n", 1) + [""])[:2]
            self._translate(text, game, f"[{label}] " + tr("sen"), "clipboard")
        elif frame.kind == bridge.KIND_OUTGOING_AUTO:
            label, prefix, text = (frame.text.split("\n", 2) + ["", ""])[:3]
            self._translate(text, game, f"[{label}] " + tr("sen"), "auto", prefix=prefix)
        elif frame.kind == bridge.KIND_TYPE:
            self._type_ready_line(frame.text.strip())
        elif frame.kind == bridge.KIND_REQUEST:
            request_id, target, meta, text = (frame.text.split("\n", 3) + ["", "", ""])[:4]
            if target == LANGUAGE_TARGET:                # yeni eklenti: yanıtta "kendi dilim" de yazılsın
                request_id = f"{request_id}:{my}"        # ([TR] yerine [RU] gibi etiket için; eskisi "my" yollar)
            if meta == "[ping]":                         # eklenti "çalışıyor musun" diye soruyor: çevirmeden yanıtla
                started = time.monotonic()
                self._submit(lambda: self._return_to_game(request_id, "ok", started))
                return
            self._translate(text, game if target == "game" else my, meta, "return", request_id)

    def _translate(self, text: str, target: str, meta: str, mode: str, request_id: str = "", prefix: str = ""):
        """mode: incoming (yalnızca burada göster) · clipboard (panoya koy) · auto (sohbet kutusuna
        yapıştırıp gönder) · manual (bu pencereden yazıldı) · return (çeviriyi eklentiye geri yaz)."""
        text = text.strip()
        if not text:
            return
        started = time.monotonic()
        outgoing = target == self.config["game_language"]

        def work():
            result = error = delivery = None
            try:
                result = self.translator.translate(text, target)
            except TranslationError as exc:
                error = str(exc)
            except Exception as exc:  # beklenmeyen hata pencereyi düşürmesin
                logging.exception("Çeviri hatası")
                error = repr(exc)
            trace.info("çeviri (%s, %s): %s, %.2f sn", mode, target,
                       "tamam" if result else "hata: " + str(error)[:150], time.monotonic() - started)
            if self.translator.last_fallback:             # yapay zekâ servisi çalışmadı, Google kullanıldı
                reason = self.translator.last_fallback[:150]
                self.translator.last_fallback = ""
                trace.info("yapay zekâ servisi hatası, Google'a dönüldü: %s", reason)
                self.events.put(("done", lambda: self._write(
                    [(tr("Yapay zekâ servisi yanıt vermedi, Google kullanıldı: ") + reason, "error")])))
            if mode == "return":
                answer = result if result else tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started)
            elif result and mode != "incoming":
                delivery = self._deliver(result, mode, started, prefix)
            self.events.put(("done", lambda: self._show(text, result, error, meta, outgoing, delivery)))

        self._submit(work)

    def _submit(self, work):
        """İşi arka planda çalıştırır; beklenmeyen hata sessizce kaybolmaz, günlüğe ve pencereye yazılır."""
        def guarded():
            try:
                work()
            except Exception as exc:
                logging.exception("Arka plan işi başarısız")
                trace.info("HATA: %r", exc)
                self.events.put(("done", lambda: self._write([(tr("Köprü hatası: ") + repr(exc), "error")])))

        self.pool.submit(guarded)

    def _type_line(self, line: str, started: float) -> bool:
        """Satırı oyunun sohbet kutusuna yazıp gönderir (kilit altında çağrılır). Olmazsa False."""
        if len(line.encode("utf-8")) > CHAT_BYTE_LIMIT or not set_clipboard(line):
            return False
        time.sleep(max(0.0, AUTO_MIN_SECONDS - (time.monotonic() - started)))   # sohbet kutusu kapansın
        if time.monotonic() - started > AUTO_MAX_SECONDS:
            return False
        typed = bridge.type_into_chat(self.reader.hwnd)
        trace.info("sohbete yaz: %s", "tamam" if typed else "olmadı (" + bridge.last_failure + ")")
        time.sleep(0.15)                                 # oyun panoyu okusun
        return typed

    def _deliver(self, result: str, mode: str, started: float, prefix: str = "") -> str:
        """Giden çeviriyi oyuna ulaştırır (iş parçacığında çalışır). Dönen: sent · clipboard · failed."""
        with self.delivery_lock:
            line = None
            if mode == "auto":
                # Kanalı oyunun kendi komutu seçer: "/1 Hello". Eklenti bu mesajı bekliyor, dokunmaz.
                line = (prefix + " " if prefix else "") + result
            elif mode == "manual" and self.config.get("window_auto_send"):
                # Eklenti bu mesajı beklemiyor: işaret, "çevirme, olduğu gibi gönder" demektir.
                line = (prefix + " " if prefix else "") + RAW_MARK + result
            sent = line is not None and self._type_line(line, started)
            if not set_clipboard(result):
                return "sent" if sent else "failed"
            if sent:
                return "sent"
        if self.config.get("sound"):
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
        return "clipboard"

    def _type_ready_line(self, line: str):
        """Hazır mesaj: çeviri yok, satır doğrudan oyunun sohbetine yazılır."""
        if not line:
            return
        started = time.monotonic()

        def work():
            with self.delivery_lock:
                previous = get_clipboard()
                sent = self._type_line(line, started)
                if sent and previous is not None:
                    set_clipboard(previous)              # başarısızsa satır panoda kalır
            note = tr("✔ gönderildi" if sent else "Oyuna yazılamadı; panoda — oyunda Enter, Ctrl+V, Enter")
            self.events.put(("done", lambda: self._write([(tr("[hazır mesaj]"), "meta"), (line, "outgoing"),
                                                          (note, "note" if sent else "error")])))

        self._submit(work)

    def _return_to_game(self, request_id: str, answer: str, started: float) -> str:
        """Çeviriyi eklentinin alıcı kutusuna yapıştırır, sonra panoyu eski haline getirir.
        Dönen: returned · overlay (oyuna yazılamadı, bu pencerede gösterilecek)."""
        line = " ".join(answer.split())
        with self.delivery_lock:
            previous = get_clipboard()
            if not set_clipboard(f"[[TF:{request_id}]]{line}"):
                return "overlay"
            time.sleep(max(0.0, RETURN_MIN_SECONDS - (time.monotonic() - started)))
            on_time = time.monotonic() - started <= RETURN_MAX_SECONDS
            returned = on_time and bridge.paste_and_enter(self.reader.hwnd)
            trace.info("oyuna geri yaz: %s", "tamam" if returned else
                       "olmadı (" + (bridge.last_failure if on_time else "çeviri geç geldi") + ")")
            time.sleep(0.15)                             # oyun panoyu okusun
            set_clipboard(previous if previous is not None else line)
        return "returned" if returned else "overlay"

    def _show(self, text, result, error, meta, outgoing, delivery):
        parts = [(meta, "meta"), (text, "original")]
        if error:
            parts.append((tr("Çeviri yapılamadı: ") + error, "error"))
        else:
            parts.append((result, "outgoing" if outgoing else "incoming"))
        if delivery == "sent":
            parts.append((tr("✔ gönderildi"), "note"))
        elif delivery == "returned":
            parts.append((tr("✔ oyuna yazıldı"), "note"))
        elif delivery == "clipboard":
            note = tr("✔ panoda — oyunda Enter, Ctrl+V, Enter")
            if len(result.encode("utf-8")) > CHAT_BYTE_LIMIT:
                note += tr("  (uyarı: sohbet sınırı olan 255 karakterden uzun)")
            parts.append((note, "note"))
        elif delivery == "failed":
            parts.append((tr("Panoya kopyalanamadı; elle kopyalayın."), "error"))
        self._write(parts)
        if delivery in (None, "overlay", "clipboard", "failed") and self.hidden:
            self.show()                                  # sonuç yalnızca burada görünüyor

    # ---- elle yazma kutusu ---------------------------------------------------------
    def _start_typing(self, _event=None):
        """Yazı kutusuna tıklandı: pencere klavyeyi alır."""
        self._set_activatable(True)
        _user32.SetForegroundWindow(self.hwnd)
        self.entry.focus_force()
        if self.entry.get() == placeholder():
            self.entry.delete(0, "end")
            self.entry.configure(fg=FG)

    def _stop_typing(self, _event=None):
        self._set_activatable(False)
        if not self.entry.get():
            self.entry.insert(0, placeholder())
            self.entry.configure(fg=DIM)

    def _leave_typing(self):
        """Yazma modundan çıkar ve klavyeyi oyuna geri verir."""
        self.body.focus_set()
        self._stop_typing()
        bridge.focus_window(self.reader.hwnd)

    def _entry_submit(self, _event):
        text = self.entry.get().strip()
        if text and text != placeholder():
            self.entry.delete(0, "end")
            prefix, message = split_command(text)
            meta = tr("[elle {}] sen").format(prefix) if prefix else tr("[elle] sen")
            self._translate(message, self.config["game_language"], meta, "manual", prefix=prefix)
        self._leave_typing()


def main():
    logging.basicConfig(filename=LOG_PATH, level=logging.WARNING, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(message)s")
    mutex = _kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if mutex and ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        with open(SHOW_FLAG, "w", encoding="utf-8"):     # çalışan kopya penceresini gösterir
            pass
        return
    try:
        setup_trace()
        trace.info("köprü başladı")
        bridge.enable_dpi_awareness()
        App(with_game=WITH_GAME_ARG in sys.argv[1:]).root.mainloop()
    except Exception:
        logging.exception("Uygulama beklenmedik şekilde kapandı")
        raise


if __name__ == "__main__":
    main()
