"""The picture cards of the six TranslateQuest Forever pages: media/gallery/quests/<language>/NN_name.jpg.

    python tools/gallery/quest_cards.py              all six languages, five cards each
    python tools/gallery/quest_cards.py tr pl 02     only these languages, only these cards

The look is the older one, gallery_old.py's; the pictures come from quest_art.py (src/quests). Every quest text on a card is read from the
pack itself and drawn the way the game shows it: Turkish with the game font's letters, Croatian, Polish and Romanian in
the fonts that come with TranslateForever. A headline in the pack's language with the English line under it, so one
set serves both halves of a page (docs/curseforge-quests).
"""
import html
import json
import os
import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
import gallery_old as gallery
from gallery_old import ALL, DARK, HERO, NOTE, ROOT, TOP, page

sys.path.insert(0, os.path.join(ROOT, "tools"))
from quest_pack_facts import PACKS, counts, number, percent, quests, total

LEFT_NOTE = NOTE.replace("class=note", 'class=note style="left:96px;right:auto"')  # where a window fills the right corner
OUT = os.path.join(ROOT, "media", "gallery", "quests")
EN = {"tr": "Turkish", "da": "Danish", "sv": "Swedish", "hr": "Croatian", "pl": "Polish", "ro": "Romanian"}
HERO_SCENE = {"tr": "barrens", "da": "coast", "sv": "forest", "hr": "beach", "pl": "path", "ro": "durotar"}
SAME_QUEST = {"pl": 66294}  # the others use the quest of the real screenshot; its Polish text has a mistake in it
OPEN_FONT = ("hr", "pl", "ro")  # quest text in Alegreya; the others in the game's own font (here: Marcellus)
GAME_LETTERS = {"tr": str.maketrans("şŞğĞıİ", "sSgGiI")}  # what the game's quest font shows instead (Quest.lua)

