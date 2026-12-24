"""The picture cards of the six TranslateQuest Forever pages: media/gallery/quests/<language>/NN_name.jpg.

    python tools/gallery/quest_cards.py              all six languages, five cards each
    python tools/gallery/quest_cards.py tr pl 02     only these languages, only these cards

The look is the one of all pages, gallery.py's; the windows come from quest_art.py (src/quests). Every quest text on a card
is read from the pack itself and drawn the way the game shows it: Danish, Swedish and Turkish in the game's own quest
fonts, Croatian, Polish and Romanian in the fonts that come with TranslateForever. A headline in the pack's language with
the English under it, so one set serves both halves of a page (docs/curseforge-quests).
"""
import html
import json
import os
import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
import gallery
import game_art
from gallery import NOTE, ROOT, SRC, card

sys.path.insert(0, os.path.join(ROOT, "tools"))
from quest_pack_facts import PACKS, counts, number, percent, quests, total

OUT = os.path.join(ROOT, "media", "gallery", "quests")
EN = {"tr": "Turkish", "da": "Danish", "sv": "Swedish", "hr": "Croatian", "pl": "Polish", "ro": "Romanian"}
HERO_SCENE = {"tr": "barrens", "da": "coast", "sv": "forest", "hr": "beach", "pl": "path", "ro": "durotar"}
SAME_QUEST = {"pl": 66294}  # the others use the quest of the real screenshot; its Polish text has a mistake in it
OPEN_FONT = ("hr", "pl", "ro")  # quest text in Alegreya, titles in Metamorphous; the others in the game's own fonts
# What the addon writes instead of letters a font does not have (Quest.lua)
GAME_LETTERS = {"tr": str.maketrans("şŞğĞıİ", "sSgGiI")}
TITLE_LETTERS = {"ro": str.maketrans("țȚ", "ţŢ")}

