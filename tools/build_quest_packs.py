"""Compile offline quest JSON locales into LoadOnDemand WoW companion addon packs.

Reads data/quests/locales/<bcp>/quests.json and emits a compact, lazy-indexed
LoadOnDemand WoW addon under addon/TranslateForever_Quests_<wowLocale>/.

Storage format:
  - Quests are grouped by numeric bucket floor(questID / 1000) into Lua chunk
    files (Data_01.lua .. Data_NN.lua), each holding at most ~500 quests inside
    long-bracket string literals ([=[ ... ]=]).
  - This avoids Lua 5.1 constant-table limits, loads in <5 ms with ~4 MB RAM,
    and parses only the single quest opened by the player via C-speed string.find.

Usage:
    python tools/build_quest_packs.py --lang tr-TR
    python tools/build_quest_packs.py --lang tr-TR zh-CN
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTS_DIR = os.path.join(ROOT, "data", "quests")
ADDON_DIR = os.path.join(ROOT, "addon")

KEEP_TOC_FIELDS = ("## X-Curse-Project-ID", "## X-Wago-ID")

# Her paket CurseForge'da ayrı bir eklentidir. BigWigs paketleyicisi taşınan klasörü paketin köküyle
# birleştirir, bu yüzden pakete girmemesi gereken her şey göz ardı edilir (nokta ile başlayanlar zaten
# girmez). Ana eklentinin ayarı .pkgmeta'dır; her paketinki .pkgmeta-quests-<wowLocale>.
PKGMETA_IGNORE = ["app", "data", "tests", "docs", "tools", "installer", "README.md", "Baslat.bat", "Derle.bat"]


def write_pkgmeta_files() -> list[str]:
    """addon/ altındaki her görev paketi için .pkgmeta-quests-<wowLocale> yazar."""
    packs = sorted(n for n in os.listdir(ADDON_DIR)
                   if n.startswith("TranslateForever_Quests_") and os.path.isfile(os.path.join(ADDON_DIR, n, n + ".toc")))
    for old in os.listdir(ROOT):
        if old.startswith(".pkgmeta-quests-") and old[len(".pkgmeta-quests-"):] not in [p.rsplit("_", 1)[1] for p in packs]:
            os.remove(os.path.join(ROOT, old))
    written = []
    for name in packs:
        locale = name.rsplit("_", 1)[1]
        others = ["addon/TranslateForever"] + [f"addon/{o}" for o in packs if o != name]
        lines = [
            f"# {name} görev paketinin BigWigs paketleyici ayarı (tools/build_quest_packs.py yazar, elle değiştirmeyin).",
            f"# CurseForge proje numarası addon/{name}/{name}.toc içindeki ## X-Curse-Project-ID satırıdır.",
            f"package-as: {name}",
            "",
            "move-folders:",
            f"  {name}/addon/{name}: {name}",
            "",
            "ignore:",
            *[f"  - {item}" for item in PKGMETA_IGNORE + others],
        ]
        path = os.path.join(ROOT, f".pkgmeta-quests-{locale}")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        written.append(path)
    return written


# (bcp47) -> (wowLocale, shortKey, nativeLabel, englishLabel, licenseSummary)
PACK_SPECS = {
    "tr-TR": ("trTR", "tr", "Türkçe", "Turkish", "MIT (TranslateForever + ForeverRosettaStoneAI)"),
    "zh-CN": ("zhCN", "zh-cn", "简体中文", "Simplified Chinese", "MIT (WoWTranslator) + Blizzard"),
    "sv-SE": ("svSE", "sv", "Svenska", "Swedish", "MIT (Världen av Krigskraft + ForeverRosettaStoneAI)"),
    "it-IT": ("itIT", "it", "Italiano", "Italian", "MIT (ForeverRosettaStoneAI + WOWForverItaliano) + Blizzard"),
    "da-DK": ("daDK", "da", "Dansk", "Danish", "MIT (ForeverRosettaStoneAI)"),
    "hr-HR": ("hrHR", "hr", "Hrvatski", "Croatian", "MIT (ForeverRosettaStoneAI)"),
    "lt-LT": ("ltLT", "lt", "Lietuvių", "Lithuanian", "MIT (ForeverRosettaStoneAI)"),
    "pl-PL": ("plPL", "pl", "Polski", "Polish", "MIT (ForeverRosettaStoneAI)"),
    "ro-RO": ("roRO", "ro", "Română", "Romanian", "MIT (ForeverRosettaStoneAI)"),
    "th-TH": ("thTH", "th", "ไทย", "Thai", "MIT (ForeverRosettaStoneAI)"),
    "cs-CZ": ("csCZ", "cs", "Čeština", "Czech", "MIT (ForeverRosettaStoneAI, partial)"),
    "uk-UA": ("ukUA", "uk", "Українська", "Ukrainian", "MIT (ForeverRosettaStoneAI, partial)"),
}

PACK_LUA_TEMPLATE = """\
-- TranslateForever offline quest pack ({bcp} / {english_label}).
-- Lazy-indexed by bucket floor(questID / 1000); parses only the quest opened by the player.
-- License: {license_summary}