# {n} the pack's quests, {all} every quest of the game, {p} per cent: each in the language's own way of writing numbers.
TEXT = {
    "tr": {
        "hero": ("WoW Forever görevleri Türkçe", "Başlık, hikâye ve hedef, görev penceresindeki parşömenin üzerinde. {n} görev, internet gerekmez."),
        "same": ("Aynı görev, kendi dilinizde", "Solda oyunun İngilizcesi, sağda paketin Türkçesi. Oyunun görev yazı tipinde olmayan ş, ğ, ı, İ harfleri s, g, i, I olarak görünür."),
        "pages": ("Kabulden teslime, her sayfa", ("Kabul ederken", "Görev sürerken", "Teslim ederken"), "adınız"),
        "start": ("Kurun, bir görev açın, okuyun", (
            ("Kurun", "CurseForge uygulaması TranslateForever’ı da kurar."),
            ("Bir görev açın", "Tek görev paketiniz buysa hiçbir ayar gerekmez."),
            ("Türkçe okuyun", "İnternet, hesap ya da masaüstü programı gerekmez."))),
        "count": ("{all} görevin {n}’sı Türkçe", ("Başlık", "Hikâye", "Hedef", "Görev sürerken", "Teslim ederken"),
                  "Pakette olmayan metin İngilizce kalır."),
    },
    "da": {
        "hero": ("WoW Forever-quests på dansk", "Titel, historie og mål står direkte på pergamentet i questvinduet. {n} quests, helt uden internet."),
        "same": ("Samme quest, på dit eget sprog", "Questdetaljerne ved siden af kortet: spillets engelske tekst til venstre, pakkens danske tekst til højre."),
        "pages": ("Alle sider, fra start til aflevering", ("Når du tager questen", "Undervejs", "Når du afleverer"), "dit navn"),
        "start": ("Installér, åbn en quest, læs", (
            ("Installér", "CurseForge-appen installerer også TranslateForever."),
            ("Åbn en quest", "Er det din eneste questpakke, behøver du ikke at indstille noget."),
            ("Læs på dansk", "Kræver hverken internet, konto eller ekstra programmer."))),
        "count": ("{n} af {all} quests på dansk", ("Titler", "Historier", "Mål", "Undervejs", "Aflevering"),
                  "En tekst, der mangler i pakken, bliver stående på engelsk."),
    },
    "sv": {
        "hero": ("WoW Forever-quests på svenska", "Titel, berättelse och mål står direkt på pergamentet i questfönstret. {n} quests, helt utan internet."),
        "same": ("Samma quest, på ditt eget språk", "Questdetaljerna bredvid kartan: spelets engelska text till vänster, paketets svenska text till höger."),
        "pages": ("Varje sida, från start till inlämning", ("När du tar questen", "Innan den är klar", "När du lämnar in"), "ditt namn"),
        "start": ("Installera, öppna en quest, läs", (
            ("Installera", "CurseForge-appen installerar även TranslateForever."),
            ("Öppna en quest", "Är det här ditt enda questpaket behöver du inte ställa in något."),
            ("Läs på svenska", "Inget internet, inget konto, inget extra program."))),
        "count": ("{n} av {all} quests på svenska", ("Titlar", "Berättelser", "Mål", "Pågående", "Inlämning"),
                  "Texter som saknas i paketet visas på engelska."),
    },
    "hr": {
        "hero": ("WoW Forever questovi na hrvatskom", "Naslov, priča i cilj ispisani su izravno na pergamentu, u prozoru questa. {n} questova, bez interneta."),
        "same": ("Isti quest, na tvom jeziku", "Detalji questa uz kartu: lijevo engleski tekst iz igre, desno hrvatski tekst iz paketa."),
        "pages": ("Svaka stranica, od prihvaćanja do predaje", ("Kad prihvaćaš quest", "Dok quest traje", "Kad ga predaješ"), "tvoje ime"),
        "start": ("Instaliraj, otvori quest, čitaj", (
            ("Instaliraj", "Aplikacija CurseForge instalira i TranslateForever."),
            ("Otvori quest", "Ako ti je ovo jedini paket questova, ne moraš ništa podešavati."),
            ("Čitaj na hrvatskom", "Bez interneta, bez registracije i bez dodatnog programa."))),
        "count": ("{n} od {all} questova na hrvatskom", ("Naslovi", "Priče", "Ciljevi", "U tijeku", "Predaja"),
                  "Tekst kojeg nema u paketu ostaje na engleskom."),
    },
    "pl": {
        "hero": ("Zadania z WoW Forever po polsku", "Tytuł, opis i cel zapisane wprost na pergaminie, w oknie zadania. {n} zadań, bez internetu."),
        "same": ("To samo zadanie w twoim języku", "Szczegóły zadania obok mapy: po lewej angielski tekst z gry, po prawej polski tekst z pakietu."),
        "pages": ("Każda strona, od przyjęcia do oddania", ("Gdy przyjmujesz zadanie", "W trakcie", "Gdy oddajesz zadanie"), "twoje imię"),
        "start": ("Zainstaluj, otwórz zadanie, czytaj", (
            ("Zainstaluj", "Aplikacja CurseForge doda też TranslateForever."),
            ("Otwórz zadanie", "Jeśli to twój jedyny pakiet zadań, nie musisz niczego ustawiać."),
            ("Czytaj po polsku", "Bez internetu, bez konta i bez dodatkowego programu."))),
        "count": ("{n} z {all} zadań po polsku", ("Tytuły", "Opisy", "Cele", "W trakcie", "Oddanie"),
                  "Tekst, którego nie ma w pakiecie, zostaje po angielsku."),
    },
    "ro": {
        "hero": ("Questurile din WoW Forever în română", "Titlul, povestea și obiectivul apar direct pe pergament, în fereastra questului. {n} de questuri, fără internet."),
        "same": ("Același quest, în limba ta", "Detaliile questului de lângă hartă: în stânga, textul englezesc din joc; în dreapta, textul în română din pachet."),
        "pages": ("Fiecare pagină, de la acceptare la predare", ("Când accepți questul", "Pe parcurs", "Când îl predai"), "numele tău"),
        "start": ("Instalează, deschide un quest, citește", (
            ("Instalează", "Aplicația CurseForge instalează și TranslateForever."),
            ("Deschide un quest", "Dacă e singurul tău pachet de questuri, nu ai nimic de setat."),
            ("Citește în română", "Fără internet, fără cont, fără alt program."))),
        "count": ("{n} din {all} de questuri în română", ("Titluri", "Povești", "Obiective", "Pe parcurs", "Predare"),
                  "Un text care lipsește din pachet rămâne în engleză."),
    },
}

