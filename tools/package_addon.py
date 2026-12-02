"""Oyun eklentisini dist/TranslateForever-addon.zip olarak paketler.

Zip'in içinde tek bir TranslateForever klasörü vardır (eklenti dosyaları ve LICENSE); oyuncu onu
World of Warcraft/_forever_/Interface/AddOns/ altına çıkarır. GitHub'daki derleme iş akışı da bunu
kullanır: python tools/package_addon.py
"""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "addon", "TranslateForever")
TARGET = os.path.join(ROOT, "dist", "TranslateForever-addon.zip")


def main() -> int:
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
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