# {n} the pack's quests, {all} every quest of the game: each in the language's own way of writing numbers.
TEXT = {
    "tr": {
        "hero": ("WoW Forever görevleri Türkçe", "{n} görev, internet gerekmez."),
        "same": ("Aynı görev, kendi dilinizde", "Solda oyunun İngilizcesi, sağda paketin Türkçesi."),
        "pages": ("Her sayfa", "Kabulden teslime", ("Kabul ederken", "Görev sürerken", "Teslim ederken"), "adınız"),
        "start": ("Kurun, bir görev açın, okuyun", (
            ("Kurun", "CurseForge uygulaması TranslateForever’ı da kurar."),
            ("Bir görev açın", "Tek görev paketiniz buysa hiçbir ayar gerekmez."),
            ("Türkçe okuyun", "İnternet, hesap ya da masaüstü programı gerekmez."))),
        "count": ("{all} görevin {n}’sı Türkçe", ("Başlık", "Hikâye", "Hedef", "Görev sürerken", "Teslim ederken"),
                  "Pakette olmayan metin İngilizce kalır."),
    },
    "da": {
        "hero": ("WoW Forever-quests på dansk", "{n} quests, helt uden internet."),
        "same": ("Samme quest, på dit eget sprog", "Spillets engelske tekst til venstre, pakkens danske tekst til højre."),
        "pages": ("Alle sider", "Fra start til aflevering", ("Når du tager questen", "Undervejs", "Når du afleverer"), "dit navn"),
        "start": ("Installér, åbn en quest, læs", (
            ("Installér", "CurseForge-appen installerer også TranslateForever."),
            ("Åbn en quest", "Er det din eneste questpakke, behøver du ikke at indstille noget."),
            ("Læs på dansk", "Kræver hverken internet, konto eller ekstra programmer."))),
        "count": ("{n} af {all} quests på dansk", ("Titler", "Historier", "Mål", "Undervejs", "Aflevering"),
                  "En tekst, der mangler i pakken, bliver stående på engelsk."),
    },
    "sv": {
        "hero": ("WoW Forever-quests på svenska", "{n} quests, helt utan internet."),
        "same": ("Samma quest, på ditt eget språk", "Spelets engelska text till vänster, paketets svenska text till höger."),
        "pages": ("Varje sida", "Från start till inlämning", ("När du tar questen", "Innan den är klar", "När du lämnar in"), "ditt namn"),
        "start": ("Installera, öppna en quest, läs", (
            ("Installera", "CurseForge-appen installerar även TranslateForever."),
            ("Öppna en quest", "Är det här ditt enda questpaket behöver du inte ställa in något."),
            ("Läs på svenska", "Inget internet, inget konto, inget extra program."))),
        "count": ("{n} av {all} quests på svenska", ("Titlar", "Berättelser", "Mål", "Pågående", "Inlämning"),
                  "Texter som saknas i paketet visas på engelska."),
    },
    "hr": {
        "hero": ("WoW Forever questovi na hrvatskom", "{n} questova, bez interneta."),
        "same": ("Isti quest, na tvom jeziku", "Lijevo engleski tekst iz igre, desno hrvatski tekst iz paketa."),
        "pages": ("Svaka stranica", "Od prihvaćanja do predaje", ("Kad prihvaćaš quest", "Dok quest traje", "Kad ga predaješ"), "tvoje ime"),
        "start": ("Instaliraj, otvori quest, čitaj", (
            ("Instaliraj", "Aplikacija CurseForge instalira i TranslateForever."),
            ("Otvori quest", "Ako ti je ovo jedini paket questova, ne moraš ništa podešavati."),
            ("Čitaj na hrvatskom", "Bez interneta, bez registracije i bez dodatnog programa."))),
        "count": ("{n} od {all} questova na hrvatskom", ("Naslovi", "Priče", "Ciljevi", "U tijeku", "Predaja"),
                  "Tekst kojeg nema u paketu ostaje na engleskom."),
    },
    "pl": {
        "hero": ("Zadania z WoW Forever po polsku", "{n} zadań, bez internetu."),
        "same": ("To samo zadanie w twoim języku", "Po lewej angielski tekst z gry, po prawej polski tekst z pakietu."),
        "pages": ("Każda strona", "Od przyjęcia do oddania", ("Gdy przyjmujesz zadanie", "W trakcie", "Gdy oddajesz zadanie"), "twoje imię"),
        "start": ("Zainstaluj, otwórz zadanie, czytaj", (
            ("Zainstaluj", "Aplikacja CurseForge doda też TranslateForever."),
            ("Otwórz zadanie", "Jeśli to twój jedyny pakiet zadań, nie musisz niczego ustawiać."),
            ("Czytaj po polsku", "Bez internetu, bez konta i bez dodatkowego programu."))),
        "count": ("{n} z {all} zadań po polsku", ("Tytuły", "Opisy", "Cele", "W trakcie", "Oddanie"),
                  "Tekst, którego nie ma w pakiecie, zostaje po angielsku."),
    },
    "ro": {
        "hero": ("Questurile din WoW Forever în română", "{n} de questuri, fără internet."),
        "same": ("Același quest, în limba ta", "În stânga, textul englezesc din joc; în dreapta, textul în română din pachet."),
        "pages": ("Fiecare pagină", "De la acceptare la predare", ("Când accepți questul", "Pe parcurs", "Când îl predai"), "numele tău"),
        "start": ("Instalează, deschide un quest, citește", (
            ("Instalează", "Aplicația CurseForge instalează și TranslateForever."),
            ("Deschide un quest", "Dacă e singurul tău pachet de questuri, nu ai nimic de setat."),
            ("Citește în română", "Fără internet, fără cont, fără alt program."))),
        "count": ("{n} din {all} de questuri în română", ("Titluri", "Povești", "Obiective", "Pe parcurs", "Predare"),
                  "Un text care lipsește din pachet rămâne în engleză."),
    },
}

STYLE = """<style>
@font-face{font-family:Alegreya;src:url(../../../addon/TranslateForever/Fonts/Alegreya.ttf);font-weight:400 900}
@font-face{font-family:Metamorphous;src:url(../../../addon/TranslateForever/Fonts/Metamorphous-Regular.ttf)}
@font-face{font-family:Morpheus;src:url(_morpheus.ttf)}
.top .small{margin-top:4px;font-size:22px}
.ro{font-family:'Arial Narrow',sans-serif}
.q{color:#2a1a0c;font:21px/1.2 Name,serif;overflow:hidden}
.q h3{font:400 1.36em/1.1 Morpheus,serif;color:#140b04;margin-bottom:.3em;text-wrap:balance}
.q.open{font-family:Alegreya,serif;font-weight:500;font-size:23px;line-height:1.14}
.q.open h3{font-family:Metamorphous,serif;font-size:1.16em}
.q p{margin-bottom:.7em}
.q .head{height:1.5em;display:block;margin:.1em 0 .25em -.05em}
.you{color:#0d4f86;white-space:nowrap}
.sheet{border:19px solid #0000;border-image:url(quests/sheet.png) 48 fill stretch;filter:drop-shadow(0 8px 14px #000b)}
.more{mask-image:linear-gradient(#000 72%,#0000 98%)}
.head2{font:400 27px/1.1 Marcellus,serif;color:#f0c479;text-shadow:0 2px 4px #000;white-space:nowrap}
</style>"""


def words(code, text, you=None):
    """A pack's text as the game shows it, in paragraphs."""
    text = text.translate(GAME_LETTERS.get(code, {}))
    out = "".join("<p>%s</p>" % html.escape(p.strip(), quote=False) for p in text.split("\n\n"))
    return out.replace("$N", "<span class=you>&lt;%s&gt;</span>" % you.translate(GAME_LETTERS.get(code, {})) if you else "").replace("$c", "Warrior").replace("$C", "Warrior")