CSS = """<style>
@font-face{font-family:Alegreya;src:url(../../../addon/TranslateForever/Fonts/Alegreya.ttf);font-weight:400 900}
@font-face{font-family:Metamorphous;src:url(../../../addon/TranslateForever/Fonts/Metamorphous-Regular.ttf)}
.en{color:#f4ead7;font-size:44px;line-height:1.15;margin-top:18px;text-shadow:0 2px 6px #000}
.s2{font-size:30px;line-height:1.35;margin-top:10px;color:#cdbd9f;text-shadow:0 2px 6px #000;text-wrap:pretty}
.q{color:#2a1a0c;font-family:Marcellus,serif;overflow:hidden;-webkit-text-stroke:.5px #2a1a0c}
.q.open{font-family:Alegreya,serif;font-weight:500;-webkit-text-stroke:0}
.q h3{-webkit-text-stroke:0}
.q h3{font:400 1.36em/1.12 Metamorphous,serif;color:#140b04;margin-bottom:.35em;text-wrap:balance}
.q p{margin-bottom:.8em;line-height:1.2}
.q .head{height:1.5em;display:block;margin:.2em 0 .3em -.05em}
.tag{font:600 1em/1 'Archivo Narrow',Arial,sans-serif;text-shadow:0 0 3px #000,0 1px 2px #000}
.you{color:#0d4f86;white-space:nowrap;-webkit-text-stroke:0}
.sheet{border:34px solid #0000;border-image:url(quests/sheet.png) 48 48 48 48 fill stretch;filter:drop-shadow(0 16px 30px #000c)}
</style>"""
FIT = """<script>
document.fonts.ready.then(()=>{for(const e of document.querySelectorAll('.fit')){let z=parseFloat(getComputedStyle(e).fontSize);
while((e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1)&&z>18){z-=.5;e.style.fontSize=z+'px'}}})
</script>"""


def words(code, text, you=None):
    """A pack's text as the game shows it, in paragraphs."""
    text = text.translate(GAME_LETTERS.get(code, {}))
    out = "".join("<p>%s</p>" % html.escape(p.strip(), quote=False) for p in text.split("\n\n"))
    return out.replace("$N", '<b class=you>&lt;%s&gt;</b>' % you if you else "").replace("$c", "Warrior").replace("$C", "Warrior")


def title(code, quest):
    return "<h3>%s</h3>" % html.escape(quest["title"].translate(GAME_LETTERS.get(code, {})), quote=False)


def head(native, english):
    return "<h1>%s</h1><p class=en>%s</p>" % (native, english)