local _, ns = ...

local buckets = {{}}
local decoded = {{}}

function ns.AddBucket(bucket, raw)
    buckets[bucket] = raw
end

local UNESC = {{ n = "\\n", ["\\\\"] = "\\\\" }}
local function Unescape(s)
    if s == "" then return nil end
    return (s:gsub("\\\\([n\\\\])", UNESC))
end

local function GetQuest(id)
    id = tonumber(id)
    if not id then return nil end
    local cached = decoded[id]
    if cached ~= nil then
        return cached or nil
    end
    local raw = buckets[math.floor(id / 1000)]
    if not raw then
        decoded[id] = false
        return nil
    end
    local needle = "\\n" .. id .. "\\t"
    local startPos = raw:find(needle, 1, true)
    if not startPos then
        decoded[id] = false
        return nil
    end
    local lineStart = startPos + #needle
    local lineEnd = raw:find("\\n", lineStart, true)
    local line = lineEnd and raw:sub(lineStart, lineEnd - 1) or raw:sub(lineStart)
    local t, o, d, p, r = line:match("^([^\\t]*)\\t([^\\t]*)\\t([^\\t]*)\\t([^\\t]*)\\t([^\\t]*)$")
    if not t then
        decoded[id] = false
        return nil
    end
    local entry = {{
        title = Unescape(t),
        objective = Unescape(o),
        description = Unescape(d),
        progress = Unescape(p),
        reward = Unescape(r),
    }}
    decoded[id] = entry
    return entry
end

local pack = {{
    locale = "{bcp}",
    wowLocale = "{wow_locale}",
    build = "{build}",
    count = {count},
    flavors = {{ forever = true, classic = true }},
    Get = GetQuest,
}}

