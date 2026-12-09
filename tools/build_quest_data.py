"""Build offline World of Warcraft: Forever quest dataset for translation workflows.

Downloads/reads strictly verified MIT / permissive-attribution and official Blizzard
game-data sources (excluding GPL, CC BY-NC, CC BY-SA, All-Rights-Reserved, and
proprietary-scraped fields) and writes clean UTF-8 JSON datasets under data/quests/.

Usage:
    python tools/build_quest_data.py --cache-dir <dir>
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "quests")
WAGO_BUILD = "1.60.1.71309"

# Race IDs from WoW Forever 1.60.1.71139 ChrRaces.db2 (Alliance=0 -> Alliance, Alliance=1 -> Horde)
ALLIANCE_RACES = {1, 3, 4, 7, 11, 22, 25, 29, 30, 32, 34, 37, 52, 85, 86, 95}
HORDE_RACES = {2, 5, 6, 8, 9, 10, 26, 27, 28, 31, 35, 36, 70, 84, 96}

# Clean license policy for ForeverRosettaStone field provenance:
# ONLY accept:
#   1. Official Blizzard original game data (same copyright status as base en-US game text)
#   2. Spoken: Blizzard's quest dialogue as referenced by Forever Rosetta Stone. The text is Blizzard's,
#      not MIT (Spoken's MIT license covers its code only); per Spoken's THIRD_PARTY.md it is extracted
#      from a vmangos database. See data/quests/SOURCES_AND_LICENSES.md.
#   3. ForeverRosettaStoneAI with origin == "ai" (Raphaël / rphlmr's own permissive MIT-repo translations)
#   4. varldenAvKrigskraft (MIT-licensed Swedish translation)
# Strictly EXCLUDE: questie (ARR/GPLv3), wowhead/icyVeins/WoW Forever GG (proprietary),
#   foreverTR (CC BY-SA 4.0), czechForever (CC BY-NC 3.0), foreverTranslatedPolish (CC BY-NC-SA 4.0),
#   polishForever (CC BY 4.0), classicUA (GPL-3.0), egLink (CC BY 4.0), vmangos (GPL-2.0),
#   and ForeverRosettaStoneAI with origin == "community" (may adapt non-MIT community text).
ALLOWED_BLIZZARD_SOURCES = {
    ("blizzard", "original"),
    ("wowClient", "original"),
    ("wago", "original"),
    ("clientCapture", "original"),
    ("ForeverClientObservation", "original"),
    ("nativeContextReuse", "original"),
}
ALLOWED_MIT_FRS_SOURCES = {
    ("ForeverRosettaStoneAI", "ai"),
    ("varldenAvKrigskraft", "ai"),
    ("Spoken", "community"),
}
ALLOWED_FRS_PAIRS = ALLOWED_BLIZZARD_SOURCES | ALLOWED_MIT_FRS_SOURCES

LOCALE_MAP = {
    "enUS": ("en-US", "English (US)", "blizzard-official+mit"),
    "trTR": ("tr-TR", "Turkish", "mit-permissive"),
    "zhCN": ("zh-CN", "Chinese (Simplified)", "mit+blizzard-official"),
    "zhTW": ("zh-TW", "Chinese (Traditional)", "blizzard-official+mit"),
    "deDE": ("de-DE", "German", "blizzard-official+mit"),
    "esES": ("es-ES", "Spanish (Spain)", "blizzard-official+mit"),
    "esMX": ("es-MX", "Spanish (Latin America)", "blizzard-official+mit"),
    "frFR": ("fr-FR", "French", "blizzard-official+mit"),
    "itIT": ("it-IT", "Italian", "mit-permissive+blizzard-official"),
    "koKR": ("ko-KR", "Korean", "blizzard-official+mit"),
    "ptBR": ("pt-BR", "Portuguese (Brazil)", "blizzard-official+mit"),
    "ruRU": ("ru-RU", "Russian", "blizzard-official+mit"),
    "daDK": ("da-DK", "Danish", "mit-permissive"),
    "hrHR": ("hr-HR", "Croatian", "mit-permissive"),
    "ltLT": ("lt-LT", "Lithuanian", "mit-permissive"),
    "plPL": ("pl-PL", "Polish", "mit-permissive"),
    "roRO": ("ro-RO", "Romanian", "mit-permissive"),
    "svSE": ("sv-SE", "Swedish", "mit-permissive"),
    "thTH": ("th-TH", "Thai", "mit-permissive"),
    "csCZ": ("cs-CZ", "Czech", "mit-permissive"),
    "ukUA": ("uk-UA", "Ukrainian", "mit-permissive"),
}

# ---------------------------------------------------------------------------
# Lightweight recursive-descent Lua parser for AllTheThings Categories/*.lua
# ---------------------------------------------------------------------------
TOKEN_RE = re.compile(
    r'\s*(?:'
    r'(?P<comment>--[^\n]*)'
    r'|(?P<lstr>\[=\[.*?\]=\]|\[\[.*?\]\])'
    r'|(?P<str>"(?:\\.|[^"\\])*")'
    r'|(?P<num>-?\d+(?:\.\d+)?)'
    r'|(?P<ident>[A-Za-z_][A-Za-z0-9_]*)'
    r'|(?P<op>\.\.|[+\-*/.:])'
    r'|(?P<punct>[{}\[\](),=;])'
    r')',
    re.S,
)


def parse_att_lua_tree(src: str):
    m = re.search(r"categories\.[A-Za-z0-9_]+\s*=", src)
    if not m:
        return None
    pos = m.end()
    tokens = []
    while pos < len(src):
        tm = TOKEN_RE.match(src, pos)
        if not tm or tm.end() == pos:
            pos += 1
            continue
        pos = tm.end()
        kind = tm.lastgroup
        if kind == "comment":
            continue
        tokens.append((kind, tm.group(kind)))

    idx = 0
    n = len(tokens)

    def peek():
        return tokens[idx] if idx < n else (None, None)

    def consume(expected=None):
        nonlocal idx
        t = tokens[idx]
        if expected and t[1] != expected:
            raise ValueError(f"Expected {expected}, got {t} at {idx}")
        idx += 1
        return t

    def parse_val():
        val = parse_primary()
        while peek()[0] == "op" and peek()[1] in ("+", "-", "*", "/", ".."):
            op = consume()[1]
            rhs = parse_primary()
            if op == ".." and isinstance(val, str) and isinstance(rhs, str):
                val = val + rhs
            else:
                val = (op, val, rhs)
        return val

    def parse_primary():
        k, v = peek()
        if k == "lstr":
            consume()
            return v[3:-3] if v.startswith("[=[") else v[2:-2]
        if k == "str":
            consume()
            return v[1:-1]
        if k == "num":
            consume()
            return float(v) if "." in v else int(v)
        if k == "punct" and v == "{":
            return parse_table()
        if k == "punct" and v == "(":
            consume("(")
            inner = parse_val()
            if peek() == ("punct", ")"):
                consume(")")
            return inner
        if k == "ident":
            consume()
            if v == "true":
                return True
            if v == "false":
                return False
            if v == "nil":
                return None
            if v == "function":
                depth = 1
                while idx < n and depth > 0:
                    tk, tv = consume()
                    if tk == "ident" and tv in ("function", "if", "for", "while"):
                        depth += 1
                    elif tk == "ident" and tv == "end":
                        depth -= 1
                return None
            name = v
            while peek()[0] == "op" and peek()[1] in (".", ":"):
                sep = consume()[1]
                name += sep + consume()[1]
            if peek() == ("punct", "("):
                consume("(")
                args = []
                while peek() != ("punct", ")") and idx < n:
                    args.append(parse_val())
                    if peek() == ("punct", ","):
                        consume(",")
                if peek() == ("punct", ")"):
                    consume(")")
                return ("call", name, args)
            return ("ident", name)
        raise ValueError(f"Unexpected token {k}:{v} at {idx}")

    def parse_table():
        consume("{")
        arr = []
        dct = {}
        while peek() != ("punct", "}") and idx < n:
            if peek() == ("punct", "["):
                consume("[")
                key = parse_val()
                consume("]")
                consume("=")
                dct[key] = parse_val()
            elif peek()[0] == "ident" and idx + 1 < n and tokens[idx + 1] == ("punct", "="):
                key = consume()[1]
                consume("=")
                dct[key] = parse_val()
            else:
                arr.append(parse_val())
            if peek() in (("punct", ","), ("punct", ";")):
                consume()
        if peek() == ("punct", "}"):
            consume("}")
        if dct and not arr:
            return dct
        if arr and not dct:
            return arr
        if dct and arr:
            dct["_list"] = arr
            return dct
        return {}

    return parse_val()


def faction_from_att(r_val, races_val):
    if r_val == 1:
        return "horde"
    if r_val == 2:
        return "alliance"
    if isinstance(races_val, list) and races_val:
        rset = {x for x in races_val if isinstance(x, int)}
        has_a = bool(rset & ALLIANCE_RACES)
        has_h = bool(rset & HORDE_RACES)
        if has_a and not has_h:
            return "alliance"
        if has_h and not has_a:
            return "horde"
        if has_a and has_h:
            return "both"
    return None


def parse_att_flavor(cat_dir: str):
    quests = {}
    never_impl = set()
    hidden = set()

    def walk(node, cat, ctx_faction=None, ctx_map=None, ctx_unavail=False):
        if isinstance(node, list):
            for x in node:
                walk(x, cat, ctx_faction, ctx_map, ctx_unavail)
            return
        if isinstance(node, dict):
            if "_list" in node:
                walk(node["_list"], cat, ctx_faction, ctx_map, ctx_unavail)
            if "g" in node:
                walk(node["g"], cat, ctx_faction, ctx_map, ctx_unavail)
            return
        if isinstance(node, tuple) and node[0] == "call":
            fn, args = node[1], node[2]
            attrs = {}
            for a in args:
                if isinstance(a, dict):
                    attrs = a
            my_fac = faction_from_att(attrs.get("r"), attrs.get("races")) or ctx_faction
            my_map = ctx_map
            if fn == "m" and args and isinstance(args[0], int):
                my_map = args[0]
            elif isinstance(attrs.get("mapID"), int):
                my_map = attrs["mapID"]
            elif isinstance(attrs.get("maps"), list) and attrs["maps"] and isinstance(attrs["maps"][0], int):
                my_map = attrs["maps"][0]
            my_unavail = ctx_unavail or bool(attrs.get("u"))

            if fn == "q" and args and isinstance(args[0], int):
                qid = args[0]
                if cat == "NeverImplemented":
                    never_impl.add(qid)
                elif cat == "HiddenQuestTriggers":
                    hidden.add(qid)
                else:
                    lvl = attrs.get("lvl")
                    if isinstance(lvl, list) and lvl:
                        lvl = lvl[0]
                    if not isinstance(lvl, int):
                        lvl = None
                    races = [x for x in attrs["races"] if isinstance(x, int)] if isinstance(attrs.get("races"), list) else None
                    classes = [x for x in attrs["c"] if isinstance(x, int)] if isinstance(attrs.get("c"), list) else None
                    prereqs = [x for x in attrs["sourceQuests"] if isinstance(x, int)] if isinstance(attrs.get("sourceQuests"), list) else None
                    rec = {
                        "faction": my_fac or "both",
                        "category": cat,
                        "mapId": my_map,
                        "level": lvl,
                        "races": races,
                        "classes": classes,
                        "prereqs": prereqs,
                        "repeatable": bool(
                            attrs.get("isRepeatable")
                            or attrs.get("isDaily")
                            or attrs.get("isWeekly")
                            or attrs.get("isYearly")
                        ),
                        "unobtainable": my_unavail,
                    }
                    prev = quests.get(qid)
                    if prev is None:
                        quests[qid] = rec
                    else:
                        if {prev["faction"], rec["faction"]} == {"alliance", "horde"}:
                            prev["faction"] = "both"
                        if not prev["level"] and rec["level"]:
                            prev["level"] = rec["level"]
                        if not prev["mapId"] and rec["mapId"]:
                            prev["mapId"] = rec["mapId"]
                        if not prev["prereqs"] and rec["prereqs"]:
                            prev["prereqs"] = rec["prereqs"]

            for a in args:
                if isinstance(a, list):
                    walk(a, cat, my_fac, my_map, my_unavail)
                elif isinstance(a, dict):
                    if "_list" in a:
                        walk(a["_list"], cat, my_fac, my_map, my_unavail)
                    if "g" in a:
                        walk(a["g"], cat, my_fac, my_map, my_unavail)
                elif isinstance(a, tuple) and a[0] == "call":
                    walk(a, cat, my_fac, my_map, my_unavail)

    for fn in sorted(os.listdir(cat_dir)):
        if not fn.endswith(".lua"):
            continue
        with open(os.path.join(cat_dir, fn), "r", encoding="utf-8-sig") as f:
            tree = parse_att_lua_tree(f.read())
        if tree is not None:
            walk(tree, fn[:-4])
    return quests, never_impl, hidden


def parse_att_dondata_titles(att_quests_lua: str) -> dict[int, str]:
    """Read English quest titles from MIT-licensed ATT_Quests.lua."""
    titles = {}
    if not os.path.exists(att_quests_lua):
        return titles
    with open(att_quests_lua, "r", encoding="utf-8") as f:
        in_table = False
        for line in f:
            if line.startswith("ns.ATT_QUESTS = {"):
                in_table = True
                continue
            if in_table:
                if line.startswith("}"):
                    break
                m = re.match(r'^\[(\d+)\]=\{.*,"([^"]*)"(?:,"[^"]*")?(?:,\d+)?\},?$', line.strip())
                if m:
                    titles[int(m.group(1))] = m.group(2)
    return titles


def parse_qqytqqyt_cn(cn_lua_path: str) -> dict[int, dict[str, str]]:
    """Parse MIT-licensed qqytqqyt/WoWTranslator QuestData_cn.lua (WoW Forever)."""
    out = {}
    if not os.path.exists(cn_lua_path):
        return out
    with open(cn_lua_path, "r", encoding="utf-8") as f:
        txt = f.read()

    def clean(s: str) -> str:
        s = s.replace("NEW_LINE", "\n").strip()
        if s.startswith("$T"):
            return ""
        return s

    for m in re.finditer(r"B\(\d+,\s*\[=\[\n(.*?)\n\]=\]\)", txt, re.S):
        for row in m.group(1).splitlines():
            parts = row.split("\t")
            if parts and parts[0].isdigit():
                qid = int(parts[0])
                rec = {}
                mapping = [
                    ("title", 1),
                    ("objective", 2),
                    ("description", 3),
                    ("progress", 4),
                    ("reward", 5),
                ]
                for field, col in mapping:
                    if col < len(parts):
                        val = clean(parts[col])
                        if val:
                            rec[field] = val
                if rec:
                    out[qid] = rec
    return out


def parse_z4mbo_it(z4mbo_data_dir: str) -> dict[int, dict[str, str]]:
    """Parse MIT-licensed z4mbo/WOW-Forver-Italiano quest tables (fallback for it-IT)."""
    out: dict[int, dict[str, str]] = defaultdict(dict)
    if not os.path.isdir(z4mbo_data_dir):
        return out

    def unesc(s: str) -> str:
        return s.replace("\\n", "\n").replace('\\"', '"').replace("$B", "\n").replace("$b", "\n").strip()

    # 1. QuestCacheExpanded.lua: [id] = { "enTitle", "objectives", "description" }
    qce = os.path.join(z4mbo_data_dir, "QuestCacheExpanded.lua")
    if os.path.exists(qce):
        txt = open(qce, "r", encoding="utf-8").read()
        for m in re.finditer(r'\[(\d+)\]\s*=\s*\{\s*"(?:\\.|[^"\\])*"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"', txt):
            qid = int(m.group(1))
            obj, desc = unesc(m.group(2)), unesc(m.group(3))
            if obj:
                out[qid]["objective"] = obj
            if desc:
                out[qid]["description"] = desc

    # 2. Quests.lua / LiveQuests.lua / QuestTitlesExtra.lua / BetaQuestCorrections.lua
    for fn in ["Quests.lua", "LiveQuests.lua", "QuestTitlesExtra.lua"]:
        p = os.path.join(z4mbo_data_dir, fn)
        if not os.path.exists(p):
            continue
        txt = open(p, "r", encoding="utf-8").read()
        for m in re.finditer(r'(?:ns\.data\.quests)?\[(\d+)\]\s*=\s*\{(.*?)\}', txt, re.S):
            qid = int(m.group(1))
            body = m.group(2)
            for k_lua, k_out in [("title", "title"), ("objectives", "objective"), ("description", "description"), ("progress", "progress"), ("completion", "reward")]:
                fm = re.search(rf'\b{k_lua}\s*=\s*"((?:\\.|[^"\\])*)"', body)
                if fm:
                    val = unesc(fm.group(1))
                    if val:
                        out[qid][k_out] = val

    bqc = os.path.join(z4mbo_data_dir, "BetaQuestCorrections.lua")
    if os.path.exists(bqc):
        txt = open(bqc, "r", encoding="utf-8").read()
        for m in re.finditer(r'addBetaText\(\s*(\d+)\s*,\s*"(?:\\.|[^"\\])*"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*\)', txt, re.S):
            qid = int(m.group(1))
            obj, desc = unesc(m.group(2)), unesc(m.group(3))
            if obj:
                out[qid]["objective"] = obj
            if desc:
                out[qid]["description"] = desc

    return dict(out)


def fetch_wago_csv(table: str, cache_dir: str) -> list[dict[str, str]]:
    wago_cache = os.path.join(cache_dir, "wago")
    os.makedirs(wago_cache, exist_ok=True)
    path = os.path.join(wago_cache, f"{table}_{WAGO_BUILD}.csv")
    if not os.path.exists(path):
        url = f"https://wago.tools/db2/{table}/csv?build={WAGO_BUILD}&locale=enUS"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
        with open(path, "wb") as f:
            f.write(raw)
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def norm_dialogue(s: str) -> str:
    return s.replace("\r\n", "\n").replace("\r", "\n").replace("$B", "\n").replace("$b", "\n").strip()


def extract_clean_dialogue(dctx: dict, dlg: dict, meta_fields: dict, stage: str):
    """Pick the primary (lowest variant) clean dialogue string for progress/complete."""
    candidates = []
    for h, ctx in dctx.items():
        if ctx.get("stage") != stage or h not in dlg:
            continue
        fm = meta_fields.get(f"dialogue.{h}") or {}
        pair = (fm.get("source", ""), fm.get("origin", ""))
        if pair not in ALLOWED_FRS_PAIRS:
            continue
        text = norm_dialogue(dlg[h])
        if not text:
            continue
        var = ctx.get("variant", 999)
        if not isinstance(var, int):
            var = 999
        candidates.append((var, h, text, fm.get("source", "")))
    if not candidates:
        return None, None
    candidates.sort(key=lambda x: (x[0], x[1]))
    return candidates[0][2], candidates[0][3]


def write_json(path: str, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def ensure_cache(cache_dir: str):
    """Ensure required MIT/open upstream caches exist under cache_dir."""
    os.makedirs(cache_dir, exist_ok=True)
    frs_dir = os.path.join(cache_dir, "frs")
    att_dir = os.path.join(cache_dir, "att")
    z4mbo_dir = os.path.join(cache_dir, "z4mbo")
    raw_dir = os.path.join(cache_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    def sparse_clone(url: str, target: str, paths: list[str]):
        if os.path.isdir(target) and os.path.isdir(os.path.join(target, ".git")):
            return
        subprocess.run(
            ["git", "-c", "http.sslBackend=openssl", "clone", "--depth", "1", "--filter=blob:none", "--no-checkout", url, target],
            check=True,
        )
        subprocess.run(["git", "-C", target, "config", "http.sslBackend", "openssl"], check=True)
        subprocess.run(["git", "-C", target, "sparse-checkout", "init", "--cone"], check=True)
        subprocess.run(["git", "-C", target, "sparse-checkout", "set", *paths], check=True)
        subprocess.run(["git", "-C", target, "checkout"], check=True)

    sparse_clone(
        "https://github.com/rphlmr/forever-rosetta-stone.git",
        frs_dir,
        ["catalogs/quests", "ForeverRosettaStone/notices"],
    )
    sparse_clone(
        "https://github.com/ATTWoWAddon/AllTheThings.git",
        att_dir,
        ["db/Camelot", "db/Vanilla/Categories", "db/VanillaSOD/Categories"],
    )
    sparse_clone(
        "https://github.com/z4mbo/WOW-Forver-Italiano.git",
        z4mbo_dir,
        ["LICENSE", "Addon/Data"],
    )

    raw_urls = {
        "ATT_Quests.lua": "https://raw.githubusercontent.com/WoW-Forever-Addons/dondata/main/Data/ATT_Quests.lua",
        "QuestData_cn.lua": "https://raw.githubusercontent.com/qqytqqyt/WoWTranslator/master/WoWChinese/Forever/WoWeuCN_Quests/QuestData_cn.lua",
        "qqytqqyt_LICENSE.txt": "https://raw.githubusercontent.com/qqytqqyt/WoWTranslator/master/LICENSE",
        "frs_LICENSE.md": "https://raw.githubusercontent.com/rphlmr/forever-rosetta-stone/main/LICENSE.md",
        "att_LICENSE.txt": "https://raw.githubusercontent.com/ATTWoWAddon/AllTheThings/master/LICENSE",
        "spoken_LICENSE.txt": "https://raw.githubusercontent.com/rusty-key/spoken-wow/master/LICENSE",
    }
    for fname, url in raw_urls.items():
        p = os.path.join(raw_dir, fname)
        if not os.path.exists(p):
            req = urllib.request.Request(url, headers={"User-Agent": "TranslateForever-Builder"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            with open(p, "wb") as f:
                f.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-dir", required=True, help="Directory holding cached upstream sources")
    args = ap.parse_args()
    cache = args.cache_dir
    ensure_cache(cache)

    print(f"1. Loading Wago DB2 reference tables ({WAGO_BUILD})...")
    qv2_rows = fetch_wago_csv("QuestV2", cache)
    qv2_ids = {int(r["ID"]) for r in qv2_rows}

    area_rows = fetch_wago_csv("AreaTable", cache)
    area_info = {}
    for r in area_rows:
        aid = int(r["ID"])
        area_info[aid] = {
            "name": r.get("AreaName_lang") or r.get("ZoneName") or "",
            "parent": int(r["ParentAreaID"]) if r.get("ParentAreaID", "").isdigit() else 0,
            "factionMask": int(r["FactionGroupMask"]) if r.get("FactionGroupMask", "").isdigit() else 0,
        }

    uimap_rows = fetch_wago_csv("UiMap", cache)
    uimap_names = {int(r["ID"]): r.get("Name_lang", "") for r in uimap_rows if r.get("ID", "").isdigit()}

    race_rows = fetch_wago_csv("ChrRaces", cache)
    race_names = {int(r["ID"]): r.get("Name_lang", "") for r in race_rows if r.get("ID", "").isdigit()}

    class_rows = fetch_wago_csv("ChrClasses", cache)
    class_names = {int(r["ID"]): r.get("Name_lang", "") for r in class_rows if r.get("ID", "").isdigit()}

    print("2. Parsing AllTheThings (MIT) Camelot + VanillaSOD + Vanilla quest metadata...")
    att_db = os.path.join(cache, "att", "db")
    cam_q, cam_ni, _ = parse_att_flavor(os.path.join(att_db, "Camelot", "Categories"))
    sod_q, sod_ni, _ = parse_att_flavor(os.path.join(att_db, "VanillaSOD", "Categories"))
    van_q, van_ni, _ = parse_att_flavor(os.path.join(att_db, "Vanilla", "Categories"))
    att_titles = parse_att_dondata_titles(os.path.join(cache, "raw", "ATT_Quests.lua"))

    print("3. Parsing MIT community packs (qqytqqyt zh-CN, z4mbo it-IT)...")
    cn_mit = parse_qqytqqyt_cn(os.path.join(cache, "raw", "QuestData_cn.lua"))
    it_mit = parse_z4mbo_it(os.path.join(cache, "z4mbo", "Addon", "Data"))
    print(f"   qqytqqyt zh-CN: {len(cn_mit)} quests | z4mbo it-IT: {len(it_mit)} quests")

    print("4. Loading ForeverRosettaStone quest catalog and applying strict license filter...")
    frs_quests_dir = os.path.join(cache, "frs", "catalogs", "quests")
    frs_playable = {}
    excluded_status = Counter()
    for fn in sorted(os.listdir(frs_quests_dir)):
        if not fn.endswith(".json") or not fn[:-5].isdigit():
            continue
        qid = int(fn[:-5])
        with open(os.path.join(frs_quests_dir, fn), "r", encoding="utf-8") as f:
            d = json.load(f)
        us = d.get("usageStatus")
        if us:
            excluded_status[str(us)] += 1
            continue
        frs_playable[qid] = d

    # Union of all playable Forever quests: FRS playable + ATT Camelot real quests
    all_qids = sorted(set(frs_playable.keys()) | set(cam_q.keys()))
    print(f"   Total playable WoW Forever quests: {len(all_qids)} (excluded usageStatus: {dict(excluded_status)})")

    # Build master index + per-locale clean dictionaries
    master_index = {}
    locale_quests = {bcp: {} for _, (bcp, _, _) in LOCALE_MAP.items()}
    locale_source_stats = {bcp: defaultdict(Counter) for _, (bcp, _, _) in LOCALE_MAP.items()}
    locale_excluded_stats = {bcp: defaultdict(Counter) for _, (bcp, _, _) in LOCALE_MAP.items()}
    faction_counts = Counter()
    faction_src_counts = Counter()

    def resolve_zone(area_id, map_id):
        if area_id and area_id in area_info:
            ai = area_info[area_id]
            parent = ai["parent"]
            if parent and parent in area_info and area_info[parent]["name"]:
                sub = ai["name"]
                par = area_info[parent]["name"]
                return f"{par} ({sub})" if sub and sub != par else par
            if ai["name"]:
                return ai["name"]
        if map_id and map_id in uimap_names and uimap_names[map_id]:
            return uimap_names[map_id]
        return None

    for qid in all_qids:
        qstr = str(qid)
        frs = frs_playable.get(qid) or {}
        area_id = frs.get("areaId")
        dctx = frs.get("dialogueContexts") or {}
        frs_locs = frs.get("locales") or {}

        # Faction & metadata resolution (strictly MIT ATT + Blizzard AreaTable fallback)
        meta = None
        fac_src = None
        if qid in cam_q:
            meta = cam_q[qid]
            fac_src = "AllTheThings/Camelot"
        elif qid in sod_q:
            meta = sod_q[qid]
            fac_src = "AllTheThings/VanillaSOD"
        elif qid in van_q:
            meta = van_q[qid]
            fac_src = "AllTheThings/Vanilla"

        if meta:
            faction = meta["faction"]
            category = meta["category"]
            map_id = meta["mapId"]
            level = meta["level"]
            races = meta["races"]
            classes = meta["classes"]
            prereqs = meta["prereqs"]
            repeatable = meta["repeatable"]
        else:
            category = None
            map_id = None
            level = None
            races = None
            classes = None
            prereqs = None
            repeatable = False
            # Fallback to AreaTable.FactionGroupMask ONLY for pure Alliance (2) / pure Horde (4) home zones
            mask = area_info.get(area_id, {}).get("factionMask", 0) if area_id else 0
            if mask == 2:
                faction = "alliance"
                fac_src = "AreaTable.FactionGroupMask"
            elif mask == 4:
                faction = "horde"
                fac_src = "AreaTable.FactionGroupMask"
            else:
                faction = "unknown"
                fac_src = "unclassified"

        zone_name = resolve_zone(area_id, map_id)
        faction_counts[faction] += 1
        faction_src_counts[fac_src] += 1

        # Extract per-locale clean text fields
        for wow_loc, (bcp, _, _) in LOCALE_MAP.items():
            ldata = frs_locs.get(wow_loc) or {}
            mfields = (ldata.get("translationMetadata") or {}).get("fields") or {}
            entry = {}
            sources = {}

            for frs_field, out_field in [("title", "title"), ("summary", "objective"), ("description", "description")]:
                val = ldata.get(frs_field)
                if not isinstance(val, str) or not val.strip():
                    continue
                fm = mfields.get(frs_field) or {}
                src_name = fm.get("source", "")
                orig = fm.get("origin", "")
                if (src_name, orig) in ALLOWED_FRS_PAIRS:
                    entry[out_field] = val.replace("\r\n", "\n").replace("\r", "\n").strip()
                    sources[out_field] = src_name
                    locale_source_stats[bcp][out_field][f"{src_name} ({orig})"] += 1
                else:
                    locale_excluded_stats[bcp][out_field][f"{src_name} ({orig})"] += 1

            # Progress & Reward (complete) dialogue
            for stage, out_field in [("progress", "progress"), ("complete", "reward")]:
                dtext, dsrc = extract_clean_dialogue(dctx, ldata.get("dialogue") or {}, mfields, stage)
                if dtext:
                    entry[out_field] = dtext
                    sources[out_field] = dsrc
                    locale_source_stats[bcp][out_field][dsrc] += 1
                else:
                    # count if non-MIT existed for this stage
                    for h, ctx in dctx.items():
                        if ctx.get("stage") == stage and h in (ldata.get("dialogue") or {}):
                            fm = mfields.get(f"dialogue.{h}") or {}
                            locale_excluded_stats[bcp][out_field][f"{fm.get('source','')} ({fm.get('origin','')})"] += 1
                            break

            # Supplement zh-CN from qqytqqyt/WoWTranslator (MIT) for any missing field (especially objective/progress/reward!)
            if bcp == "zh-CN" and qid in cn_mit:
                for fld, val in cn_mit[qid].items():
                    if fld not in entry and val:
                        entry[fld] = val
                        sources[fld] = "WoWTranslator-qqytqqyt"
                        locale_source_stats[bcp][fld]["WoWTranslator-qqytqqyt (MIT)"] += 1

            # Supplement it-IT from z4mbo/WOW-Forver-Italiano (MIT) for any missing field
            if bcp == "it-IT" and qid in it_mit:
                for fld, val in it_mit[qid].items():
                    if fld not in entry and val:
                        entry[fld] = val
                        sources[fld] = "WOWForverItaliano-z4mbo"
                        locale_source_stats[bcp][fld]["WOWForverItaliano-z4mbo (MIT)"] += 1

            # Fallback English title from ATT_Quests.lua (MIT) for ATT-Camelot quests missing in FRS
            if bcp == "en-US" and "title" not in entry and qid in att_titles and att_titles[qid]:
                entry["title"] = att_titles[qid]
                sources["title"] = "AllTheThings"
                locale_source_stats[bcp]["title"]["AllTheThings (MIT)"] += 1

            if entry:
                rec = {"faction": faction}
                if zone_name:
                    rec["zone"] = zone_name
                for fld in ("title", "objective", "description", "progress", "reward"):
                    if fld in entry:
                        rec[fld] = entry[fld]
                rec["sources"] = sources
                locale_quests[bcp][qstr] = rec

        en_entry = locale_quests["en-US"].get(qstr) or {}
        idx_rec = {
            "id": qid,
            "faction": faction,
            "factionSource": fac_src,
            "inClientQuestV2": qid in qv2_ids,
        }
        if en_entry.get("title"):
            idx_rec["enTitle"] = en_entry["title"]
        if category:
            idx_rec["category"] = category
        if area_id is not None:
            idx_rec["areaId"] = area_id
        if map_id is not None:
            idx_rec["mapId"] = map_id
        if zone_name:
            idx_rec["zone"] = zone_name
        if level is not None:
            idx_rec["level"] = level
        if races:
            idx_rec["races"] = [race_names.get(r, str(r)) for r in races]
        if classes:
            idx_rec["classes"] = [class_names.get(c, str(c)) for c in classes]
        if prereqs:
            idx_rec["prereqs"] = prereqs
        if repeatable:
            idx_rec["repeatable"] = True
        master_index[qstr] = idx_rec

    # Quest texts captured from the game client by the addon (tools/import_quest_captures.py): Blizzard's
    # original en-US text for fields no other source has (mostly progress and reward dialogue, which the
    # client does not cache). Only missing fields are filled; fields still carrying a "review" note are skipped.
    captures_path = os.path.join(OUT_DIR, "captures", "en-US.json")
    captures: dict[str, dict] = {}
    if os.path.isfile(captures_path):
        with open(captures_path, "r", encoding="utf-8") as f:
            captures = json.load(f)
    for qstr, fields_dict in captures.items():
        if qstr not in master_index or not isinstance(fields_dict, dict):
            continue
        rec = locale_quests["en-US"].get(qstr)
        for fld in ("title", "objective", "description", "progress", "reward"):
            item = fields_dict.get(fld)
            if not isinstance(item, dict) or "review" in item:
                continue
            val = item.get("text")
            if not isinstance(val, str) or not val.strip() or (rec and fld in rec):
                continue
            if rec is None:
                rec = {"faction": master_index[qstr]["faction"]}
                if master_index[qstr].get("zone"):
                    rec["zone"] = master_index[qstr]["zone"]
                rec["sources"] = {}
                locale_quests["en-US"][qstr] = rec
            rec[fld] = val.replace("\r\n", "\n").replace("\r", "\n").strip()
            rec.setdefault("sources", {})[fld] = "clientCapture"
            locale_source_stats["en-US"][fld]["clientCapture (original)"] += 1
            if fld == "title":
                master_index[qstr].setdefault("enTitle", rec[fld])

    # Preserve any existing TranslateForever original MIT overlay files before rebuilding OUT_DIR
    saved_overlays: dict[str, dict] = {}
    existing_locales_dir = os.path.join(OUT_DIR, "locales")
    if os.path.isdir(existing_locales_dir):
        for loc_name in os.listdir(existing_locales_dir):
            ov_path = os.path.join(existing_locales_dir, loc_name, "translateforever.json")
            if os.path.isfile(ov_path):
                with open(ov_path, "r", encoding="utf-8") as f:
                    saved_overlays[loc_name] = json.load(f)

    # Apply preserved TranslateForever MIT overlays
    for bcp, ov_map in saved_overlays.items():
        if bcp not in locale_quests:
            continue
        for qstr, fields_dict in ov_map.items():
            if qstr not in master_index:
                continue
            rec = locale_quests[bcp].get(qstr)
            if rec is None:
                rec = {"faction": master_index[qstr]["faction"]}
                if master_index[qstr].get("zone"):
                    rec["zone"] = master_index[qstr]["zone"]
                rec["sources"] = {}
                locale_quests[bcp][qstr] = rec
            for fld, val in fields_dict.items():
                if fld in ("title", "objective", "description", "progress", "reward") and isinstance(val, str) and val.strip():
                    rec[fld] = val.strip()
                    rec.setdefault("sources", {})[fld] = "TranslateForever"
                    locale_source_stats[bcp][fld]["TranslateForever (MIT)"] += 1

    print("5. Writing data/quests/ outputs...")
    os.makedirs(OUT_DIR, exist_ok=True)
    for sub in ("LICENSES", "factions", "locales"):
        sub_p = os.path.join(OUT_DIR, sub)
        if os.path.exists(sub_p):
            shutil.rmtree(sub_p)

    # Copy MIT license texts verbatim into data/quests/LICENSES/
    lic_dir = os.path.join(OUT_DIR, "LICENSES")
    os.makedirs(lic_dir, exist_ok=True)
    lic_copies = [
        (os.path.join(cache, "raw", "att_LICENSE.txt"), "AllTheThings-MIT.txt"),
        (os.path.join(cache, "raw", "frs_LICENSE.md"), "ForeverRosettaStone-MIT.md"),
        (os.path.join(cache, "raw", "spoken_LICENSE.txt"), "Spoken-MIT.txt"),
        (os.path.join(cache, "raw", "qqytqqyt_LICENSE.txt"), "WoWTranslator-qqytqqyt-MIT.txt"),
        (os.path.join(cache, "z4mbo", "LICENSE"), "WOWForverItaliano-MIT.txt"),
        (os.path.join(cache, "frs", "ForeverRosettaStone", "notices", "swedish-declaration.json"), "VarldenAvKrigskraft-MIT.json"),
    ]
    for src_p, dst_n in lic_copies:
        if os.path.exists(src_p):
            shutil.copy2(src_p, os.path.join(lic_dir, dst_n))

    # Keep the client captures next to the outputs (they are an input, re-read on the next build)
    if captures:
        write_json(captures_path, captures)

    # Write master index
    write_json(os.path.join(OUT_DIR, "index.json"), master_index)

    # Write faction-split English master datasets (alliance, horde, both, unknown)
    for fac in ("alliance", "horde", "both", "unknown"):
        fac_data = {}
        for qstr, idx_rec in master_index.items():
            if idx_rec["faction"] != fac:
                continue
            en_rec = locale_quests["en-US"].get(qstr) or {}
            combined = dict(idx_rec)
            for fld in ("title", "objective", "description", "progress", "reward"):
                if fld in en_rec:
                    combined[fld] = en_rec[fld]
            if "sources" in en_rec:
                combined["sources"] = en_rec["sources"]
            fac_data[qstr] = combined
        write_json(os.path.join(OUT_DIR, "factions", f"{fac}.json"), fac_data)

    # Write per-language folders under data/quests/locales/<bcp>/
    manifest_locales = {}
    en_all = locale_quests["en-US"]

    for wow_loc, (bcp, lang_name, lic_tier) in LOCALE_MAP.items():
        qmap = locale_quests[bcp]
        loc_dir = os.path.join(OUT_DIR, "locales", bcp)
        write_json(os.path.join(loc_dir, "quests.json"), qmap)
        if bcp in saved_overlays:
            write_json(os.path.join(loc_dir, "translateforever.json"), saved_overlays[bcp])

        # Compute field coverage & missing translation list compared to en-US
        field_counts = {f: sum(1 for r in qmap.values() if f in r) for f in ("title", "objective", "description", "progress", "reward")}
        by_fac = Counter(r["faction"] for r in qmap.values())
        missing_vs_en = {}
        if bcp != "en-US":
            for qstr, en_r in en_all.items():
                loc_r = qmap.get(qstr) or {}
                miss_fields = [f for f in ("title", "objective", "description", "progress", "reward") if f in en_r and f not in loc_r]
                if miss_fields:
                    missing_vs_en[qstr] = {
                        "faction": en_r["faction"],
                        "zone": en_r.get("zone"),
                        "missing": miss_fields,
                    }

        meta_obj = {
            "locale": bcp,
            "wowLocale": wow_loc,
            "language": lang_name,
            "licenseTier": lic_tier,
            "totalQuestsWithAnyField": len(qmap),
            "fieldCounts": field_counts,
            "byFaction": dict(by_fac),
            "missingFieldsVsEnUSCount": len(missing_vs_en),
            "includedSources": {f: dict(c) for f, c in locale_source_stats[bcp].items()},
            "excludedNonMitSources": {f: dict(c) for f, c in locale_excluded_stats[bcp].items()},
        }
        write_json(os.path.join(loc_dir, "meta.json"), meta_obj)

        # For Turkish (tr-TR), also write a ready-to-translate todo.json containing the exact English source text of every missing field!
        if bcp == "tr-TR":
            todo = {}
            for qstr, m_info in missing_vs_en.items():
                en_r = en_all[qstr]
                todo[qstr] = {
                    "faction": en_r["faction"],
                    "zone": en_r.get("zone"),
                    "missing": m_info["missing"],
                    "en": {f: en_r[f] for f in m_info["missing"]},
                }
            write_json(os.path.join(loc_dir, "todo.json"), todo)

        manifest_locales[bcp] = {
            "language": lang_name,
            "licenseTier": lic_tier,
            "quests": len(qmap),
            "fields": field_counts,
            "missingQuestsVsEnUS": len(missing_vs_en),
        }

    manifest = {
        "game": "World of Warcraft: Forever",
        "clientBuild": WAGO_BUILD,
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totalPlayableQuests": len(all_qids),
        "excludedUsageStatus": dict(excluded_status),
        "factions": dict(faction_counts),
        "factionSources": dict(faction_src_counts),
        "locales": manifest_locales,
    }
    write_json(os.path.join(OUT_DIR, "manifest.json"), manifest)

    print("\n=== BUILD COMPLETE ===")
    print(f"Total playable WoW Forever quests: {len(all_qids)}")
    print("Factions:", dict(faction_counts))
    print("\nLocale summary:")
    for bcp, info in manifest_locales.items():
        fc = info["fields"]
        print(
            f"  {bcp:6s} ({info['language']:24s}) [{info['licenseTier']:32s}]: "
            f"quests={info['quests']:4d} | title={fc['title']:4d} obj={fc['objective']:4d} "
            f"desc={fc['description']:4d} prog={fc['progress']:4d} rew={fc['reward']:4d}"
        )


if __name__ == "__main__":
    main()
