"""CurseForge iş akışı için hangi paketlerin yükleneceğini seçer ve JSON listesi olarak yazar.

  - Ana eklenti (.pkgmeta) her sürümde yüklenir.
  - Görev paketleri (.pkgmeta-quests-<dil>) yalnızca o paketin klasörü önceki sürüm etiketinden bu yana
    değiştiyse yüklenir. Paketin .toc dosyasında yalnızca "## Version:" satırının değişmesi sayılmaz
    (tools/build_quest_packs.py sürümü her derlemede yazar). CurseForge aynı anda çok sayıda benzer
    yüklemeyi istemiyor; veri değişmeyen paketler eski dosyalarıyla kalır.
  - Önceki etiket yoksa (ilk sürüm) ya da paket o etikette yoksa paket yüklenir.

Kullanım: python tools/curseforge_targets.py [etiket]   (etiket verilmezse HEAD)
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def previous_tag(ref: str) -> str | None:
    result = git("describe", "--tags", "--abbrev=0", "--match", "v*", ref + "^")
    return result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else None


def pack_changed(folder: str, toc: str, prev: str, ref: str) -> bool:
    if git("cat-file", "-e", f"{prev}:{folder}").returncode != 0:
        return True                                          # paket önceki sürümde yoktu
    if git("diff", "--quiet", prev, ref, "--", folder, f":(exclude){toc}").returncode != 0:
        return True
    diff = git("diff", "-U0", prev, ref, "--", toc).stdout
    for line in diff.splitlines():
        if line.startswith(("+++", "---")) or not line.startswith(("+", "-")):
            continue
        if not re.match(r"^[+-]## Version:", line):
            return True
    return False


def targets(ref: str = "HEAD") -> list[str]:
    prev = previous_tag(ref)
    chosen = [".pkgmeta"]
    for name in sorted(os.listdir(ROOT)):
        match = re.fullmatch(r"\.pkgmeta-quests-([A-Za-z]+)", name)
        if not match:
            continue
        folder = f"addon/TranslateForever_Quests_{match.group(1)}"
        toc = f"{folder}/TranslateForever_Quests_{match.group(1)}.toc"
        if prev is None or pack_changed(folder, toc, prev, ref):
            chosen.append(name)
    print(f"önceki etiket: {prev or '(yok)'}", file=sys.stderr)
    return chosen


if __name__ == "__main__":
    print(json.dumps(targets(sys.argv[1] if len(sys.argv) > 1 else "HEAD")))