def title(code, quest):
    letters = GAME_LETTERS.get(code) or TITLE_LETTERS.get(code, {})
    return "<h3>%s</h3>" % html.escape(quest["title"].translate(letters), quote=False)


def cards(code):
    t, pack, have = TEXT[code], quests(code), counts(code)
    lang = EN[code]
    cls = "q open" if code in OPEN_FONT else "q"
    say = lambda s: s.format(n=number(have["quests"], code), all=number(total(), code))
    n_en, all_en = number(have["quests"], "en"), number(total(), "en")
    out = {}

    def make(*args, **kw):
        c = card(*args, **kw)
        return c.replace('<div class="card', '<div lang=%s class="ro card' % code, 1) if code == "ro" else c.replace("<div class", "<div lang=%s class" % code, 1)

    # 1: the NPC's window of a real screenshot, with the text this very quest has in the pack (its turn-in page)
    naga = pack[95776]
    logo = ('<img src=../../../docs/logo/quests/translatequest-forever-%s-800.png style="display:block;width:250px;height:250px;margin:-34px 0 -4px 36px;mix-blend-mode:screen;'
            'mask-image:linear-gradient(90deg,#0000 2%%,#000 14%%,#000 86%%,#0000 98%%),linear-gradient(#0000 2%%,#000 10%%,#000 93%%,#0000);mask-composite:intersect">' % code)
    out["01_hero"] = make(t["hero"][0], say(t["hero"][1]), "WoW Forever quests in %s, offline." % lang, scene="quests/%s.jpg" % HERO_SCENE[code], light=.85, note=NOTE,
        art=STYLE + '<div class=abs style="inset:9px;overflow:hidden"><div class=abs style="left:545px;top:34px;width:460px;height:681px;background:url(quests/npc.png) 0 0/100%% 100%%;filter:drop-shadow(0 10px 20px #000c)"></div>'
        '<div class="abs %s" style="left:580px;top:158px;width:356px;height:370px;font-size:%dpx">%s%s</div></div>' % (cls, 27 if code in OPEN_FONT else 25, title(code, naga), words(code, naga["reward"]))
        ).replace("<h1>", logo + '<h1 style="font-size:%dpx">' % (35 if code == "hr" else 40)).replace("<div class=note>", '<div class=note style="right:auto;left:46px">')

    # 2: the quest of the repo's before-and-after screenshot; the Turkish side is that screenshot itself. Both fade out below:
    # the page goes on in the game
    same = SAME_QUEST.get(code, 95033)
    other, wide = pack[same], 480
    page = ('<div class="abs shot" style="left:%dpx;top:198px;width:%dpx;height:316px;background:url(quests/page_blank.png) 0 0/%dpx auto padding-box no-repeat">'
            '<div class="abs more" style="inset:0;background:url(quests/%s.png) 0 0/%dpx auto no-repeat"></div>%s%s</div>')
    tag = '<div class=abs style="right:18px;top:17px;font-size:22px;line-height:1;color:%s;text-shadow:0 0 3px #000,0 1px 2px #000">[' + code.upper() + ']</div>'
    text = '<div class="abs %s more" style="left:20px;top:72px;width:414px;height:212px;font-size:%dpx">%s%s<img class=head src=quests/description.png>%s</div>'
    side = lambda x, name, tag="", text="": page % (x, wide, wide - 32, name, wide - 32, tag, text)
    if code == "tr":
        sides = side(62, "page_en_tr") + side(578, "page_tr")
    else:
        if same == 95033:
            left = side(62, "page_en", tag % "#6cb9dc")
        else:
            with open(os.path.join(ROOT, "data", "quests", "locales", "en-US", "quests.json"), encoding="utf-8") as f:
                english = json.load(f)[str(same)]
            left = side(62, "page_blank", tag % "#6cb9dc", text % ("q", 19, title("en", english), words("en", english["objective"]), words("en", english["description"])))
        sides = left + side(578, "page_blank", tag % "#ffd100", text % (cls, 21 if code in OPEN_FONT else 19, title(code, other), words(code, other["objective"]), words(code, other["description"])))
    out["02_same_quest"] = make(t["same"][0], t["same"][1], "The same quest, in your language", kind="top", scene="quests/fire.jpg", art=STYLE + sides, note="" if code == "tr" else NOTE
        ).replace("<div class=note>", '<div class=note style="bottom:22px">')

    # 3: the three pages of one quest
    horse = pack[151]
    _, _, labels, you = t["pages"]
    bodies = (words(code, horse["description"]), words(code, horse["progress"], you), words(code, horse["reward"], you))
    out["03_every_page"] = make(t["pages"][0], t["pages"][1], "Every page, from accepting to turning in", kind="top", scene="quests/barrens.jpg", note=NOTE, art=STYLE + "".join(
        '<div class="abs head2" style="left:%dpx;top:208px;width:%dpx;text-align:center;font-size:25px">%s</div><div class="abs sheet" style="left:%dpx;top:242px;width:%dpx;height:264px"><div class="%s%s" style="height:100%%">%s%s</div></div>'
        % (x, w, label, x, w, cls, " more" if i == 0 else "", title(code, horse), body) for i, (x, w, label, body) in enumerate(zip((58, 440, 756), (366, 300, 306), labels, bodies))))

    # 4: three steps
    tops = ('<img src=pack_%s.png style="width:122px;height:122px;border-radius:6px;flex:none">' % code,
            '<div style="flex:none;width:122px;height:122px;background:url(quests/npc.png) 7px 5px/600px auto no-repeat"></div>',
            '<div style="flex:none;width:122px;height:122px;overflow:hidden;background:url(quests/sheet.png) 0 0/122px 122px"><div class="%s" style="padding:20px 6px 0 12px;font-size:13.5px"><h3 style="margin:0">%s</h3></div></div>'
            % (cls, title(code, horse)[4:-5]))
    out["04_three_steps"] = make(t["start"][0], "Install it, open a quest, read", scene="quests/path.jpg", light=.6, note=NOTE, art=STYLE + "".join(
        '<div class="plate row" style="position:absolute;left:462px;top:%dpx;width:588px;height:142px;padding:10px 18px 10px 12px;gap:20px">%s<div><div class=head2 style="font-size:31px">%d. %s</div>'
        '<div class=lab style="font-size:25px;margin-top:7px;text-wrap:pretty">%s</div></div></div>' % (44 + 160 * i, top, i + 1, a, b) for i, (top, (a, b)) in enumerate(zip(tops, t["start"][1])))
        ).replace("<h1>", '<h1 style="font-size:%dpx">' % (50 if code in ("ro", "pl") else 54)).replace("<div class=note>", '<div class=note style="right:auto;left:62px">')

    # 5: how much of the game is in the pack
    names_en = ("Titles", "Stories", "Objectives", "In progress", "Turning in")
    rows = zip(t["count"][1], names_en, (have[r] for r in ("title", "description", "objective", "progress", "reward")))
    out["05_how_many"] = make(say(t["count"][0]), t["count"][2], "%s of %s quests in %s. A missing text stays in English." % (n_en, all_en, lang), scene="quests/%s.jpg" % ("coast" if code != "da" else "forest"), light=.55,
        art=STYLE + '<div class="abs head2" style="left:470px;top:34px;width:580px;text-align:center;font-size:112px;line-height:1.1">%s</div>' % percent(have["quests"], code) + "".join(
            '<div class="plate row" style="position:absolute;left:470px;top:%dpx;width:572px;height:56px;padding:0 22px;justify-content:space-between"><span><span class=head2>%s</span><span class=lab style="font-size:21px;color:#d9b584;margin-left:12px">%s</span></span>'
            '<span style="font-size:32px;text-shadow:0 2px 4px #000">%s</span></div>' % (166 + 68 * i, a, b, number(n, code)) for i, (a, b, n) in enumerate(rows))
        ).replace("<h1>", '<h1 style="font-size:48px">')
    return out


