"""Masaüstü köprüsünü derler ve dist/TranslateForever-windows-<sürüm>.zip olarak paketler.

Tek dosyalık exe (--onefile) yerine klasör olarak derlenir: tek dosyalık exe açılırken kendini geçici bir
klasöre çıkarır, antivirüslerin yapay zekâ tahminleri (Defender "Wacatac.B!ml" gibi) bunu zararlı
yazılıma benzetir. Klasör hâli, Windows sürüm bilgisi ve simge bu yanlış alarmları azaltır.
Zip'in içinde tek bir TranslateForever klasörü vardır: TranslateForever.exe ve _internal.
GitHub'daki derleme iş akışı ve Derle.bat bunu kullanır: python tools/build_bridge.py
(PyInstaller ve Pillow kurulu olmalı)
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
BUILD = os.path.join(ROOT, "build")
APP = os.path.join(DIST, "TranslateForever")
TOC = os.path.join(ROOT, "addon", "TranslateForever", "TranslateForever.toc")
LOGO = os.path.join(ROOT, "docs", "logo", "translateforever-logo.png")

VERSION_INFO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'PlusWorks Studio'),
      StringStruct('FileDescription', 'TranslateForever desktop bridge'),
      StringStruct('FileVersion', '{text}'),
      StringStruct('InternalName', 'TranslateForever'),
      StringStruct('LegalCopyright', 'MIT License, PlusWorks Studio'),
      StringStruct('OriginalFilename', 'TranslateForever.exe'),
      StringStruct('ProductName', 'TranslateForever'),
      StringStruct('ProductVersion', '{text}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def version() -> str:
    """Sürüm numarası eklentinin .toc dosyasından gelir (tek yerde tutulur)."""
    with open(TOC, encoding="utf-8") as f:
        match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    return match.group(1) if match else "0.0.0"


def main() -> int:
    text = version()
    nums = tuple((list(map(int, text.split("."))) + [0, 0, 0, 0])[:4])
    os.makedirs(BUILD, exist_ok=True)
    version_file = os.path.join(BUILD, "version.txt")
    with open(version_file, "w", encoding="utf-8") as f:
        f.write(VERSION_INFO.format(nums=nums, text=text))
    icon = os.path.join(BUILD, "TranslateForever.ico")
    from PIL import Image
    Image.open(LOGO).convert("RGBA").save(icon, sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])

    shutil.rmtree(APP, ignore_errors=True)
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed",
        "--name", "TranslateForever", "--paths", os.path.join(ROOT, "app"),
        "--version-file", version_file, "--icon", icon,
        "--distpath", DIST, "--workpath", BUILD, "--specpath", BUILD,
        os.path.join(ROOT, "app", "main.pyw"),
    ], check=True)

    for old in os.listdir(DIST):                       # önceki sürümlerin zip'i karışmasın
        if old.startswith("TranslateForever-windows") and old.endswith(".zip"):
            os.remove(os.path.join(DIST, old))
    target = os.path.join(DIST, f"TranslateForever-windows-{text}.zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder, _dirs, files in os.walk(APP):
            for name in sorted(files):
                path = os.path.join(folder, name)
                archive.write(path, os.path.relpath(path, DIST).replace(os.sep, "/"))
        archive.write(os.path.join(ROOT, "LICENSE"), "TranslateForever/LICENSE")
    print("->", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