def cards(code):
    t, pack, have = TEXT[code], quests(code), counts(code)
    lang, up = EN[code], code.upper()
    cls = "q open" if code in OPEN_FONT else "q"
    say = lambda s: s.format(n=number(have["quests"], code), all=number(total(), code), p=percent(have["quests"], code))
    n_en, all_en = number(have["quests"], "en"), number(total(), "en")
    logo = "../../../docs/logo/quests/translatequest-forever-%s-800.png" % code
    out = {}

    # 1: the NPC's window of a real screenshot, with the text this very quest has in the pack (its turn-in page)
    naga = pack[95776]
    out["01_hero"] = page("quests/" + HERO_SCENE[code], HERO, CSS + '''
<img class="abs logo" src=%s style="left:70px;top:8px;width:500px">
<div class=abs style="left:96px;top:512px;width:960px">%s
<p class=s style="margin-top:26px;font-size:34px">%s</p>
<p class=s2>Title, story and objective right on the parchment. %s quests, offline.</p></div>
<div class=abs style="left:1096px;top:78px;width:776px;height:1148px;background:url(quests/npc.png) 0 0/100%% 100%%;filter:drop-shadow(0 18px 40px #000c)"></div>
<div class="abs %s fit" style="left:1152px;top:280px;width:606px;height:720px;font-size:40px">%s%s</div>''' % (
        logo, head(t["hero"][0], "WoW Forever quests in " + lang), say(t["hero"][1]), n_en, cls, title(code, naga), words(code, naga["reward"])) + LEFT_NOTE + FIT)

    # 2: the quest of the repo's before-and-after screenshot; the Turkish side is that screenshot itself
    same = SAME_QUEST.get(code, 95033)
    other = pack[same]
    frame = '<div class="abs shot" style="left:%dpx;top:312px;width:768px;height:694px;background:url(quests/%s.png) 0 0/762px auto"></div>'
    tag = '<div class="abs tag" style="left:%dpx;top:343px;font-size:35px;color:%s">[' + up + ']</div>'
    if code == "tr":
        sides = frame % (96, "page_en_tr") + frame % (1056, "page_tr")
    else:
        text = ('<div class="abs %s fit" style="left:%dpx;top:428px;width:680px;height:572px;font-size:33px">%s%s'
                '<img class=head src=quests/description.png>%s</div>')
        left = frame % (96, "page_en")
        if same != 95033:
            with open(os.path.join(ROOT, "data", "quests", "locales", "en-US", "quests.json"), encoding="utf-8") as f:
                english = json.load(f)[str(same)]
            left = frame % (96, "page_blank") + text % (
                "q", 130, title("en", english), words("en", english["objective"]), words("en", english["description"]))
        sides = left + tag % (748, "#6cb9dc") + frame % (1056, "page_blank") + tag % (1708, "#ffd100") + (
            text % (cls, 1090, title(code, other), words(code, other["objective"]), words(code, other["description"])))
    sides += ('<svg class=abs style="left:894px;top:600px;filter:drop-shadow(0 4px 8px #000)" width=132 height=110 viewBox="0 0 132 110">'
              '<path d="M8 40h62V12l54 43-54 43V70H8z" fill="#ffd24a" stroke="#2a1503" stroke-width=4 stroke-linejoin=round /></svg>')
    out["02_same_quest"] = page("quests/fire", ALL, CSS + '''
<div class=abs style="left:96px;top:44px;width:1740px">%s
<p class=s2 style="color:#f4ead7">%s</p></div>%s''' % (
        head(t["same"][0], "The same quest, in your language"), t["same"][1], sides) + ("" if code == "tr" else NOTE) + FIT)

    # 3: the three pages of one quest
    horse = pack[151]
    labels = list(zip(t["pages"][1], ("Accepting", "In progress", "Turning in")))
    bodies = (title(code, horse) + words(code, horse["description"]) + words(code, horse["objective"]),
              title(code, horse) + words(code, horse["progress"], t["pages"][2]),
              title(code, horse) + words(code, horse["reward"], t["pages"][2]))
    boxes = ((96, 800, 31), (930, 432, 35), (1396, 432, 35))
    out["03_every_page"] = page("quests/barrens", ALL, CSS + '''
<div class=abs style="left:96px;top:56px;width:1740px">%s</div>''' % head(t["pages"][0], "From accepting to turning in, every page") + "".join(
        '<div class=abs style="left:%dpx;top:276px;width:%dpx"><div class=h2 style="font-size:38px">%s</div><div class="lab dim">%s</div></div>'
        '<div class="abs sheet" style="left:%dpx;top:372px;width:%dpx;height:636px"><div class="%s fit" style="height:100%%;font-size:%dpx;padding:6px 4px 0 4px">%s</div></div>'
        % (x + 8, w, a, b, x, w, cls, z, body) for (x, w, z), (a, b), body in zip(boxes, labels, bodies)) + NOTE + FIT)

    # 4: three steps
    steps_en = ("Install: the CurseForge app adds TranslateForever too.",
                "Open a quest: nothing to set if this is your only quest pack.",
                "Read it in %s: no internet, account or desktop program." % lang)
    tops = (
        '<img class=logo src=%s style="height:330px;margin-top:-8px">' % logo,
        '<div style="width:470px;height:300px;border-radius:6px 6px 0 0;background:url(quests/npc.png) 0 0/470px auto;mask-image:linear-gradient(#000 78%,#0000);position:relative">'
        '<div class="abs {}" style="left:32px;top:116px;width:370px;font-size:26px">{}{}</div></div>'.format(cls, title(code, naga), words(code, naga["reward"])),
        '<div class=sheet style="width:490px;height:300px;margin-top:4px"><div class="%s fit" style="height:100%%;font-size:29px;text-align:left">%s%s</div></div>' % (
            cls, title(code, horse), words(code, horse["progress"], t["pages"][2])))
    out["04_three_steps"] = page("quests/path", ALL, CSS + '''
<div class=abs style="left:96px;top:56px;width:1740px">%s</div>
<div class=abs style="left:96px;top:290px;width:1728px;display:grid;grid-template-columns:repeat(3,552px);gap:36px">''' % head(
        t["start"][0], "Install it, open a quest, read") + "".join(
        '<div class=plate style="height:716px;border-radius:10px;padding:26px 30px;overflow:hidden">'
        '<div style="height:318px;display:flex;justify-content:center;align-items:flex-start">%s</div>'
        '<div class=row style="gap:20px;margin-top:22px;align-items:flex-start"><div style="flex:none;width:66px;height:66px;border-radius:50%%;border:3px solid #c99a3c;color:#ffd24a;'
        'font-size:40px;display:grid;place-items:center">%d</div><div class=h2 style="padding-top:10px">%s</div></div>'
        '<p class=s style="font-size:32px;line-height:1.3;margin-top:16px">%s</p><p class=s2 style="font-size:28px">%s</p></div>' % (
            top, i + 1, a, b, e) for i, (top, (a, b), e) in enumerate(zip(tops, t["start"][1], steps_en))) + "</div>" + NOTE + FIT)

    # 5: how much of the game is in the pack
    share = 100 * have["quests"] / total()
    names_en = ("Titles", "Stories", "Objectives", "In progress", "Turning in")
    cells = zip(t["count"][1], names_en, (have[r] for r in ("title", "description", "objective", "progress", "reward")))
    out["05_how_many"] = page("quests/" + ("coast" if code != "da" else "forest"), DARK, CSS + '''
<div class=abs style="left:96px;top:56px;width:1740px">%s</div>
<div class="abs row" style="left:96px;top:330px;width:1728px;gap:44px"><div style="font-size:190px;line-height:1;color:#ffd24a;text-shadow:0 4px 0 #2a1503,0 8px 30px #000c">%s</div>
<div style="flex:1;height:56px;border-radius:28px;border:3px solid #8b6a32;background:#1b130b;overflow:hidden"><div style="width:%.2f%%;height:100%%;background:linear-gradient(#ffdf7a,#c98a22)"></div></div></div>
<div class=abs style="left:96px;top:590px;width:1728px;display:grid;grid-template-columns:repeat(5,1fr);gap:24px">%s</div>
<div class=abs style="left:96px;top:880px;width:1500px"><p class=s style="margin:0;font-size:34px">%s</p><p class=s2>A text that is not in the pack stays in English.</p></div>''' % (
        head(say(t["count"][0]), "%s of %s quests in %s" % (n_en, all_en, lang)), say("{p}"), share,
        "".join('<div class=plate style="border-radius:10px;padding:28px 12px 26px;text-align:center"><div style="font-size:70px;line-height:1;color:#fff3d6">%s</div>'
                '<div class=h2 style="font-size:36px;margin-top:20px">%s</div><div class="lab dim" style="margin-top:4px">%s</div></div>' % (
                    number(n, code), a, b) for a, b, n in cells), t["count"][2]))
    return out


def unpainted(path):
    """Edge sometimes leaves a strip of a page unpainted: an area in nothing but the page's own colour."""
    off = np.abs(np.asarray(Image.open(path).convert("RGB"), int) - (18, 13, 9)).max(axis=2)
    return any(off[y:y + 40, x:x + 320].max() <= 1 for y in range(0, 1041, 20) for x in range(0, 1601, 80))


if __name__ == "__main__":
    args = sys.argv[1:]
    langs = [a for a in args if a in PACKS] or list(PACKS)
    which = [a for a in args if a not in PACKS]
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
