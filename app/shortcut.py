"""Masaüstüne ve Başlat menüsüne TranslateForever kısayolu (.lnk) koyar.

Köprü kurulumsuz bir zip olarak gelir; kapatıldıktan sonra yeniden açmak için kısayol işe yarar.
Kısayol Windows'un kendi kabuk nesnesiyle (IShellLink) yazılır; ek paket ya da PowerShell gerekmez.
Klasörler Windows'tan sorulur: OneDrive'a taşınmış masaüstü de bulunur.
"""
from __future__ import annotations

import ctypes
import os
from ctypes import wintypes

NAME = "TranslateForever.lnk"
FOLDER_DESKTOP = "{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}"
FOLDER_PROGRAMS = "{A77F5D77-2E2B-44C3-A6A2-ABA601054A51}"     # Başlat menüsü > Programlar
CLSID_SHELL_LINK = "{00021401-0000-0000-C000-000000000046}"
IID_SHELL_LINK_W = "{000214F9-0000-0000-C000-000000000046}"
IID_PERSIST_FILE = "{0000010B-0000-0000-C000-000000000046}"
CLSCTX_INPROC_SERVER = 1

# IShellLinkW ve IPersistFile yöntemlerinin sanal tablodaki sırası
QUERY_INTERFACE, RELEASE = 0, 2
SET_DESCRIPTION, SET_WORKING_DIRECTORY, SET_ARGUMENTS, SET_ICON_LOCATION, SET_PATH = 7, 9, 11, 17, 20
PERSIST_SAVE = 6


class GUID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_uint32), ("Data2", ctypes.c_uint16), ("Data3", ctypes.c_uint16),
                ("Data4", ctypes.c_ubyte * 8)]


_ole32 = ctypes.OleDLL("ole32")                      # HRESULT hatası OSError olarak fırlar
_ole32.CLSIDFromString.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(GUID)]
_ole32.CoInitialize.argtypes = [ctypes.c_void_p]
_ole32.CoCreateInstance.argtypes = [ctypes.POINTER(GUID), ctypes.c_void_p, wintypes.DWORD,
                                    ctypes.POINTER(GUID), ctypes.POINTER(ctypes.c_void_p)]
_ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
_ole32.CoTaskMemFree.restype = None
_ole32.CoUninitialize.restype = None                 # sonuç döndürmez
_shell32 = ctypes.OleDLL("shell32")
_shell32.SHGetKnownFolderPath.argtypes = [ctypes.POINTER(GUID), wintypes.DWORD, wintypes.HANDLE,
                                          ctypes.POINTER(ctypes.c_void_p)]


def _guid(text: str) -> GUID:
    guid = GUID()
    _ole32.CLSIDFromString(text, ctypes.byref(guid))
    return guid


def known_folder(folder_id: str) -> str:
    """Windows'un bilinen bir klasörü (masaüstü, Başlat menüsü programları)."""
    pointer = ctypes.c_void_p()
    _shell32.SHGetKnownFolderPath(ctypes.byref(_guid(folder_id)), 0, None, ctypes.byref(pointer))
    try:
        return ctypes.wstring_at(pointer.value)
    finally:
        _ole32.CoTaskMemFree(pointer)


def _call(obj: ctypes.c_void_p, index: int, argtypes: tuple, *args, restype=ctypes.HRESULT):
    """COM nesnesinin sanal tablosundaki index. yöntemini çağırır."""
    table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    method = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(table[index])
    return method(obj, *args)


def _release(obj: ctypes.c_void_p) -> None:
    if obj:
        _call(obj, RELEASE, (), restype=wintypes.ULONG)


def write(path: str, target: str, arguments: str = "", workdir: str = "", icon: str = "",
          description: str = "") -> None:
    """path'e target'ı açan bir kısayol yazar (varsa üzerine). Hata olursa OSError fırlatır."""
    try:
        _ole32.CoInitialize(None)
        initialized = True
    except OSError:                                  # iş parçacığı başka kipte başlatılmış: olduğu gibi kullanılır
        initialized = False
    link, persist = ctypes.c_void_p(), ctypes.c_void_p()
    try:
        _ole32.CoCreateInstance(ctypes.byref(_guid(CLSID_SHELL_LINK)), None, CLSCTX_INPROC_SERVER,
                                ctypes.byref(_guid(IID_SHELL_LINK_W)), ctypes.byref(link))
        text = (wintypes.LPCWSTR,)
        _call(link, SET_PATH, text, target)
        _call(link, SET_ARGUMENTS, text, arguments)
        _call(link, SET_WORKING_DIRECTORY, text, workdir or os.path.dirname(target))
        _call(link, SET_DESCRIPTION, text, description)
        if icon:
            _call(link, SET_ICON_LOCATION, (wintypes.LPCWSTR, ctypes.c_int), icon, 0)
        _call(link, QUERY_INTERFACE, (ctypes.POINTER(GUID), ctypes.POINTER(ctypes.c_void_p)),
              ctypes.byref(_guid(IID_PERSIST_FILE)), ctypes.byref(persist))
        _call(persist, PERSIST_SAVE, (wintypes.LPCWSTR, wintypes.BOOL), path, True)
    finally:
        _release(persist)
        _release(link)
        if initialized:
            _ole32.CoUninitialize()


def create(target: str, arguments: str = "", workdir: str = "", icon: str = "",
           description: str = "") -> list[str]:
    """Masaüstüne ve Başlat menüsüne kısayol koyar. Döner: yazılan dosyalar. Biri bile yazılamazsa
    OSError fırlatır (yazılabilenler yerinde kalır)."""
    written, error = [], None
    for folder in (FOLDER_DESKTOP, FOLDER_PROGRAMS):
        try:
            path = os.path.join(known_folder(folder), NAME)
            write(path, target, arguments, workdir, icon, description)
            written.append(path)
        except OSError as exc:
            error = exc
    if error is not None:
        raise error
    return written
