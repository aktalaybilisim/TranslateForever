"""Oyun eklentisini dist/TranslateForever-addon-<sürüm>.zip olarak paketler (sürüm .toc dosyasından).

Zip'in içinde tek bir TranslateForever klasörü vardır (eklenti dosyaları ve LICENSE); oyuncu onu
World of Warcraft/_forever_/Interface/AddOns/ altına çıkarır. GitHub'daki derleme iş akışı da bunu
kullanır: python tools/package_addon.py
"""
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "addon", "TranslateForever")
DIST = os.path.join(ROOT, "dist")


def version() -> str:
    with open(os.path.join(SOURCE, "TranslateForever.toc"), encoding="utf-8") as f:
        match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    return match.group(1) if match else "0.0.0"


def main() -> int:
    os.makedirs(DIST, exist_ok=True)
    for old in os.listdir(DIST):                       # önceki sürümlerin zip'i karışmasın
        if old.startswith("TranslateForever-addon") and old.endswith(".zip"):
            os.remove(os.path.join(DIST, old))
    TARGET = os.path.join(DIST, f"TranslateForever-addon-{version()}.zip")
    names = sorted(
        os.path.relpath(os.path.join(folder, n), SOURCE).replace(os.sep, "/")
        for folder, _dirs, files in os.walk(SOURCE) for n in files
    )                                                    # alt klasörler de (Icons/*.tga)
    with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            archive.write(os.path.join(SOURCE, name), "TranslateForever/" + name)
        archive.write(os.path.join(ROOT, "LICENSE"), "TranslateForever/LICENSE")
    with zipfile.ZipFile(TARGET) as archive:
        for name in archive.namelist():
            print(name)
    print("->", TARGET)
    return 0


if __name__ == "__main__":
    sys.exit(main())
