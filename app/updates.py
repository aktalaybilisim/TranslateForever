"""Yeni sürüm denetimi: GitHub'daki son sürümün numarasını sorar, daha yeniyse köprü haber verir.
Hiçbir şey indirmez ve kurmaz; kullanıcı bağlantıya tıklayıp sürüm sayfasını kendisi açar.
GitHub'a giden tek istek sürüm numarasını sormaktır; ayar, dil ya da metin gönderilmez."""
from __future__ import annotations

import ctypes
import json
import os
import re
import sys
import urllib.request
from ctypes import wintypes

REPO = "aktalaybilisim/TranslateForever"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_URL = f"https://github.com/{REPO}/releases/latest"
TIMEOUT = 10
CHECK_EVERY_SECONDS = 24 * 60 * 60                   # açık kalan köprü günde bir kez yeniden sorar

TOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "addon", "TranslateForever", "TranslateForever.toc")


class _FixedFileInfo(ctypes.Structure):
    _fields_ = [(name, wintypes.DWORD) for name in (
        "dwSignature", "dwStrucVersion", "dwFileVersionMS", "dwFileVersionLS", "dwProductVersionMS",
        "dwProductVersionLS", "dwFileFlagsMask", "dwFileFlags", "dwFileOS", "dwFileType", "dwFileSubtype",
        "dwFileDateMS", "dwFileDateLS")]


def _exe_version(path: str) -> str:
    """Derlenmiş exe'nin Windows sürüm bilgisinden "1.6.2" gibi sürüm numarası (build_bridge.py yazar)."""
    try:
        version = ctypes.WinDLL("version")
    except OSError:
        return ""
    version.GetFileVersionInfoSizeW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p]
    version.GetFileVersionInfoW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    version.VerQueryValueW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_void_p),
                                       ctypes.POINTER(wintypes.UINT)]
    size = version.GetFileVersionInfoSizeW(path, None)
    if not size:
        return ""
    buffer = ctypes.create_string_buffer(size)
    if not version.GetFileVersionInfoW(path, 0, size, buffer):
        return ""
    pointer, length = ctypes.c_void_p(), wintypes.UINT()
    if not version.VerQueryValueW(buffer, "\\", ctypes.byref(pointer), ctypes.byref(length)) or not pointer.value:
        return ""
    info = ctypes.cast(pointer, ctypes.POINTER(_FixedFileInfo)).contents
    nums = [info.dwFileVersionMS >> 16, info.dwFileVersionMS & 0xFFFF,
            info.dwFileVersionLS >> 16, info.dwFileVersionLS & 0xFFFF]
    if nums[3] == 0:
        nums = nums[:3]
    return ".".join(map(str, nums))


def _toc_version() -> str:
    """Kaynak koddan çalışırken sürüm, eklentinin .toc dosyasından okunur (tek yerde tutulur)."""
    try:
        with open(TOC, encoding="utf-8") as f:
            match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    except OSError:
        return ""
    return match.group(1) if match else ""


def current_version() -> str:
    if getattr(sys, "frozen", False):
        return _exe_version(sys.executable)
    return _toc_version()


def parse(text: str) -> tuple[int, ...]:
    """"v1.6.10" -> (1, 6, 10). Sayı olmayan kısımlar (ön ek, -beta gibi) atılır."""
    match = re.search(r"\d+(?:\.\d+)*", text or "")
    if not match:
        return ()
    nums = [int(part) for part in match.group(0).split(".")]
    while len(nums) > 1 and nums[-1] == 0:               # 1.6.0 ile 1.6 aynıdır
        nums.pop()
    return tuple(nums)


def is_newer(latest: str, current: str) -> bool:
    new, old = parse(latest), parse(current)
    return bool(new) and bool(old) and new > old


def latest_version() -> str:
    """GitHub'daki son sürümün etiketi ("v1.6.3"). Ağ ya da GitHub hatasında OSError/ValueError yükselir."""
    request = urllib.request.Request(API_URL, headers={
        "User-Agent": "TranslateForever-bridge", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    tag = data.get("tag_name") or ""
    if not parse(tag):
        raise ValueError("sürüm etiketi okunamadı")
    return tag.lstrip("vV")