_G.TranslateForeverQuestPacks = _G.TranslateForeverQuestPacks or {{}}
_G.TranslateForeverQuestPacks["{short_key}"] = pack
_G.TranslateForeverQuestPacks["{bcp_lower}"] = pack
{extra_alias}"""


def addon_version() -> str:
    toc = os.path.join(ADDON_DIR, "TranslateForever", "TranslateForever.toc")
    with open(toc, "r", encoding="utf-8") as f:
        m = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    return m.group(1) if m else "1.6.5"


def encode_field(s: str | None) -> str:
    if not s:
        return ""
    # Replace tabs with spaces, escape backslashes and newlines losslessly so every quest stays on one TSV line.
    s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    return s.replace("\\", "\\\\").replace("\n", "\\n")


def pick_long_bracket(content: str) -> tuple[str, str]:
    eq = "="
    while f"]{eq}]" in content or f"[{eq}[" in content:
        eq += "="
    return f"[{eq}[", f"]{eq}]"


def build_pack(bcp: str) -> str:
    if bcp not in PACK_SPECS:
        raise ValueError(f"Unsupported pack locale: {bcp}. Supported: {sorted(PACK_SPECS)}")
    wow_locale, short_key, native_label, english_label, license_summary = PACK_SPECS[bcp]

    manifest = json.load(open(os.path.join(QUESTS_DIR, "manifest.json"), encoding="utf-8"))
    build_ver = manifest.get("clientBuild", "1.60.1.71139")
    quests = json.load(open(os.path.join(QUESTS_DIR, "locales", bcp, "quests.json"), encoding="utf-8"))

    # Group quests into bucket = questID // 1000
    by_bucket: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for qstr, rec in sorted(quests.items(), key=lambda kv: int(kv[0])):
        qid = int(qstr)
        row = "\t".join([
            str(qid),
            encode_field(rec.get("title")),
            encode_field(rec.get("objective")),
            encode_field(rec.get("description")),
            encode_field(rec.get("progress")),
            encode_field(rec.get("reward")),
        ])
        by_bucket[qid // 1000].append((qid, row))

    addon_name = f"TranslateForever_Quests_{wow_locale}"
    out_dir = os.path.join(ADDON_DIR, addon_name)
    # CurseForge / Wago proje numaraları elle eklenir: yeniden üretirken korunur.
    keep_lines = []
    old_toc = os.path.join(out_dir, f"{addon_name}.toc")
    if os.path.isfile(old_toc):
        with open(old_toc, encoding="utf-8") as f:
            keep_lines = [line.rstrip("\n") for line in f if line.startswith(KEEP_TOC_FIELDS)]
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    # Split buckets across Lua chunk files (~350 KB each) so every file compiles instantly in Lua 5.1
    chunk_files: list[str] = []
    cur_buckets: list[tuple[int, str]] = []
    cur_bytes = 0
    MAX_FILE_BYTES = 350_000

    def flush_chunk():
        nonlocal cur_buckets, cur_bytes
        if not cur_buckets:
            return
        idx = len(chunk_files) + 1
        fname = f"Data_{idx:02d}.lua"
        lines = [f"-- TranslateForever offline quests ({bcp}) chunk {idx:02d}", "local _, ns = ..."]
        for bucket_id, raw_block in cur_buckets:
            op, cl = pick_long_bracket(raw_block)
            # Leading newline right after [=[\n ensures Lua strips the opening newline,
            # so we put two newlines so raw starts with "\n<firstId>\t" cleanly!
            lines.append(f"ns.AddBucket({bucket_id}, {op}\n\n{raw_block}\n{cl})")
        with open(os.path.join(out_dir, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        chunk_files.append(fname)
        cur_buckets = []
        cur_bytes = 0

    for bucket_id in sorted(by_bucket.keys()):
        raw_block = "\n".join(row for _, row in by_bucket[bucket_id])
        if cur_buckets and cur_bytes + len(raw_block) > MAX_FILE_BYTES:
            flush_chunk()
        cur_buckets.append((bucket_id, raw_block))
        cur_bytes += len(raw_block)
    flush_chunk()

    # Write Pack.lua
    extra_alias = ""
    if "-" in short_key:
        base_code = short_key.split("-", 1)[0]
        extra_alias = f'_G.TranslateForeverQuestPacks["{base_code}"] = _G.TranslateForeverQuestPacks["{base_code}"] or pack\n'

    pack_lua = PACK_LUA_TEMPLATE.format(
        bcp=bcp,
        bcp_lower=bcp.lower(),
        wow_locale=wow_locale,
        short_key=short_key,
        english_label=english_label,
        license_summary=license_summary,
        build=build_ver,
        count=len(quests),
        extra_alias=extra_alias,
    )
    with open(os.path.join(out_dir, "Pack.lua"), "w", encoding="utf-8", newline="\n") as f:
        f.write(pack_lua)

    # Write TOC (LoadOnDemand: 1, WoW Forever 16001 + Classic Era 11509 — intentionally omits Retail 120107)
    ver = addon_version()
    toc_lines = [
        "## Interface: 16001, 11509",
        f"## Title: TranslateQuest Forever {wow_locale[:2].upper()} ({native_label})",
        f"## Notes: Offline {english_label} quest translations for TranslateForever ({len(quests)} WoW Forever quests, build {build_ver}).",
        f"## Notes-trTR: TranslateForever için çevrimdışı {native_label} görev çeviri paketi ({len(quests)} WoW Forever görevi).",
        f"## Version: {ver}",
        "## Author: PlusWorks Studio",
        "## Dependencies: TranslateForever",
        "## LoadOnDemand: 1",
        "## X-License: MIT",
        "## X-Website: https://github.com/aktalaybilisim/TranslateForever",
        r"## IconTexture: Interface\Icons\INV_Scroll_03",   # eklenti listesinde görev parşömeni simgesi
        *keep_lines,
        "Pack.lua",
        *chunk_files,
    ]
    with open(os.path.join(out_dir, f"{addon_name}.toc"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(toc_lines) + "\n")

    # Include MIT LICENSE + compact ATTRIBUTION notice inside the pack folder
    shutil.copy2(os.path.join(ROOT, "LICENSE"), os.path.join(out_dir, "LICENSE"))
    # MIT, kaynakların telif ve izin metninin her kopyayla dağıtılmasını ister: hepsi paketin içinde.
    licenses_out = os.path.join(out_dir, "LICENSES")
    if os.path.isdir(licenses_out):
        shutil.rmtree(licenses_out)
    shutil.copytree(os.path.join(ROOT, "data", "quests", "LICENSES"), licenses_out)
    notice = (
        f"TranslateForever - Quests ({english_label} / {bcp})\n"
        f"Built from data/quests/locales/{bcp}/quests.json (WoW Forever build {build_ver}, {len(quests)} quests).\n\n"
        f"License: {license_summary}\n"
        f"Upstream MIT license texts (copyright and permission notices): LICENSES/ in this folder.\n"
        f"Full source audit: data/quests/SOURCES_AND_LICENSES.md in the TranslateForever repository.\n"
        f"Credits: PlusWorks Studio (TranslateForever), Raphaël / rphlmr (Forever Rosetta Stone),\n"
        f"AllTheThings WoW Addon (MIT), qqytqqyt / WoWTranslator (MIT),\n"
        f"Ninsew / Världen av Krigskraft (MIT), z4mbo / WOW Forver - Italiano (MIT).\n"
        f"Quest dialogue source text via Rusty Key / Spoken (code MIT; the game text is Blizzard's, not MIT).\n"
        f"World of Warcraft and related trademarks/game content are (c) Blizzard Entertainment, Inc.\n"
    )
    with open(os.path.join(out_dir, "ATTRIBUTION.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(notice)

    total_bytes = sum(os.path.getsize(os.path.join(out_dir, fn)) for fn in os.listdir(out_dir))
    print(f"Built {addon_name}: {len(quests)} quests, {len(by_bucket)} buckets, {len(chunk_files)} chunk files, {total_bytes/1024/1024:.2f} MB")
    return out_dir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", nargs="+", default=["tr-TR"], help="BCP-47 locale(s) to compile (e.g. tr-TR zh-CN)")
    args = ap.parse_args()
    for bcp in args.lang:
        build_pack(bcp)
    for path in write_pkgmeta_files():
        print("->", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