def unpainted(path):
    """Edge sometimes leaves a strip of a page unpainted: an area in nothing but the page's own colour."""
    off = np.abs(np.asarray(Image.open(path).convert("RGB"), int) - (11, 10, 10)).max(axis=2)
    return any(off[y:y + 40, x:x + 320].max() <= 1 for y in range(0, 1081, 20) for x in range(0, 1921, 80))


if __name__ == "__main__":
    args = sys.argv[1:]
    langs = [a for a in args if a in PACKS] or list(PACKS)
    which = [a for a in args if a not in PACKS]
    font = os.path.join(SRC, "_morpheus.ttf")  # the game's font for quest titles: only lent, like the others (game_art.py)
    if not os.path.exists(font):
        with open(font, "wb") as f:
            f.write(game_art.Casc("wowf").get("Fonts\\MORPHEUS.TTF"))
    for c in langs:
        gallery.OUT = os.path.join(OUT, c)
        print("==", c)
        deck = cards(c)
        todo = [n for n in deck if not which or any(n.startswith(w) for w in which)]
        for _ in range(4):
            sys.argv = [sys.argv[0]] + todo
            gallery.render(deck)
            todo = [n for n in todo if unpainted(os.path.join(gallery.OUT, n + ".jpg"))]
            if not todo:
                break
            print("again:", *todo)
        else:
            sys.exit("Edge did not paint all of " + ", ".join(todo))
