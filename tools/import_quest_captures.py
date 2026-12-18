"""Eklentinin oyunda topladığı görev metinlerini veri setine aktarır.

Eklenti, çevrimdışı paketin bilmediği görev metinlerini (çoğu ilerleme ve teslim metni; istemci bunları
önbelleğinde tutmaz) NPC ile konuşulurken SavedVariables dosyasına yazar:
TranslateForeverDB.questTexts[görev][rol] = { text, class, race, locale, build }.
Toplama yalnızca geliştirici ayarı açıkken çalışır: oyunda bir kez "/tf collect" yazın (aynı komut kapatır;
ayar hesapta saklanır). Önceden toplanmış kayıtlar ayar kapalıyken de dosyada durur ve aktarılabilir.
Bu araç o kaydı okur ve data/quests/captures/en-US.json dosyasına ekler; tools/build_quest_data.py
dosyayı "clientCapture" kaynağıyla (oyunun özgün metni) veri setine katar.

Kullanım (oyundan çıktıktan ya da /reload yazdıktan sonra; kayıt o zaman diske yazılır):
    python tools/import_quest_captures.py --wow "D:\\World of Warcraft\\_forever_"
    python tools/import_quest_captures.py <...\\SavedVariables\\TranslateForever.lua> [başka dosyalar]

Kurallar:
  - Yalnızca İngilizce istemcide (enUS) yakalanan ve veri setinde henüz bulunmayan alanlar alınır.
  - Karakter adı eklentide $N ile değiştirilir; bu araç kayıttaki öteki karakter adlarını da arar.
    Hesap adı, karakter adı ya da dosya yolu çıktıya ve veri dosyasına yazılmaz.
  - Metinde yakalayan karakterin sınıf ya da ırk adı geçiyorsa alana "review" notu eklenir ve derleme o
    alanı atlar: metin oyuncuya sesleniyorsa sözcüğü $C / $R ile değiştirip notu silin, seslenmiyorsa
    yalnızca notu silin.
  - Dosyada zaten bulunan alanların üzerine yazılmaz (elle yapılan düzeltme korunur); --replace ile yazılır.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTS_DIR = os.path.join(ROOT, "data", "quests")
CAPTURES_PATH = os.path.join(QUESTS_DIR, "captures", "en-US.json")
FIELDS = ("title", "objective", "description", "progress", "reward")

_NUMBER = re.compile(r"-?(?:0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)")
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "a": "\a", "b": "\b", "f": "\f", "v": "\v", "\n": "\n"}


class LuaData:
    """SavedVariables dosyasındaki veriyi okur (yalnızca değerler; Lua kodu çalıştırılmaz)."""

    def __init__(self, raw: bytes):
        self.s = raw.decode("latin-1")               # bayt = karakter; yazılar sonradan UTF-8 olarak çözülür
        self.i = 0

    def fail(self, what: str):
        line = self.s.count("\n", 0, self.i) + 1
        raise ValueError(f"SavedVariables okunamadı (satır {line}): {what}")

    def space(self):
        s = self.s
        while self.i < len(s):
            if s[self.i] in " \t\r\n":
                self.i += 1
            elif s.startswith("--", self.i):
                end = s.find("\n", self.i)
                self.i = len(s) if end < 0 else end
            else:
                break

    def take(self, ch: str):
        self.space()
        if not self.s.startswith(ch, self.i):
            self.fail(f"'{ch}' bekleniyordu")
        self.i += len(ch)

    def string(self) -> str:
        quote = self.s[self.i]
        self.i += 1
        out = []
        while True:
            if self.i >= len(self.s):
                self.fail("yazı kapanmadı")
            ch = self.s[self.i]
            self.i += 1
            if ch == quote:
                break
            if ch != "\\":
                out.append(ch)
                continue
            esc = self.s[self.i]
            digits = re.compile(r"\d{1,3}").match(self.s, self.i)
            if digits:
                out.append(chr(int(digits.group()) % 256))
                self.i = digits.end()
            else:
                out.append(_ESCAPES.get(esc, esc))
                self.i += 1
        return "".join(out).encode("latin-1").decode("utf-8", "replace")

    def value(self):
        self.space()
        if self.i >= len(self.s):
            self.fail("değer bekleniyordu")
        ch = self.s[self.i]
        if ch == "{":
            return self.table()
        if ch in "\"'":
            return self.string()
        number = _NUMBER.match(self.s, self.i)
        if number:
            self.i = number.end()
            text = number.group()
            try:
                return int(text, 0)
            except ValueError:
                return float(text)
        name = _NAME.match(self.s, self.i)
        if name and name.group() in ("true", "false", "nil"):
            self.i = name.end()
            return {"true": True, "false": False, "nil": None}[name.group()]
        self.fail("tanınmayan değer")

    def table(self) -> dict:
        self.take("{")
        out, index = {}, 1
        while True:
            self.space()
            if self.s.startswith("}", self.i):
                self.i += 1
                return out
            if self.s.startswith("[", self.i) and not self.s.startswith(("[[", "[="), self.i):
                self.i += 1
                key = self.value()
                self.take("]")
                self.take("=")
                out[key] = self.value()
            else:
                name = _NAME.match(self.s, self.i)
                rest = self.s[name.end():name.end() + 40].lstrip() if name else ""
                if name and rest.startswith("=") and not rest.startswith("=="):
                    self.i = name.end()
                    self.take("=")
                    out[name.group()] = self.value()
                else:
                    out[index] = self.value()
                    index += 1
            self.space()
            if self.i < len(self.s) and self.s[self.i] in ",;":
                self.i += 1

    def globals(self) -> dict:
        out = {}
        while True:
            self.space()
            if self.i >= len(self.s):
                return out
            name = _NAME.match(self.s, self.i)
            if not name:
                self.fail("değişken adı bekleniyordu")
            self.i = name.end()
            self.take("=")
            out[name.group()] = self.value()


def read_saved_variables(path: str) -> dict:
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    db = LuaData(raw).globals().get("TranslateForeverDB")
    return db if isinstance(db, dict) else {}


def _word(name: str) -> re.Pattern:
    return re.compile(r"(?<![^\W_])" + re.escape(name) + r"(?![^\W_])", re.IGNORECASE)


def character_names(db: dict) -> set[str]:
    """Görev kütüphanesinde çeviren karakter olarak geçen adlar (metinde kalmış olabilir)."""
    names = set()
    quests = db.get("quests")
    for library in (quests.values() if isinstance(quests, dict) else []):
        for entry in (library.values() if isinstance(library, dict) else []):
            if not isinstance(entry, dict):
                continue
            by = entry.get("by")
            for name in [entry.get("who")] + (list(by.values()) if isinstance(by, dict) else []):
                if isinstance(name, str) and len(name) >= 2:
                    names.add(name)
    return names


def clean_text(text: str, names: set[str]) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    for name in names:
        text = re.sub(r"(?<![^\W_])" + re.escape(name) + r"(?![^\W_])", "$N", text)
    return text


def review_note(text: str, record: dict) -> str | None:
    found = []
    for label, token in (("class", "$C"), ("race", "$R")):
        word = record.get(label)
        if isinstance(word, str) and word and _word(word).search(text):
            found.append(f"'{word}' ({label}; {token} if the text addresses the player)")
    if not found:
        return None
    return ("contains the capturing character's " + " and ".join(found)
            + ": replace the word with the token or keep it, then delete this note")


def collect(dbs: list[dict], known: dict) -> tuple[dict, dict]:
    """Kayıtlardan alınacak alanlar: {görev: {alan: {text, build, review?}}} ve sayım."""
    out: dict[str, dict] = {}
    stats = {"seen": 0, "otherLocale": 0, "alreadyInDataset": 0}
    for db in dbs:
        names = character_names(db)
        texts = db.get("questTexts")
        for qid, roles in (texts.items() if isinstance(texts, dict) else []):
            try:
                qstr = str(int(qid))
            except (TypeError, ValueError):
                continue
            for field, record in (roles.items() if isinstance(roles, dict) else []):
                if field not in FIELDS or not isinstance(record, dict) or not isinstance(record.get("text"), str):
                    continue
                stats["seen"] += 1
                if record.get("locale") != "enUS":
                    stats["otherLocale"] += 1
                    continue
                if (known.get(qstr) or {}).get(field):
                    stats["alreadyInDataset"] += 1
                    continue
                text = clean_text(record["text"], names)
                if not text:
                    continue
                item = {"text": text}
                if isinstance(record.get("build"), str):
                    item["build"] = record["build"]
                note = review_note(text, record)
                if note:
                    item["review"] = note
                out.setdefault(qstr, {})[field] = item
    return out, stats


def merge(existing: dict, found: dict, replace: bool) -> tuple[dict, int, int]:
    added = kept = 0
    for qstr, fields in found.items():
        target = existing.setdefault(qstr, {})
        for field, item in fields.items():
            if field in target and not replace:
                kept += 1
                continue
            if target.get(field) != item:
                added += 1
            target[field] = item
    ordered = {q: {f: existing[q][f] for f in FIELDS if f in existing[q]}
               for q in sorted(existing, key=int) if existing[q]}
    return ordered, added, kept


def load_json(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Oyunda toplanan görev metinlerini data/quests/captures/ altına aktarır.")
    ap.add_argument("files", nargs="*", help="SavedVariables\\TranslateForever.lua dosyaları")
    ap.add_argument("--wow", help="Oyun klasörü (ör. ...\\_forever_): bütün hesapların kaydı okunur")
    ap.add_argument("--out", default=CAPTURES_PATH, help="Yazılacak dosya (varsayılan: data/quests/captures/en-US.json)")
    ap.add_argument("--replace", action="store_true", help="Dosyada bulunan alanların üzerine yaz")
    args = ap.parse_args(argv)

    paths = list(args.files)
    if args.wow:
        paths += sorted(glob.glob(os.path.join(args.wow, "WTF", "Account", "*", "SavedVariables", "TranslateForever.lua")))
    if not paths:
        ap.error("bir SavedVariables dosyası ya da --wow ile oyun klasörü verin")

    dbs = [read_saved_variables(path) for path in paths]
    known = load_json(os.path.join(QUESTS_DIR, "locales", "en-US", "quests.json"))
    index = load_json(os.path.join(QUESTS_DIR, "index.json"))
    found, stats = collect(dbs, known)
    captures, added, kept = merge(load_json(args.out), found, args.replace)

    if captures:                                     # hiç kayıt yoksa boş dosya bırakılmaz
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(captures, f, ensure_ascii=False, indent=2)
            f.write("\n")

    review = sum(1 for fields in captures.values() for item in fields.values() if "review" in item)
    unknown = sum(1 for q in captures if index and q not in index)
    total = sum(len(fields) for fields in captures.values())
    print(f"Okunan kayıt dosyası: {len(paths)}; yakalanan alan: {stats['seen']}")
    print(f"  veri setinde zaten var: {stats['alreadyInDataset']}; İngilizce olmayan istemci: {stats['otherLocale']}")
    print(f"  yeni ya da değişen: {added}; dosyada olduğu için dokunulmayan: {kept}")
    print(f"Dosyada toplam {total} alan ({len(captures)} görev).")
    if review:
        print(f"  {review} alan elle bakılmayı bekliyor (\"review\" notu): derleme bunları atlar.")
    if unknown:
        print(f"  {unknown} görev dizinde (index.json) yok: derleme bunları atlar.")
    print("Sonra: python tools/build_quest_data.py --cache-dir <önbellek>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
