"""Oyun eklentisini ve görev paketlerini dist/ altında ayrı zip'ler olarak paketler (sürüm .toc dosyasından).

  - TranslateForever-addon-<sürüm>.zip: tek bir TranslateForever klasörü (eklenti dosyaları ve LICENSE).
  - TranslateForever-quests-<dil>-<sürüm>.zip: addon/ altındaki her TranslateForever_Quests_<dil>
    çevrimdışı görev paketi, kendi klasörüyle (isteğe bağlı; ana eklentiyi gerektirir).

Oyuncu klasörleri World of Warcraft/_forever_/Interface/AddOns/ altına çıkarır. GitHub'daki derleme iş
akışı da bunu kullanır: python tools/package_addon.py
"""
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDONS = os.path.join(ROOT, "addon")
SOURCE = os.path.join(ADDONS, "TranslateForever")
DIST = os.path.join(ROOT, "dist")


def version() -> str:
    with open(os.path.join(SOURCE, "TranslateForever.toc"), encoding="utf-8") as f:
        match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    return match.group(1) if match else "0.0.0"


def packs() -> list[str]:
    return sorted(n for n in os.listdir(ADDONS)
                  if n.startswith("TranslateForever_Quests_") and os.path.isfile(os.path.join(ADDONS, n, n + ".toc")))


def make_zip(folder: str, target: str) -> None:
    source = os.path.join(ADDONS, folder)
    names = sorted(
        os.path.relpath(os.path.join(path, n), source).replace(os.sep, "/")
        for path, _dirs, files in os.walk(source) for n in files
    )                                                    # alt klasörler de (Icons/, Fonts/, LICENSES/)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            archive.write(os.path.join(source, name), folder + "/" + name)
        if "LICENSE" not in names:
            archive.write(os.path.join(ROOT, "LICENSE"), folder + "/LICENSE")
    print("->", target)


def main() -> int:
    os.makedirs(DIST, exist_ok=True)
    for old in os.listdir(DIST):                       # önceki sürümlerin zip'i karışmasın
        if old.startswith(("TranslateForever-addon", "TranslateForever-quests")) and old.endswith(".zip"):
            os.remove(os.path.join(DIST, old))
    ver = version()
    make_zip("TranslateForever", os.path.join(DIST, f"TranslateForever-addon-{ver}.zip"))
    for folder in packs():
        locale = folder.rsplit("_", 1)[1]
        make_zip(folder, os.path.join(DIST, f"TranslateForever-quests-{locale}-{ver}.zip"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
