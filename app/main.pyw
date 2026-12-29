"""TranslateForever masaüstü köprüsü: oyundan gelen kareleri çevirir, sonucu oyuna geri yazar
ya da kendi penceresinde gösterir. Arka planda açık kalmalıdır; ✕ pencereyi yalnızca gizler."""
from __future__ import annotations

import ctypes
import glob
import json
import logging
import logging.handlers
import os
import queue
import re
import sys
import threading
import winreg
import time
import tkinter as tk
import webbrowser
import winsound
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, "frozen", False):                    # tek dosyalık .exe: ayarlar ve günlükler exe'nin yanında durur
    ROOT_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    ROOT_DIR = os.path.dirname(APP_DIR)
sys.path.insert(0, APP_DIR)

# Kurulum programıyla (Program Files ya da kullanıcının Programs klasörü) kurulduysa exe'nin klasörü
# yazılamaz olabilir: ayarlar, günlükler ve tanılama görüntüsü kullanıcının AppData klasörüne yazılır.
# Zip'ten çıkarılan (taşınabilir) kopya eskisi gibi her şeyi exe'nin yanında tutar.
UNINSTALLER = "unins000.exe"                         # Inno Setup kurulumun yanına koyar
INSTALLED = getattr(sys, "frozen", False) and os.path.exists(os.path.join(ROOT_DIR, UNINSTALLER))
if INSTALLED:
    DATA_DIR = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "TranslateForever")
    os.makedirs(DATA_DIR, exist_ok=True)
else:
    DATA_DIR = ROOT_DIR

import bridge  # noqa: E402
import hotkey  # noqa: E402
import i18n  # noqa: E402
import popup  # noqa: E402
import settings  # noqa: E402
import shortcut  # noqa: E402
import translator  # noqa: E402
import updates  # noqa: E402
from i18n import tr  # noqa: E402
from translator import TranslationError, Translator  # noqa: E402

CONFIG_PATH = os.path.join(DATA_DIR, "config.json")
LOG_PATH = os.path.join(DATA_DIR, "app.log")
TRACE_PATH = os.path.join(DATA_DIR, "bridge.log")    # sorun ayıklama: hangi kare geldi, ne oldu (metin yazılmaz)
SHOW_FLAG = os.path.join(DATA_DIR, "show.flag")      # ikinci kez başlatılınca pencereyi geri çağırır
MUTEX_NAME = "TranslateForeverBridgeSingleInstance"
# Kurulum programı bu olayı işaretleyince köprü ayarlarını kaydedip kapanır (güncelleme ve kaldırma).
QUIT_EVENT_NAME = "TranslateForeverBridgeQuit"
DEFAULT_CONFIG = {
    "my_language": "tr",
    "game_language": "en",
    "ui_language": "",                               # "tr" / "en"; boşsa Windows'un diline göre
    "provider": "google",
    "service": "google",
    "openai": {"base_url": "", "model": "", "api_key": "", "extra": {}},   # seçili yapay zekâ servisi
    "services": {},                                  # her servisin kendi anahtarı, modeli ve adresi (ayar penceresi)
    "backup_services": True,                         # seçili servis yanıt vermezse anahtarı girilmiş ötekiler denenir
    "sound": True,
    "opacity": 0.94,
    "font_size": 11,
    "game_window_title": "World of Warcraft",
    "window_auto_send": True,
    "window_channel": "",                            # pencereden yazılan mesajın kanalı ("" oyundaki kanal)
    "recent_whispers": [],                           # kanal menüsündeki son fısıltı alıcıları
    "style": "everyday",                             # yapay zekâ çevirisinin tarzı: everyday · plain · polite
    "hotkey": hotkey.DEFAULT,                        # oyun dışı çeviri kısayolu; boşsa kapalı
    "update_check": True,                            # GitHub'da yeni sürüm çıkınca pencerede haber ver
    "intro_shown": False,                            # tanıtım notları gösterildi mi (yalnızca ilk açılışta)
    "window": {"x": 40, "y": 420, "w": 480, "h": 260},
}
# Ayar penceresinin ya da elle düzenlemenin değiştirdiği anahtarlar (yeniden okunurken bunlar alınır).
SETTINGS_KEYS = ("ui_language", "my_language", "game_language", "provider", "service", "openai", "services",
                 "backup_services", "sound", "window_auto_send", "style", "hotkey", "update_check")
EVERYDAY_MAX_CHARS = 5000                            # oyun dışı çeviride en uzun metin
CHAT_BYTE_LIMIT = 255
LANGUAGE_TARGET = "my:lang"                          # eklenti isteği: kendi dilime çevir, dilin kodunu da söyle
# İstek numarasının sonundaki işaret: yeni eklenti (dilleri kendisi seçer) yanıtta iki dili de ister,
# "[[TF:12L:tr>ru]]". Eski köprü numarayı olduğu gibi geri yazar ("12L:tr"); eski eklenti işareti koymaz.
LANGS_FLAG = "L"
# Numaranın içindeki ikinci işaret ("12CL"): eklenti isteği iptal edebilir (KIND_CANCEL). Yanıtın sonundaki
# ":c" ona bu köprünün iptali bildiğini söyler: "[[TF:12CL:tr>ru:c]]".
CANCEL_FLAG = "C"
AUTO_MIN_SECONDS, AUTO_MAX_SECONDS = 0.20, 5.0       # eklenti köprünün yazmasını 6 sn bekler
# Eklenti geri dönüşü 6,5 sn bekler ve karesini 2,5 sn'de bir kez yineler (1.6.10 ve öncesi 4 sn, yinelemez):
# çeviri, isteğin karesi okunduktan en geç 3,3 sn sonra yapıştırılır; daha geç gelen eklentinin beklemediği yere düşerdi.
RETURN_MIN_SECONDS, RETURN_MAX_SECONDS = 0.10, 3.3
QUEST_TARGET = "quest"                               # eklentinin görev çevirisi isteği (parçalar halinde gelir)
QUEST_RETURN_MAX_SECONDS = 14.0                      # eklenti görev çevirisini 15 sn bekler
LINES_TARGET = "lines"                               # toplu çeviri isteği: her satır ayrı bir sohbet mesajı
LINES_RETURN_MAX_SECONDS = 6.0                       # eklenti toplu çeviriyi, kareler okunduktan sonra 6,5 sn bekler
PART_KEEP_SECONDS = 30                               # tamamlanmayan parçalı istek bu kadar sonra unutulur
CANCEL_KEEP_SECONDS = 30                             # iptal bu kadar hatırlanır (en geç yanıt 14 sn'de yazılır)
RETRY_MARK = "↻ "                                # eklenti giden mesajın ya da isteğin karesini yinelerken etiketin başına koyar
RETRY_KEEP_SECONDS = 15                              # yinelenen kare, aynı mesaj bu süre içinde alındıysa atlanır
LINE_BREAK = "<br>"                                  # görev çevirisinde satır sonu (alıcı kutusu tek satırlıdır)

