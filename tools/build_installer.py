"""Kurulum programını derler: dist/TranslateForever-setup-<sürüm>.exe

Önce tools/build_bridge.py çalışmış olmalı (dist/TranslateForever klasörü ve build/TranslateForever.ico).
Inno Setup 6 gerekir; ISCC.exe ISCC ortam değişkeninden, PATH'ten ya da Inno Setup'ın olağan
kurulum klasörlerinden bulunur. GitHub'daki derleme iş akışı ve Derle.bat bunu kullanır.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_bridge import DIST, version  # noqa: E402

SCRIPT = os.path.join(ROOT, "installer", "TranslateForever.iss")


def find_iscc() -> str:
    candidates = [os.environ.get("ISCC", ""), shutil.which("ISCC") or ""]
    for base in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""),
                 os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        if base:
            candidates.append(os.path.join(base, "Inno Setup 6", "ISCC.exe"))
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    sys.exit("ISCC.exe bulunamadı: Inno Setup 6'yı kurun ya da ISCC ortam değişkenini ayarlayın.")


def main() -> int:
    if not os.path.isfile(os.path.join(DIST, "TranslateForever", "TranslateForever.exe")):
        sys.exit("Önce exe'yi derleyin: python tools/build_bridge.py")
    text = version()
    for old in os.listdir(DIST):                       # önceki sürümlerin kurulumu karışmasın
        if old.startswith("TranslateForever-setup") and old.endswith(".exe"):
            os.remove(os.path.join(DIST, old))
    subprocess.run([find_iscc(), "/Q", f"/DAppVersion={text}", SCRIPT], check=True)
    print("->", os.path.join(DIST, f"TranslateForever-setup-{text}.exe"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