# World of Warcraft arayüzünün renkleri (theme.py): koyu zemin, bronz kenar, altın başlık, parşömen yazı
from theme import BG, BODY_FONT, BORDER, CLOSE_BG, DIM, FG, GOLD, GREEN, NOTE, PANEL, RED, TITLE_FONT  # noqa: E402,F401


# Sağ tık menüsü; None ayraçtır. Dil değişince aynı sırayla yeniden adlandırılır.
STARTUP_LABEL = "Windows açılınca başlat (oyun açılınca görünür)"
SHORTCUT_LABEL = "Masaüstüne ve Başlat menüsüne kısayol ekle"
UPDATE_LABEL = "Yeni sürüm çıkınca haber ver"
SHORTCUT_KEY = "shortcut_for"                        # config.json: kısayolların yazıldığı exe
MENU_LABELS = ("Ayarlar (diller, çeviri servisi, anahtar)...", None, "Temizle", "Tanılama görüntüsü kaydet",
               "Ayar dosyasını aç", None, STARTUP_LABEL, UPDATE_LABEL, SHORTCUT_LABEL, "Gizle (arka planda çalışır)",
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
    return tr("Yazmak için tıkla · kendi dilinde yaz, Enter → soldaki kanala gider (ya da /p, /w İsim)")


RAW_MARK = "[[TF>]]"                                 # eklenti bu işareti silip metni çevirmeden gönderir
WHISPER_NAME_WORDS = {"/w": 1, "/whisper": 1, "/t": 1, "/tell": 1, "/cw": 2}
GWL_EXSTYLE, WS_EX_NOACTIVATE, GA_ROOT, SW_HIDE, SW_SHOWNOACTIVATE = -20, 0x08000000, 2, 0, 4
HWND_TOPMOST, SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE = -1, 0x0001, 0x0002, 0x0004, 0x0010
MIN_WIDTH, MIN_HEIGHT = 300, 150


trace = logging.getLogger("bridge-trace")


def setup_trace() -> None:
    handler = logging.handlers.RotatingFileHandler(TRACE_PATH, maxBytes=200_000, backupCount=1, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%H:%M:%S"))
    trace.addHandler(handler)
    trace.setLevel(logging.INFO)
    trace.propagate = False


def quest_line(text: str) -> str:
    """Görev çevirisini tek satıra çevirir: satır sonları LINE_BREAK olur, eklenti geri açar."""
    lines = [" ".join(line.split()) for line in text.replace("\r", "").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return LINE_BREAK.join(lines).strip()


def batch_line(results: list[str]) -> str:
    """Toplu çevirinin yanıtı tek satırdır: çeviriler sırayla, aralarında LINE_BREAK. Sayıları mesajların
    sayısıdır; çevrilemeyenin yeri boş kalır."""
    return LINE_BREAK.join(" ".join(result.replace(LINE_BREAK, " ").split()) for result in results)


def split_command(text: str) -> tuple[str, str]:
    """'/1 merhaba' -> ('/1', 'merhaba');  '/w Jaina selam' -> ('/w Jaina', 'selam');  önek yoksa ('', metin)."""
    words = text.split()
    if not words or not words[0].startswith("/"):
        return "", text
    take = 1 + WHISPER_NAME_WORDS.get(words[0].lower(), 0)
    if len(words) <= take:
        return "", text
    return " ".join(words[:take]), " ".join(words[take:])


# Pencerenin yazı kutusundan giden mesajın kanalı (config.json: window_channel), menüdeki sırayla.
# "" oyunun sohbet kutusunda o an seçili olan kanaldır. Fısıltı menüde ayrıca seçilir: "/w Ad" ya da
# iki kelimelik adlarda "/cw Ad Soyad". Elle yazılan önek yalnızca o mesaj için geçerlidir.
CHANNELS = (("", "Oyundaki kanal"), ("/s", "Say"), ("/p", "Grup"), ("/raid", "Raid"), ("/i", "Instance"),
            ("/g", "Lonca"), ("/1", "Genel"))
RECENT_WHISPERS = 5                                  # menüde gösterilen son fısıltı alıcıları
CHANNEL_LABEL_CHARS = 24                             # kanal düğmesinde en çok bu kadar harf


def whisper_prefix(name: str) -> str:
    """Alıcının fısıltı öneki: WoW Forever'da iki kelimelik adlar /cw ister (eklenti de böyle seçer)."""
    name = " ".join(name.split())
    if not name:
        return ""
    return ("/cw " if " " in name else "/w ") + name


def whisper_name(prefix: str) -> str:
    """'/w Jaina' -> 'Jaina';  '/cw Dark Mage' -> 'Dark Mage';  fısıltı değilse ''."""
    words = prefix.split()
    if len(words) > 1 and words[0].lower() in WHISPER_NAME_WORDS:
        return " ".join(words[1:])
    return ""


def recipient_from_text(text: str) -> str:
    """"Kime?" sorusuna yazılan ad; başına alışkanlıkla /w ya da /cw yazıldıysa atılır."""
    words = text.split()
    if words and words[0].lower() in WHISPER_NAME_WORDS:
        words = words[1:]
    return " ".join(words)


def channel_label(prefix: str) -> str:
    """Kanal düğmesinin yazısı: 'Grup ▾', 'Fısıltı: Dark Mage ▾'."""
    name = whisper_name(prefix)
    if name:
        label = tr("Fısıltı: ") + name
    else:
        label = next((tr(text) for value, text in CHANNELS if value == prefix), prefix)
    if len(label) > CHANNEL_LABEL_CHARS:
        label = label[:CHANNEL_LABEL_CHARS - 1] + "…"
    return label + " ▾"


def saved_channel(config: dict) -> str:
    """Kaydedilmiş kanal; elle bozulmuşsa oyundaki kanal."""
    prefix = config.get("window_channel")
    if isinstance(prefix, str) and (prefix == "" or prefix.startswith("/")):
        return " ".join(prefix.split())
    return ""


def remember_recipient(recent, name: str) -> list[str]:
    """Son alıcılar: en yenisi başta, aynı ad (büyük-küçük harf farkı gözetilmez) bir kez, en fazla 5."""
    name = " ".join(name.split())
    rest = [n for n in (recent if isinstance(recent, list) else [])
            if isinstance(n, str) and n.strip() and n.lower() != name.lower()]
    return ([name] + rest if name else rest)[:RECENT_WHISPERS]


imported_from = ""                                   # kurulu kopya eski zip kopyasının ayarlarını aldıysa yolu


def _old_config_rank(path: str) -> tuple[bool, bool, float]:
    """Önce API anahtarı girilmiş, sonra yapay zekâ servisi seçilmiş, sonra en son değişen kopya.
    Yeni sürüm ayrı bir klasöre çıkarılıp hiç ayarlanmadıysa varsayılanları eski ayarların önüne geçmez."""
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
        openai = saved.get("openai") if isinstance(saved, dict) else None
        services = saved.get("services") if isinstance(saved, dict) else None
        entries = [openai, *(services.values() if isinstance(services, dict) else ())]
        has_key = any(isinstance(entry, dict) and entry.get("api_key") for entry in entries)
        custom = isinstance(saved, dict) and saved.get("service", "google") != "google"
        return has_key, custom, os.path.getmtime(path)
    except (OSError, ValueError):
        return False, False, 0.0


def find_old_config() -> str:
    """Zip'ten çıkarılmış eski kopyanın config.json'u (İndirilenler, Masaüstü, Belgeler)."""
    home = os.path.expanduser("~")
    found = []
    for base in ("Downloads", "Desktop", "Documents", os.path.join("OneDrive", "Desktop"),
                 os.path.join("OneDrive", "Documents")):
        for depth in ("", "*", os.path.join("*", "*")):
            found += glob.glob(os.path.join(home, base, depth, "TranslateForever", "config.json"))
    found = [path for path in set(found) if os.path.isfile(path)]
    return max(found, key=_old_config_rank) if found else ""


def import_old_config() -> dict | None:
    """Kurulumdan sonraki ilk açılış: eski kopyanın dilleri, servisi ve anahtarı yeniden girilmesin."""
    global imported_from
    path = find_old_config()
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(saved, dict):
        return None
    saved.pop(SHORTCUT_KEY, None)                    # kısayolları artık kurulum programı yönetir
    imported_from = path
    return saved


def read_config() -> dict | None:
    """config.json'u varsayılanların üzerine okur. Dosya bozuksa (yazım hatası) None döner."""
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            saved = json.load(f)
    except FileNotFoundError:
        saved = import_old_config() if INSTALLED else None
        if saved:
            for key, value in saved.items():
                if isinstance(value, dict) and isinstance(config.get(key), dict):
                    config[key].update(value)
                else:
                    config[key] = value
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
_kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateEventW.restype = wintypes.HANDLE
_kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
_kernel32.WaitForSingleObject.restype = wintypes.DWORD
INFINITE, WAIT_OBJECT_0 = 0xFFFFFFFF, 0
_user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * 4 + [wintypes.UINT]
_user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
VK_LBUTTON = 0x01
MARKER_GAP = 12                                      # köprü penceresi oyunun kare alanından bu kadar aşağıda durur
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
        self.version = updates.current_version()         # pencere başlığında ve sürüm denetiminde kullanılır
        i18n.set_language(self.config.get("ui_language"))
        self.translator = Translator(self.config)
        self.game_found = False
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.events: queue.Queue = queue.Queue()
        self.delivery_lock = threading.Lock()            # pano ve tuş gönderimi sırayla yapılır
        self._parts: dict[str, dict] = {}                 # parçalı istekler (görev çevirisi), no -> parçalar
        self._last_auto: tuple[str, float] | None = None  # son giden mesaj (önek + metin) ve alındığı an
        self._recent_requests: dict[tuple, float] = {}   # yakında alınan istekler (no, hedef, metin) -> an
        self._cancelled: dict[str, float] = {}           # eklentinin vazgeçtiği istekler: no -> iptalin anı
        self.languages_from_game = False                 # bu oturumda eklenti dilleri gönderdi: ayarlarda kilitli
        self.collapsed = False
        self.hidden = False
        self._ticks = 0
        self._config_mtime = config_mtime()
        self._asking_name = False                        # yazı kutusu fısıltı alıcısının adını soruyor

        self.root = root = tk.Tk()
        root.title(f"TranslateForever {self.version}".strip())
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
        title.pack(side="left", padx=(8, 4), pady=2)
        version = tk.Label(header, text=self.version, bg=PANEL, fg=DIM, font=small)
        version.pack(side="left", padx=(0, 8))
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
        for widget in (header, title, version, self.status):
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
        # Kanal düğmesi: yazı kutusundan giden mesajın kanalını gösterir, tıklanınca seçtirir.
        self.channel_button = tk.Label(bottom, bg=PANEL, fg=GOLD, font=small, cursor="hand2")
        self.channel_button.pack(side="left", padx=(8, 0), pady=6)
        self.channel_button.bind("<Button-1>", self._open_channel_menu)
        self.channel_menu = tk.Menu(root, tearoff=0)
        self.channel_var = tk.StringVar(value=saved_channel(self.config))
        self._show_channel()
        self.entry = tk.Entry(bottom, bg=PANEL, fg=DIM, insertbackground=FG, bd=0, font=font)
        self.entry.pack(fill="x", padx=(6, 8), pady=6)
        self.entry.insert(0, placeholder())
        self.entry.bind("<Button-1>", self._start_typing)
        self.entry.bind("<FocusOut>", self._stop_typing)
        self.entry.bind("<Escape>", lambda _e: self._leave_typing())
        self.entry.bind("<Return>", self._entry_submit)
        self.entry.bind("<Control-Return>", self._entry_translate_only)

        self.log = tk.Text(body, bg=BG, fg=FG, bd=0, wrap="word", font=font, padx=10, pady=6,
                           state="disabled", cursor="arrow", highlightthickness=0, spacing3=2)
        self.log.pack(fill="both", expand=True)
        self.log.tag_configure("meta", foreground=GOLD, font=small, spacing1=6)
        self.log.tag_configure("original", foreground=DIM)
        self.log.tag_configure("incoming", foreground=FG, lmargin1=12, lmargin2=12)
        self.log.tag_configure("outgoing", foreground=GREEN, lmargin1=12, lmargin2=12)
        self.log.tag_configure("note", foreground=NOTE, font=small, lmargin1=12, lmargin2=12)
        self.log.tag_configure("error", foreground=RED, lmargin1=12, lmargin2=12)
        self.log.tag_configure("link", foreground=GOLD, font=small, underline=True, lmargin1=12, lmargin2=12)
        self.log.tag_bind("link", "<Button-1>", lambda _e: webbrowser.open(updates.RELEASES_URL))
        self.log.tag_bind("link", "<Enter>", lambda _e: self.log.configure(cursor="hand2"))
        self.log.tag_bind("link", "<Leave>", lambda _e: self.log.configure(cursor="arrow"))

        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label=tr(MENU_LABELS[0]), command=self.open_settings)
        self.menu.add_separator()
        self.menu.add_command(label=tr(MENU_LABELS[2]), command=self._clear)
        self.menu.add_command(label=tr(MENU_LABELS[3]), command=self._save_diagnostic)
        self.menu.add_command(label=tr(MENU_LABELS[4]), command=lambda: os.startfile(CONFIG_PATH))
        self.menu.add_separator()
        self.startup_var = tk.BooleanVar(value=startup_enabled())
        self.menu.add_checkbutton(label=tr(MENU_LABELS[6]), variable=self.startup_var, command=self._toggle_startup)
        self.update_var = tk.BooleanVar(value=bool(self.config.get("update_check", True)))
        self.menu.add_checkbutton(label=tr(MENU_LABELS[7]), variable=self.update_var, command=self._toggle_updates)
        self.menu.add_command(label=tr(MENU_LABELS[8]), command=self._create_shortcuts)
        self.menu.add_command(label=tr(MENU_LABELS[9]), command=self.hide)
        self.menu.add_command(label=tr(MENU_LABELS[10]), command=self.quit)
        for widget in (self.log, header, title, version, self.status, mini, mini_title, self.mini_dot):
            widget.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        first_start = not self.config.get("intro_shown")
        if first_start:                                  # tanıtım yalnızca ilk açılışta; sonra kalabalık etmez
            self._write([(tr("Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
                             "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
                             "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Ctrl+Enter "
                             "yalnızca çevirip panoya koyar, Esc vazgeçer."), "note")])

        self._write([self._provider_note()])
        if imported_from:
            self._write([(tr("Eski kopyanın ayarları alındı: {}").format(imported_from), "note")])
        self._auto_shortcuts()
        self.hotkey = None
        self.popup = None
        self._start_hotkey(announce=first_start)
        if first_start:
            self.config["intro_shown"] = True
            try:
                save_config(self.config)
                self._config_mtime = config_mtime()
            except OSError:
                logging.exception("Ayarlar kaydedilemedi")
        self._update_told = ""                           # haber verilen son sürüm (aynısı tekrar yazılmaz)
        root.after(5000, self._check_updates)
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

    def _toggle_updates(self):
        want = bool(self.update_var.get())
        self.config["update_check"] = want
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self._write([(tr("Yeni sürüm çıkınca burada haber verilecek.") if want
                      else tr("Yeni sürüm denetimi kapatıldı."), "note")])
        if want:
            self._check_updates(schedule=False)

    # ---- yeni sürüm ----------------------------------------------------------------
    def _check_updates(self, schedule: bool = True):
        """GitHub'daki son sürümü arka planda sorar; daha yeniyse _drain pencereye yazar. Günde bir tekrarlar."""
        if schedule:
            self.root.after(updates.CHECK_EVERY_SECONDS * 1000, self._check_updates)
        if not self.config.get("update_check", True) or not self.version:
            return

        def work():
            try:
                latest = updates.latest_version()
            except Exception as exc:                     # ağ yok, GitHub yanıt vermedi: sessizce geç
                trace.info("sürüm denetimi yapılamadı: %s", type(exc).__name__)
                return
            self.events.put(("update", latest))

        threading.Thread(target=work, daemon=True, name="update-check").start()

    def _on_update(self, latest: str):
        if not updates.is_newer(latest, self.version) or latest == self._update_told:
            return
        self._update_told = latest
        trace.info("yeni sürüm var: %s (bu: %s)", latest, self.version)
        self._write([(tr("Yeni sürüm var: {} (sizdeki {}). Kurulumu indirip çalıştırın; köprüyü kapatmanız "
                         "gerekmez, ayarlar korunur.").format(latest, self.version), "note"),
                     (tr("İndirme sayfasını açmak için tıklayın"), "link")])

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
        if INSTALLED:                                    # kısayolları kurulum programı koydu, kaldırınca siler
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
        if self.hotkey:
            self.hotkey.stop()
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
        path = os.path.join(DATA_DIR, "tanilama.bmp")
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
                elif kind == "hotkey":
                    self._on_hotkey()
                elif kind == "update":
                    self._on_update(data)
                elif kind == "quit":                     # kurulum programı kapanmasını istedi
                    trace.info("kurulum programı kapattı")
                    self.quit()
                    return
        except queue.Empty:
            pass
        self._ticks += 1
        if self._ticks % 12 == 0 and os.path.exists(SHOW_FLAG):     # Baslat.bat yeniden çalıştırıldı
            try:
                os.remove(SHOW_FLAG)
            except OSError:
                pass
            self.show()
        if self._ticks % 25 == 0 and self.game_found and not self.hidden:
            self._keep_marker_clear()
        if self._ticks % 25 == 0 and config_mtime() != self._config_mtime:    # ayar dosyası düzenlendi
            self._reload_config()
        self.root.after(40, self._drain)

    def _keep_marker_clear(self):
        """Eklenti istekleri oyun penceresinin sol üst köşesinde renkli bir kare olarak gösterir; köprü
        o bölgeyi ekrandan okur. Köprünün penceresi oraya sürüklenirse kareleri göremez ve eklenti
        "masaüstü programı çalışmıyor" der. Pencere o bölgeyi örtüyorsa hemen altına alınır."""
        game = self.reader.hwnd
        if not game or _user32.IsIconic(game) or _user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000:
            return                                       # oyun küçük ya da pencere şu an sürükleniyor
        gx, gy = bridge.client_origin(game)
        rect = wintypes.RECT()
        if not _user32.GetWindowRect(self.hwnd, ctypes.byref(rect)):
            return
        covers = (rect.left < gx + bridge.WIDTH and rect.right > gx and
                  rect.top < gy + bridge.HEIGHT and rect.bottom > gy)
        if not covers:
            return
        top = gy + bridge.HEIGHT + MARKER_GAP
        _user32.SetWindowPos(self.hwnd, None, rect.left, top, 0, 0, SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOZORDER)
        trace.info("pencere kare alanını örtüyordu, aşağı alındı")
        self._write([(tr("Pencere oyunun sol üst köşesini örtüyordu; eklentinin istekleri orada okunduğu "
                         "için biraz aşağı alındı."), "note")])

    def _provider_note(self) -> tuple[str, str]:
        pair = f"{self.config['my_language']} ↔ {self.config['game_language']}"
        if self.translator.uses_llm():
            model = self.config["openai"].get("model")
            backups = [tr(translator.SERVICE_BY_ID[service]["label"]) for service, _ in self.translator.services()[1:]]
            return tr("Çeviri ({}): yapay zekâ ({}); yanıt vermezse {}.").format(
                pair, model, " → ".join([*backups, "Google"])), "note"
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
        self._show_channel()                             # dil ya da "oyuna gönder" ayarı değişmiş olabilir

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
        self._start_hotkey()

    def _reload_config(self):
        """config.json elle düzenlenince köprüyü yeniden başlatmaya gerek kalmadan yeni ayarları alır."""
        self._config_mtime = config_mtime()
        fresh = read_config()
        if fresh is None:
            self._write([(tr("config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor."), "error")])
            return
        for key in SETTINGS_KEYS:
            self.config[key] = fresh[key]
        self.update_var.set(bool(self.config.get("update_check", True)))
        self.translator.clear_cache()
        self._apply_language()
        self._write([(tr("Ayarlar yeniden yüklendi."), "note"), self._provider_note()])
        self._start_hotkey()

    # ---- oyun dışı çeviri ------------------------------------------------------------
    def _start_hotkey(self, announce: bool = False):
        """Ayardaki kısayolu kaydeder (değiştiyse eskisini bırakır). Başka bir program kullanıyorsa söyler."""
        combo = self.config.get("hotkey") or ""
        if self.hotkey and self.hotkey.combo == combo and self.hotkey.registered:
            return
        if self.hotkey:
            self.hotkey.stop()
            self.hotkey.join(1.0)
            self.hotkey = None
        if not combo:
            return
        self.hotkey = hotkey.start(combo, lambda: self.events.put(("hotkey", None)))
        if not self.hotkey.registered:
            self._write([(tr("{} kısayolu başka bir program tarafından kullanılıyor; Ayarlar'dan başka bir "
                             "kısayol seçin.").format(hotkey.label(combo)), "error")])
        elif announce:
            self._write([(tr("Oyun dışında da çevirir: herhangi bir programda metni seçip {} tuşlarına basın.")
                          .format(hotkey.label(combo)), "note")])

    def _on_hotkey(self):
        """Kısayola basıldı: öndeki programda seçili metni alır, çevirir ve küçük pencerede gösterir.
        Oyun öndeyse hiçbir şey yapmaz (oyunun içinde eklenti çevirir)."""
        window = _user32.GetAncestor(_user32.GetForegroundWindow(), GA_ROOT)
        game = self.reader.hwnd or bridge.find_game_window(self.config["game_window_title"])
        if not window or window == game:
            trace.info("günlük çeviri: oyun önde, yok sayıldı")
            return
        own = window == self.hwnd or (self.popup is not None and self.popup.winfo_exists()
                                      and window == _user32.GetAncestor(self.popup.winfo_id(), GA_ROOT))
        if own:
            return
        my, other = self.config["my_language"], self.config["game_language"]

        def work():
            with self.delivery_lock:
                previous = get_clipboard()
                copied = bridge.copy_selection(window)
                text = get_clipboard() if copied else None
                if copied and previous is not None:
                    set_clipboard(previous)              # seçilen metin panoda kalmasın
            text = (text or "").strip()
            if not text:
                trace.info("günlük çeviri: %s", "seçili metin yok" if not copied else "boş")
                self.events.put(("done", lambda: self._show_popup(
                    "", "", tr("Önce bir metin seçin, sonra kısayola basın."), window)))
                return
            text = text[:EVERYDAY_MAX_CHARS]
            result = error = None
            try:
                result = self.translator.translate_either(text, my, other)
            except TranslationError as exc:
                error = str(exc)
            if self.translator.last_fallback:
                trace.info("yapay zekâ servisi hatası, yedeği çevirdi: %s", self.translator.last_fallback[:250])
                self.translator.last_fallback = ""
            trace.info("günlük çeviri: %s", "tamam" if result else "hata")
            self.events.put(("done", lambda: self._show_popup(text, result or "", error or "", window)))

        self._submit(work)

    def _show_popup(self, original: str, result: str, error: str, window: int):
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.destroy()

        def copy(line: str):
            set_clipboard(line)

        def replace(line: str):
            def work():
                with self.delivery_lock:
                    set_clipboard(line)
                    pasted = bridge.paste_into(window)
                trace.info("günlük çeviri yerine yaz: %s", "tamam" if pasted else "olmadı (" + bridge.last_failure + ")")
                if not pasted:
                    self.events.put(("done", lambda: self._write(
                        [(tr("Yerine yazılamadı; çeviri panoda, Ctrl+V ile yapıştırın."), "error")])))
            self._submit(work)

        can_replace = bool(original) and bool(window) and _user32.IsWindow(window)
        self.popup = popup.show(self.root, original, result, error, copy, replace if can_replace else None)

    def _entry_translate_only(self, _event):
        """Yazı kutusunda Ctrl+Enter: oyuna göndermeden çevirir, sonucu panoya koyar."""
        text = self.entry.get().strip()
        if self._asking_name:                            # "Kime?" sorusunda Ctrl+Enter de adı kaydeder
            return self._recipient_entered(text)
        if not text or text == placeholder():
            return "break"
        self.entry.delete(0, "end")
        my, other = self.config["my_language"], self.config["game_language"]

        def work():
            result = error = None
            try:
                result = self.translator.translate_either(text, my, other)
            except TranslationError as exc:
                error = str(exc)
            self.translator.last_fallback = ""
            copied = bool(result) and set_clipboard(result)
            parts = [(tr("[çeviri] sen"), "meta"), (text, "original")]
            if error:
                parts.append((tr("Çeviri yapılamadı: ") + error, "error"))
            else:
                parts.append((result, "incoming"))
                parts.append((tr("✔ panoda (Ctrl+V ile yapıştırın)") if copied
                              else tr("Panoya kopyalanamadı; elle kopyalayın."), "note" if copied else "error"))
            self.events.put(("done", lambda: self._write(parts)))

        self._submit(work)
        return "break"                                   # Enter'ın oyuna gönderme işi çalışmasın

    def _on_frame(self, frame: bridge.Frame):
        my, game = self.config["my_language"], self.config["game_language"]
        trace.info("kare tür=%d sıra=%d uzunluk=%d", frame.kind, frame.seq, len(frame.text))
        if frame.kind == bridge.KIND_PING:
            self._write([(tr("✔ Oyun bağlantısı çalışıyor."), "note")])
        elif frame.kind == bridge.KIND_APP_TOGGLE:
            command = frame.text.strip()
            if command == "settings":                    # oyundaki "Çeviri servisi" düğmesi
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
            now, key = time.monotonic(), prefix + "\n" + text
            if label.startswith(RETRY_MARK):            # eklenti yanıt alamayınca kareyi yineledi
                label = label[len(RETRY_MARK):]
                last = self._last_auto
                if last and last[0] == key and now - last[1] < RETRY_KEEP_SECONDS:
                    trace.info("yinelenen kare atlandı (mesaj zaten alınmıştı)")
                    return
            self._last_auto = (key, now)
            self._translate(text, game, f"[{label}] " + tr("sen"), "auto", prefix=prefix)
        elif frame.kind == bridge.KIND_TYPE:
            self._type_ready_line(frame.text.strip())
        elif frame.kind == bridge.KIND_LANGS:
            self._apply_game_languages(frame.text)
        elif frame.kind == bridge.KIND_PART:
            whole = self._collect_part(frame.text)
            if whole is not None:
                self._on_frame(bridge.Frame(bridge.KIND_REQUEST, frame.seq, whole))
        elif frame.kind == bridge.KIND_CANCEL:
            self._cancel_requests(frame.text.split())
        elif frame.kind == bridge.KIND_REQUEST:
            request_id, target, meta, text = (frame.text.split("\n", 3) + ["", "", ""])[:4]
            # Eklenti yanıt alamayınca isteğin karesini bir kez daha gösterir (etiketin başında RETRY_MARK).
            # İlk kare alındıysa bu ikincisi atlanır: çeviri iki kez yapıştırılmaz.
            now, key = time.monotonic(), (request_id, target, text)
            recent = self._recent_requests
            for old in [k for k, at in recent.items() if now - at > RETRY_KEEP_SECONDS]:
                del recent[old]
            if meta.startswith(RETRY_MARK):
                meta = meta[len(RETRY_MARK):]
                if key in recent:
                    trace.info("yinelenen istek atlandı (istek zaten alınmıştı)")
                    return
            recent[key] = now
            can_cancel = CANCEL_FLAG in request_id
            if request_id.endswith(LANGS_FLAG):          # dilleri seçen eklenti: iki dil de yazılsın
                request_id = f"{request_id}:{my}>{game}"   # (yanlışsa dilleri yeniden gönderir)
            elif target in (LANGUAGE_TARGET, QUEST_TARGET):  # yeni eklenti: yanıtta "kendi dilim" de yazılsın
                request_id = f"{request_id}:{my}"        # ([TR] yerine [RU] gibi etiket için; eskisi "my" yollar)
            if can_cancel:
                request_id += ":c"
            if target in (QUEST_TARGET, LINES_TARGET):
                self._translate(text, my, meta, target, request_id)
                return
            if meta == "[ping]":                         # eklenti "çalışıyor musun" diye soruyor: çevirmeden yanıtla
                started = time.monotonic()
                self._submit(lambda: self._return_to_game(request_id, "ok", started))
                return
            self._translate(text, game if target == "game" else my, meta, "return", request_id)

    def _apply_game_languages(self, text: str):
        """Eklentide seçilen diller ("benim dilim\noyun dili"). Diller oyundan seçilir: ayar buna göre
        düzeltilip kaydedilir, ayar penceresindeki dil kutuları bu oturumda kilitlenir."""
        my, game = (text.split("\n") + ["", ""])[:2]
        if my not in translator.LANGUAGE_NAMES or game not in translator.LANGUAGE_NAMES:
            trace.info("oyundan gelen diller tanınmadı: %r", text[:40])
            return
        self.languages_from_game = True
        if (my, game) == (self.config["my_language"], self.config["game_language"]):
            return
        self.config["my_language"], self.config["game_language"] = my, game
        trace.info("diller oyundan: %s > %s", my, game)
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self._write([(tr("Diller oyundaki eklentiden alındı."), "note"), self._provider_note()])

    def _cancel_requests(self, numbers: list[str]):
        """Eklenti bu isteklerden vazgeçti (savaş başladı, Esc'e basıldı, görev penceresi kapandı): alıcı
        kutusu artık beklemiyor. Çeviri yine bu pencerede gösterilir ama oyuna hiçbir tuş yollanmaz."""
        now = time.monotonic()
        for old in [n for n, at in self._cancelled.items() if now - at > CANCEL_KEEP_SECONDS]:
            del self._cancelled[old]
        for number in numbers:
            self._cancelled[number] = now
            self._parts.pop(number, None)

    def _is_cancelled(self, request_id: str, started: float) -> bool:
        """İptal, isteğin başlamasından sonra mı geldi? (Numaralar her oturumda baştan başlar: aynı numaralı
        eski bir isteğin iptali yenisini durdurmaz.)"""
        at = self._cancelled.get(re.match(r"\d*", request_id).group())
        return at is not None and at >= started

    def _collect_part(self, text: str) -> str | None:
        """Parçalı isteğin bir parçasını saklar; hepsi gelince birleşik isteği döndürür."""
        request_id, index, total, piece = (text.split("\n", 3) + ["", "", ""])[:4]
        try:
            index, total = int(index), int(total)
        except ValueError:
            return None
        if not 1 <= index <= total <= 64:
            return None
        now = time.monotonic()
        for key in [k for k, v in self._parts.items() if now - v["at"] > PART_KEEP_SECONDS]:
            del self._parts[key]
        entry = self._parts.get(request_id)
        if entry is None or entry["total"] != total:
            entry = self._parts[request_id] = {"total": total, "pieces": {}, "at": now}
        entry["pieces"][index] = piece
        entry["at"] = now
        if len(entry["pieces"]) < total:
            return None
        del self._parts[request_id]
        return "".join(entry["pieces"][i] for i in range(1, total + 1))

    def _translate(self, text: str, target: str, meta: str, mode: str, request_id: str = "", prefix: str = ""):
        """mode: incoming (yalnızca burada göster) · clipboard (panoya koy) · auto (sohbet kutusuna
        yapıştırıp gönder) · manual (bu pencereden yazıldı) · return (çeviriyi eklentiye geri yaz) ·
        quest (görev metni: paragraflar korunur, eklentiye geri yazılır) · lines (toplu çeviri: her satır
        ayrı bir mesaj, eklentiye geri yazılır)."""
        text = text.strip()
        if not text:
            return
        started = time.monotonic()
        outgoing = target == self.config["game_language"]

        def work():
            result = error = delivery = answer = None
            try:
                if mode == "quest":
                    result = self.translator.translate_quest(text, target)
                elif mode == LINES_TARGET:
                    results = self.translator.translate_lines(text.split("\n"), target, started)
                    result, answer = "\n".join(line or "…" for line in results), batch_line(results)
                else:
                    result = self.translator.translate(text, target)
            except TranslationError as exc:
                error = str(exc)
            except Exception as exc:  # beklenmeyen hata pencereyi düşürmesin
                logging.exception("Çeviri hatası")
                error = repr(exc)
            trace.info("çeviri (%s, %s): %s, %.2f sn", mode, target,
                       "tamam" if result else "hata: " + str(error)[:150], time.monotonic() - started)
            if self.translator.last_fallback:             # servis çalışmadı, yedeği ya da Google çevirdi
                reason = self.translator.last_fallback[:250]
                self.translator.last_fallback = ""
                trace.info("yapay zekâ servisi hatası, yedeği çevirdi: %s", reason)
                self.events.put(("done", lambda: self._write(
                    [(tr("Servis yanıt vermedi, yedeği çevirdi: ") + reason, "error")])))
            if mode == "return":
                answer = result if result else tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started)
            elif mode == "quest":
                answer = quest_line(result) if result else tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started, QUEST_RETURN_MAX_SECONDS)
            elif mode == LINES_TARGET:
                answer = answer or tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started, LINES_RETURN_MAX_SECONDS)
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

    def _return_to_game(self, request_id: str, answer: str, started: float,
                        max_seconds: float = RETURN_MAX_SECONDS) -> str:
        """Çeviriyi eklentinin alıcı kutusuna yapıştırır, sonra panoyu eski haline getirir.
        Dönen: returned · overlay (oyuna yazılamadı, bu pencerede gösterilecek) · cancelled (eklenti
        vazgeçti: pencere kendiliğinden açılmaz)."""
        line = " ".join(answer.split())
        with self.delivery_lock:
            if self._is_cancelled(request_id, started):
                trace.info("oyuna geri yaz: eklenti vazgeçti")
                return "cancelled"
            previous = get_clipboard()
            if not set_clipboard(f"[[TF:{request_id}]]{line}"):
                return "overlay"
            time.sleep(max(0.0, RETURN_MIN_SECONDS - (time.monotonic() - started)))
            on_time = time.monotonic() - started <= max_seconds
            returned = on_time and bridge.paste_and_enter(
                self.reader.hwnd, lambda: not self._is_cancelled(request_id, started))
            trace.info("oyuna geri yaz: %s", "tamam" if returned else
                       "olmadı (" + (bridge.last_failure if on_time else "çeviri geç geldi") + ")")
            time.sleep(0.15)                             # oyun panoyu okusun
            set_clipboard(previous if previous is not None else line)
        if not returned and self._is_cancelled(request_id, started):
            return "cancelled"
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
        elif delivery == "cancelled":
            parts.append((tr("oyunda vazgeçildi (savaş ya da Esc); oyuna yazılmadı"), "note"))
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
        if self._asking_name:                            # ad yazılmadan çıkıldı: alıcı değişmez
            self._asking_name = False
            self.entry.delete(0, "end")
            self._show_channel()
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
        if self._asking_name:
            return self._recipient_entered(text)
        if text and text != placeholder():
            self.entry.delete(0, "end")
            typed, message = split_command(text)
            if whisper_name(typed):                      # elle yazılan fısıltı: son alıcılara girer
                self.config["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"),
                                                                    whisper_name(typed))
                self._save_channel()
            chosen = saved_channel(self.config) if self.config.get("window_auto_send") else ""  # panoya: kanal yok
            prefix = typed or chosen                     # elle yazılan önek yalnızca bu mesaj için
            meta = tr("[elle {}] sen").format(prefix) if prefix else tr("[elle] sen")
            self._translate(message, self.config["game_language"], meta, "manual", prefix=prefix)
        self._leave_typing()

    # ---- yazı kutusunun kanalı -------------------------------------------------------
    def _show_channel(self):
        """Kanal düğmesi seçili kanalı yazar. Pencereden yazılan oyuna gönderilmiyorsa (yalnızca pano)
        kanal kullanılmaz: düğme sönük görünür."""
        if self._asking_name:
            text, color = tr("Kime?"), GOLD
        else:
            text = channel_label(saved_channel(self.config))
            color = GOLD if self.config.get("window_auto_send") else DIM
        self.channel_button.configure(text=text, fg=color)

    def _open_channel_menu(self, event):
        menu = self.channel_menu
        menu.delete(0, "end")
        self.channel_var.set(saved_channel(self.config))
        for prefix, label in CHANNELS:
            menu.add_radiobutton(label=tr(label) + (f"   {prefix}" if prefix else ""), value=prefix,
                                 variable=self.channel_var, command=lambda p=prefix: self._set_channel(p))
        menu.add_separator()
        menu.add_command(label=tr("Fısıltı…"), command=self._ask_recipient)
        for name in remember_recipient(self.config.get("recent_whispers"), ""):
            prefix = whisper_prefix(name)
            menu.add_radiobutton(label=tr("Fısıltı: ") + name, value=prefix, variable=self.channel_var,
                                 command=lambda p=prefix: self._set_channel(p))
        menu.tk_popup(event.x_root, event.y_root)

    def _set_channel(self, prefix: str):
        self.config["window_channel"] = prefix
        if whisper_name(prefix):
            self.config["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"),
                                                                whisper_name(prefix))
        self._show_channel()
        self._save_channel()

    def _ask_recipient(self):
        """Menüde "Fısıltı…": yazı kutusu alıcının adını sorar. Enter adı kaydeder, mesaj göndermez."""
        self._start_typing()
        self._asking_name = True
        self.entry.delete(0, "end")
        self.entry.configure(fg=FG)
        self._show_channel()

    def _recipient_entered(self, text: str):
        self._asking_name = False
        self.entry.delete(0, "end")
        name = recipient_from_text(text)
        if len(name.split()) > 2:
            self._write([(tr("Ad en çok iki kelime olabilir (Ad Soyad)."), "error")])
            name = ""
        if name:
            self._set_channel(whisper_prefix(name))      # yazma sürer: sıradaki mesaj bu kişiye gider
            return "break"
        self._show_channel()
        self._leave_typing()
        return "break"

    def _save_channel(self):
        """Kanal seçimini ve son alıcıları hemen kaydeder. config.json elle düzenlendiyse önce o alınır;
        dosya bozuksa yazılmaz (seçim kapanışta kaydedilir)."""
        if config_mtime() != self._config_mtime:
            self._reload_config()
        fresh = read_config()
        if fresh is None:
            return
        fresh["window_channel"] = saved_channel(self.config)
        fresh["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"), "")
        try:
            save_config(fresh)
        except OSError:
            logging.exception("Kanal seçimi kaydedilemedi")
            return
        self._config_mtime = config_mtime()


def watch_quit_event(app: App) -> None:
    """Kurulum programının "kapan" isteğini bekler: güncelleme ya da kaldırma sırasında köprü,
    kullanıcıya sorulmadan ayarlarını kaydedip kapanır."""
    event = _kernel32.CreateEventW(None, False, False, QUIT_EVENT_NAME)
    if not event:
        return

    def wait():
        if _kernel32.WaitForSingleObject(event, INFINITE) == WAIT_OBJECT_0:
            app.events.put(("quit", None))

    threading.Thread(target=wait, daemon=True, name="quit-event").start()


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
        app = App(with_game=WITH_GAME_ARG in sys.argv[1:])
        watch_quit_event(app)
        app.root.mainloop()
    except Exception:
        logging.exception("Uygulama beklenmedik şekilde kapandı")
        raise


if __name__ == "__main__":
    main()
