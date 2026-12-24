"""TranslateForever's picture cards (CurseForge page and gallery): 1120x560, five of them moving. See gallery.py.

Windows are crops of the user's own screenshots; src/ keeps them. What a screenshot cannot show (a chat line being
clicked, the wheel turning) is drawn with the game's own pictures and fonts (game_art.py) and the addon's icons, in the
colours and measures of Core.lua, UI.lua and app/theme.py, and the card says so. All names in the chat lines are invented.
The quest pack pages have cards of their own: quest_cards.py, still in the older look (gallery_old.py).
"""
import html
import json
import math
import os
import sys

sys.dont_write_bytecode = True
from PIL import Image

import game_art
from gallery import NOTE, ROOT, SHOTS, SRC, Film, card, mouse, part, path, render, scene

ICONS = os.path.join(ROOT, "addon", "TranslateForever", "Icons")


def once(name, make):
    """src/<name>.png, made only when it is not there yet"""
    to = os.path.join(SRC, name + ".png")
    if not os.path.exists(to):
        make().save(to)


# ---- pictures ------------------------------------------------------------------------------------------------------
# These older crops are only in src/ by now, their screenshots are gone: bridge_main, dict_clean, langs_menu, opt_chat
scene("121526_134310", (480, 60, 1560, 667), "bg_forest")
scene("120826_195319", (90, 40, 1180, 653), "bg_beach")
scene("120626_120453", (300, 60, 1480, 723), "bg_path")
scene("120626_121953", (440, 40, 1250, 496), "bg_camp")


def world(stamp, y, name):
    """A scene with the character at CX in the card, as on the other addons' cards"""
    to = os.path.join(SRC, name + ".jpg")
    if os.path.exists(SHOTS % stamp) and not os.path.exists(to):
        Image.open(SHOTS % stamp).convert("RGB").crop((688, y, 1193, y + 370)).resize((1515, 1110), Image.LANCZOS).save(to, quality=90, optimize=True)


CX = 770
world("122326_222812", 345, "barrens")


def bridge():
    """The desktop program's window without two lines of its log (one of them in Turkish)"""
    im = Image.open(os.path.join(SRC, "bridge_main.png")).convert("RGB")
    out, y = Image.new("RGB", (im.width, im.height - 42)), 0
    for a, b in ((0, 40), (48, 113), (147, im.height)):
        out.paste(im.crop((0, a, im.width, b)), (0, y))
        y += b - a
    return out


def languages():
    """The list of languages without what shines through its dark ground"""
    im = Image.open(os.path.join(SRC, "langs_menu.png")).convert("RGB")
    light = im.convert("L").point(lambda v: max(0, min(255, (v - 36) * 5)))
    return Image.composite(im, Image.new("RGB", im.size, (12, 11, 12)), light)


once("bridge_card", bridge)
once("langs_card", languages)
once("opt_card", lambda: Image.open(os.path.join(SRC, "opt_chat.png")).convert("RGB").crop((16, 4, 678, 454)))
once("dict_card", lambda: Image.open(os.path.join(SRC, "dict_clean.png")).convert("RGB").crop((0, 0, 492, 382)))
for n in ("translate", "desktop", "quick"):
    once("tf_" + n, lambda: Image.open(os.path.join(ICONS, n + ".tga")).convert("RGBA").resize((192, 192), Image.LANCZOS))

CASC = ATLAS = None


def game():
    global CASC, ATLAS
    if not CASC:
        CASC = game_art.Casc("wowf")
        ATLAS = game_art.atlases(CASC)
    return CASC


def atlas(name):
    c = game()
    f, *box = ATLAS[name]
    return game_art.picture(c.get(f)).crop(box)


def bubble():
    """The game's chat bubble, its nine pieces as one picture for border-image"""
    out = Image.new("RGBA", (96, 96))
    for piece, at in (("chatbubble-nineslice-cornertopleft", (0, 0)), ("_chatbubble-nineslice-edgetop", (32, 0)), ("chatbubble-nineslice-cornertopright", (64, 0)),
                      ("!chatbubble-nineslice-edgeleft", (0, 32)), ("chatbubble-nineslice-center", (32, 32)), ("!chatbubble-nineslice-edgeright", (64, 32)),
                      ("chatbubble-nineslice-cornerbottomleft", (0, 64)), ("_chatbubble-nineslice-edgebottom", (32, 64)), ("chatbubble-nineslice-cornerbottomright", (64, 64))):
        out.paste(atlas(piece), at)
    return out


def edit_box():
    """The frame of the game's chat edit box, its three pieces side by side"""
    out = Image.new("RGBA", (96, 32))
    for k, n in enumerate(("Left2", "Mid2", "Right2")):
        out.paste(game_art.picture(game().get("Interface\\ChatFrame\\UI-ChatInputBorder-%s.blp" % n)), (32 * k, 0))
    return out


once("ui_bubble", bubble)
once("ui_tail", lambda: atlas("chatbubble-tail"))
once("ui_edit", edit_box)
once("ui_key", lambda: atlas("housing-hotkey-icon-key-9slice"))
once("wheel_bg", lambda: atlas("gamepad-radial-menu-wheelbg"))
once("wheel_on", lambda: atlas("gamepad-radial-menu-selected"))
once("wheel_ring", lambda: atlas("talents-node-circle-gray"))
once("wheel_ring_on", lambda: atlas("talents-node-circle-yellow"))
once("wheel_x", lambda: atlas("radial_wheel_icon_close-2x"))
# The eight ready messages every player starts with (Core.lua): label, text, icon
REPLIES = [("Hello", "Hello!", "Spell_Holy_WordFortitude"), ("Ready", "Ready!", "Ability_Warrior_BattleShout"), ("One sec", "One sec, brb", "INV_Misc_PocketWatch_01"),
           ("Wait for mana", "Wait for mana please", "INV_Drink_07"), ("Summon please", "Summon please", "Spell_Shadow_Twilight"), ("Thanks", "Thanks!", "INV_Misc_Gift_01"),
           ("Sorry", "My bad, sorry", "Ability_Rogue_FeignDeath"), ("GG", "Thanks, GG!", "Spell_Holy_GreaterBlessingofKings")]
for n, (_, _, icon) in enumerate(REPLIES):
    once("reply%d" % n, lambda: game_art.picture(game().get("Interface\\Icons\\%s.blp" % icon)).convert("RGB").crop((5, 5, 59, 59)))


# ---- parts ---------------------------------------------------------------------------------------------------------
STYLE = """<style>
@font-face{font-family:Alegreya;src:url(../../../addon/TranslateForever/Fonts/Alegreya.ttf);font-weight:400 900}
@font-face{font-family:Metamorphous;src:url(../../../addon/TranslateForever/Fonts/Metamorphous-Regular.ttf)}
.chat{position:absolute;background:linear-gradient(90deg,#000b,#0009);padding:12px 16px;font-size:26px;line-height:1.22;text-shadow:2px 2px 0 #000;color:#fff}
.chat p{padding-left:22px;text-indent:-22px;margin-bottom:5px}
.party{color:#aaaaff}.say{color:#fff}.by{color:#ffd100}.tag{color:#5fb4d6}
.edit{position:absolute;height:52px;border:solid #0000;border-width:0 24px;border-image:url(ui_edit.png) 0 32 fill stretch;font-size:26px;line-height:52px;white-space:nowrap;text-shadow:2px 2px 0 #000}
.bub{position:absolute;transform:translate(-50%,-100%);border:26px solid #0000;border-image:url(ui_bubble.png) 32 fill stretch;font-size:30px;line-height:1.2;color:#fff;white-space:nowrap;text-shadow:1px 1px 0 #000}
.bub b{font-weight:400;display:block;margin:-6px 2px}
.bub img{position:absolute;left:50%;bottom:-57px;width:44px;height:44px;margin-left:-22px}
.key{display:inline-block;border:10px solid #0000;border-image:url(ui_key.png) 12 fill stretch;font-size:24px;line-height:1.1;padding:2px 9px;margin:0 3px;color:#fff;text-shadow:1px 1px 0 #000}
.key.down{filter:brightness(1.7) sepia(.6) saturate(2);transform:translateY(2px)}
.sheet{border:19px solid #0000;border-image:url(quests/sheet.png) 48 fill stretch;filter:drop-shadow(0 8px 14px #000b);color:#2a1a0c;font:500 22px/1.18 Alegreya,serif}
.sheet h3{font:400 25px/1.12 Metamorphous,serif;color:#140b04;margin-bottom:9px}
.app{background:#0e0c0a;border:1px solid #7a6a45;color:#f1e7d0;font-family:'Segoe UI',sans-serif;box-shadow:0 0 0 2px #0008}
.app .bar{display:flex;justify-content:space-between;align-items:center;background:#1d1712;color:#ffd100;font:bold 19px Georgia,serif;padding:5px 6px 5px 14px}
.app .bar i{font:bold 17px 'Segoe UI';background:#7a1010;padding:3px 13px}
.app .btn{display:inline-block;border:1px solid #7a6a45;background:#1d1712;color:#ffd100;font:bold 18px 'Segoe UI';padding:6px 22px;margin-left:8px}
.app .btn.go{background:#7a1010}.app .btn.on{background:#b32a2a}
</style>"""


def img(name, x, y, w, h, style=""):
    return '<img class=abs src=%s.png style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;%s">' % (name, x, y, w, h, style)


def line(by, text, tag="", kind="party", glow=False):
    """A chat line as the game writes it, with the addon's language tag behind it"""
    who = "%s says: " % by if kind == "say" else "[Party] [%s]: " % by
    if tag:
        tag = ' <span class=tag%s>[%s]</span>' % (' style="color:#fff"' if glow else "", tag)
    return "<p class=%s>%s%s%s</p>" % (kind, who, text, tag)


def answer(by, text, alpha=1.0):
    """The translation as ShowResult in Core.lua writes it"""
    return '<p style="opacity:%.2f"><span class=tag>[EN]</span> <span class=by>%s:</span> %s</p>' % (alpha, by, text)


def three(x, y, z=40, lit=False):
    """The three icons beside the chat tabs"""
    return "".join(img("tf_" + n, x + k * (z + 10), y, z, z, "" if lit or n != "translate" else "filter:brightness(.8)") for k, n in enumerate(("translate", "desktop", "quick")))


def says(text, x, y, alpha=1.0):
    return '<div class=bub style="left:%dpx;top:%dpx;opacity:%.2f"><b>%s</b><img src=ui_tail.png></div>' % (x, y, alpha, text) if alpha > 0 else ""


def keys(names, down=False):
    return "+".join("<span class='key%s'>%s</span>" % (" down" if down else "", k) for k in names)


def fades(t, a, b, end):
    """Comes at a, starts to go at b, is gone at end"""
    return part(t, a, a + .25) * (1 - part(t, b, end))


def quest(name, x, y, w, h, style=""):
    """A quest page of the real before-and-after screenshot, down to height h"""
    return '<div class="abs shot" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:url(quests/%s.png) 0 0/%dpx auto padding-box no-repeat;%s"></div>' % (x, y, w, h, name, w - 32, style)


C = {}

# ---- cards -------------------------------------------------------------------------------------------------------
LOGO = '<img src=../../../docs/logo/translateforever-logo-800.png style="display:block;width:300px;height:300px;margin:-40px 0 -6px 14px;mix-blend-mode:screen;mask-image:linear-gradient(90deg,#0000 2%,#000 14%,#000 86%,#0000 98%),linear-gradient(#0000 2%,#000 10%,#000 93%,#0000);mask-composite:intersect">'
C["01_hero"] = card("Chat and quests<br>in your language", "35 languages. In the game, right where you read.", scene="bg_beach.jpg", light=.8, note=NOTE,
    art=STYLE + quest("page_en_tr", 470, 36, 370, 270) + quest("page_tr", 680, 76, 370, 262)
    + '<div class=chat style="left:470px;top:352px;width:580px;height:150px;font-size:25px;background:#000c">' + line("Marwen", "Wartet kurz, ich brauche Mana", "EN")
    + answer("Marwen", "Wait a moment, I need mana") + line("Tilda", "&iquest;Alguien tiene agua?", "EN") + answer("Tilda", "Does anyone have water?") + "</div>",
    ).replace("<h1>", LOGO + '<h1 style="font-size:43px">')

PARTS = [("The addon", "From CurseForge. Works on its own.", ("Quests, with a free quest pack", "Common chat phrases", "The message wheel")),
         ("The desktop program", "Free for Windows, from GitHub.", ("Every chat line, both ways", "Every quest, in 35 languages", "Text anywhere in Windows"))]
C["00_setup"] = card("Two parts, both free", "Start with the addon. Add the program for full chat translation.", kind="top", scene="bg_path.jpg",
    art=STYLE + '<div class="abs row" style="left:62px;top:186px;width:988px;gap:64px">' + "".join(
        '<div class=plate style="flex:1;padding:16px 24px 14px"><div class="gold name" style="font-size:29px">%s</div><div class=lab style="font-size:22px;color:#d9b584;margin:3px 0 9px">%s</div>%s</div>'
        % (a, b, "".join('<div class=lab style="font-size:25px;line-height:1.4">%s</div>' % x for x in c)) for a, b, c in PARTS)
    + '</div><div class="abs gold" style="left:530px;top:246px;width:60px;text-align:center;font:400 70px/1 Marcellus,serif;text-shadow:0 3px 4px #000">+</div>'
    + '<div class="abs row" style="left:62px;top:422px;width:996px;justify-content:space-between">' + "".join(
        '<div class=row style="gap:12px"><span class=gold style="font:400 50px/1 Marcellus,serif">%d</span><span class=lab style="font-size:23px">%s</span></div>' % (i + 1, s)
        for i, s in enumerate(("Run the setup, keep<br>the program open", "Play in a window or in<br>Fullscreen (Windowed)", 'Type <span class=gold>/tf test</span>:<br>&ldquo;The connection works.&rdquo;'))) + "</div>")


def read(t):
    """A click on [EN] behind a German line: its translation comes in as the newest line, and the others move up"""
    k, a = part(t, 2.1, 2.3) * (1 - part(t, 6.7, 6.95)), part(t, 2.2, 2.45) * (1 - part(t, 6.6, 6.8))
    mx, my = path(t, [(0, 990, 200), (.6, 990, 200), (1.5, 597, 450), (2.3, 597, 450), (3.2, 990, 200), (7, 990, 200)])
    x = three(464, 66, 44) + '<div class=chat style="left:464px;top:120px;width:586px;height:372px;font-size:30px;display:flex;flex-direction:column;justify-content:flex-end;overflow:hidden">'
    x += line("Oswin", "Alle bereit?", "EN") + line("Tilda", "Ja, los geht's!", "EN") + line("Marwen", "Wartet kurz, ich brauche noch Mana", "EN", glow=1.4 < t < 2.2)
    x += '<div style="height:%.1fpx;flex:none;overflow:hidden">%s</div></div>' % (78 * k, answer("Marwen", "Wait a moment, I still need mana", a))
    return card("Click to read it", "Every chat line gets a small tag. One click, and you read it in your language.", "The tag shows your own language: EN, DE, FR, TR and 31 more.",
                scene="bg_forest.jpg", light=.75, art=STYLE + x + mouse(mx, my, 54), note=NOTE)


C["02_chat"] = Film(read, 7, 4, fps=10, colours=160)

TYPED, SENT = "Want to group up?", "Wollen wir eine Gruppe machen?"


def reply(t):
    """Typed in English, Shift+Enter, said in German"""
    n = int(len(TYPED) * max(0, min(1, (t - .6) / 1.6)))
    press, a = 2.7 < t < 3.05, fades(t, 3.7, 7.0, 7.4)
    x = ""
    if t < 3.05 or t > 7.4:
        typed = TYPED[:n] if t < 7.4 else ""
        x += '<div class=edit style="left:470px;top:436px;width:580px">Say: %s%s</div>' % (typed, "|" if t < 2.6 and int(t * 2.5) % 2 == 0 else "")
    x += says(SENT, CX + 15, 236, a)
    if a > 0:
        x += '<div class=chat style="left:470px;top:436px;width:580px;height:54px;padding:10px 16px;opacity:%.2f">%s</div>' % (a, line("Tilda", SENT, kind="say"))
    x += '<div class=abs style="left:%dpx;top:380px;width:260px;text-align:right;opacity:%.2f">%s</div>' % (CX + 20, part(t, 2.2, 2.4) * (1 - part(t, 3.2, 3.5)), keys(("Shift", "Enter"), press))
    return card("Write as you speak", "Type in your language and press Shift+Enter.", "It goes out in your group's language, to the same channel. Plain Enter sends it as you typed it.",
                scene="barrens.jpg", light=1.25, art=STYLE + x, note=NOTE)


C["11_reply"] = Film(reply, 7.8, 5, fps=10, colours=160)


def parchment(t):
    """A click on the blue [TR]: the same page in Turkish; one more, and the English is back"""
    k = part(t, 1.75, 1.95) * (1 - part(t, 5.55, 5.75))
    mx, my = path(t, [(0, 985, 430), (.5, 985, 430), (1.4, 965, 70), (2.1, 965, 70), (2.9, 1000, 420), (4.5, 1000, 420), (5.3, 965, 70), (5.9, 965, 70), (6.8, 985, 430)])
    x = quest("page_en_tr", 500, 26, 530, 490) + quest("page_tr", 500, 26, 530, 490, "opacity:%.2f" % k)
    return card("Quests on the parchment", "One click on the blue tag, and the quest is in your language.", "Quests from your pack open that way by themselves. Click again for the English.",
                scene="bg_camp.jpg", light=.7, art=STYLE + x + mouse(mx, my, 54), note=NOTE)


C["03_quests"] = Film(parchment, 7, 3.2, fps=10, colours=160)

PACKS = [("tr", "Turkish", "6,886", "99.8%"), ("da", "Danish", "6,855", "99.4%"), ("sv", "Swedish", "6,855", "99.4%"), ("hr", "Croatian", "6,855", "99.4%"), ("ro", "Romanian", "6,853", "99.3%"), ("pl", "Polish", "6,845", "99.2%")]
C["04_quest_packs"] = card("Six free quest packs", "Over 99% of the quests of WoW Forever, without the desktop program.", kind="top", scene="bg_path.jpg",
    art='<div class=abs style="left:78px;top:196px;width:964px;display:grid;grid-template-columns:repeat(3,300px);gap:18px 32px">' + "".join(
        '<div class="plate row" style="padding:9px 12px;gap:16px"><img src=pack_%s.png style="width:116px;height:116px;border-radius:6px"><div><div class="gold name" style="font-size:27px">%s</div>'
        '<div class=lab style="font-size:24px;margin-top:5px;white-space:nowrap">%s quests<br><span style="color:#d9b584">%s</span></div></div></div>' % p for p in PACKS) + "</div>")

with open(os.path.join(SRC, "letters.json"), encoding="utf-8") as f:  # quest 151 of the three packs, as it stands there
    LETTERS = json.load(f)
C["13_letters"] = card("Every letter in its place", "Polish, Croatian and Romanian quests come in a font that has all their letters.", kind="top", note=NOTE, scene="bg_camp.jpg",
    art=STYLE + '<div class=abs style="left:62px;top:206px;width:996px;display:flex;justify-content:space-between">' + "".join(
        '<div class=sheet style="width:320px;height:290px;font-size:23px"><h3>%s</h3>%s<br><br>%s</div>' % tuple(html.escape(LETTERS[c][k]) for k in ("title", "objective", "progress"))
        for c in ("pl", "hr", "ro")) + "</div>")

WX, WY, WS = 770, 296, 440 / 540.0  # the middle of the wheel, and how big it is against the game's


def wheel_at(aimed, alpha):
    """The addon's wheel (UI.lua): the game's own wheel, eight messages 150 from its middle, the aimed one bigger"""
    if alpha <= 0:
        return ""
    s = lambda v: v * WS
    x = '<div class=abs style="inset:9px;background:#0006;mask-image:linear-gradient(90deg,#0000 36%,#000 50%)"></div>'  # (the game goes a little darker behind it)
    x += img("wheel_bg", WX - s(270), WY - s(270), s(540), s(541))
    for i, (label, text, _) in enumerate(REPLIES):
        a, on = -math.pi / 2 + i * math.pi / 4, i == aimed
        cx, cy, z = WX + s(150) * math.cos(a), WY + s(150) * math.sin(a), s(44 * (1.18 if on else 1))
        if on:
            x += img("wheel_on", cx - s(84.5), cy - s(82.5), s(169), s(165), "transform:rotate(%ddeg)" % (180 + i * 45))
    for i, (label, text, _) in enumerate(REPLIES):
        a, on = -math.pi / 2 + i * math.pi / 4, i == aimed
        cx, cy, z = WX + s(150) * math.cos(a), WY + s(150) * math.sin(a), s(44 * (1.18 if on else 1))
        x += img("reply%d" % i, cx - z / 2, cy - z / 2, z, z, "border-radius:50%")
        r = z * 1.13
        x += img("wheel_ring_on" if on else "wheel_ring", cx - r / 2, cy - r / 2, r, r, "" if on else "filter:sepia(.6)")
        x += '<div class=abs style="left:%.1fpx;top:%.1fpx;width:120px;text-align:center;font-size:15px;color:%s;text-shadow:0 0 3px #000,1px 1px 0 #000">%s</div>' % (cx - 60, cy + s(28), "#ffd100" if on else "#fff", label)
    if aimed is None:
        x += img("wheel_x", WX - 14, WY - 14, 28, 28)
    else:
        x += '<div class=abs style="left:%dpx;top:%dpx;width:110px;text-align:center;font-size:17px;line-height:1.15;text-shadow:0 0 3px #000,1px 1px 0 #000"><span style="color:#ffd100">%s</span><br><span style="color:#7fe07f">%s</span></div>' % (WX - 55, WY - 28, REPLIES[aimed][0], REPLIES[aimed][1])
    return '<div class=abs style="inset:0;opacity:%.2f">%s</div>' % (alpha, x)


def wheel(t):
    """Hold the key, flick to a message, let go: it is said"""
    x0, y0 = WX, WY  # (the wheel opens where the pointer is)
    mx, my = path(t, [(0, x0, y0), (1.7, x0, y0), (2.5, x0 + 6, y0 + 166), (4.4, x0 + 6, y0 + 166), (6.4, x0, y0)])
    far = math.hypot(mx - WX, my - WY) > 50 * WS
    up = part(t, .8, .95) * (1 - part(t, 3.6, 3.7))
    down = .7 < t < 3.55
    x = wheel_at(4 if far else None, up)
    x += says(REPLIES[4][1], CX + 15, 236, fades(t, 3.85, 6.0, 6.4))
    step = "1. Hold your key" if t < 1.7 else "2. Flick to a message" if t < 3.2 else "3. Let go"
    x += '<div class="abs row" style="left:62px;top:434px;gap:12px"><span class="key%s">C</span><span class=lab style="font-size:28px;text-shadow:none">%s</span></div>' % (" down" if down else "", step if t < 5 else "Said!")
    return card("Say it in one flick", "Ready messages on a wheel, for when there is no time to type.", "Eight of your own, with the icons you like.",
                scene="barrens.jpg", light=1.25, art=STYLE + x + mouse(mx, my, 50), note=NOTE).replace('<div class=text>', '<div class=text style="bottom:70px">')


C["05_wheel"] = Film(wheel, 6.8, 2.8, fps=10, colours=160)

C["12_buttons"] = card("Three small icons", "They sit beside your chat tabs, out of the way.", "Unlock them to move them anywhere.", scene="bg_forest.jpg", light=.7,
    art="".join(img("tf_" + n, 486, 62 + 150 * k, 124, 124, "filter:drop-shadow(0 6px 10px #000c)")
        + '<div class=abs style="left:640px;top:%dpx;width:420px"><div class="gold name" style="font-size:32px;text-shadow:0 2px 4px #000">%s</div><div class=lab style="font-size:26px;margin-top:5px">%s</div></div>' % (76 + 150 * k, a, b)
        for k, (n, a, b) in enumerate((("translate", "Translate", "On: plain Enter translates every message you send."), ("desktop", "Desktop window", "Shows or hides the program over the game."),
                                       ("quick", "Ready messages", "Opens the wheel, a click sends.")))))

C["06_offline"] = card("Works offline too", "A game dictionary is built in: greetings, roles, dungeons, trade and short forms like lf2m.", "Eight languages. Search it with /tf dict and click a line into your chat.",
    scene="bg_path.jpg", light=.7, art='<img class="shot abs" src=dict_card.png style="left:462px;top:42px;width:590px;height:462px">')

POST = "Heute Abend um 20 Uhr gehen wir nach Zul'Gurub. Bringt bitte Tr&auml;nke mit und seid p&uuml;nktlich."
POST_EN = "Tonight at 8 pm we are going to Zul'Gurub. Please bring potions and be on time."


def windows(t):
    """Outside the game: select, press the keys, read it, copy it"""
    sel, pop = part(t, .6, 1.6) * (1 - part(t, 7.2, 7.4)), part(t, 2.7, 2.95) * (t < 7.0)
    rows = ["Heute Abend um 20 Uhr gehen wir", "nach Zul'Gurub. Bringt bitte", "Tr&auml;nke mit und seid p&uuml;nktlich."]
    x = '<div class=abs style="left:470px;top:44px;width:574px;height:452px;background:#23252b;border-radius:8px;box-shadow:0 10px 26px #000b;font-family:\'Segoe UI\',sans-serif;color:#dfe2e8;overflow:hidden">'
    x += '<div style="background:#1a1c21;padding:9px 18px;font-size:19px;color:#a9afba"># raid-plan</div><div style="padding:16px 20px;font-size:26px;line-height:1.36"><div style="font-size:20px;color:#8fb4ff">Marwen</div>'
    for i, r in enumerate(rows):
        u = max(0, min(1, sel * 3 - i)) * 100
        x += '<div><span style="background:linear-gradient(90deg,#2f6fd0 %.1f%%,#0000 %.1f%%)">%s</span></div>' % (u, u, r)
    x += '</div></div>'
    a = part(t, 1.8, 2.0) * (1 - part(t, 2.9, 3.1))
    if a > 0:
        x += '<div class=abs style="left:470px;top:330px;width:574px;text-align:center;opacity:%.2f;font-size:26px">%s</div>' % (a, keys(("Ctrl", "Shift", "Space"), 2.3 < t < 2.75))
    if pop > 0:
        copied = t > 5.9
        x += ('<div class="abs app" style="left:530px;top:238px;width:500px;opacity:%.2f"><div class=bar><span>TranslateForever</span><i>&#10005;</i></div><div style="padding:9px 16px 13px"><div style="font-size:16px;color:#9a8c74">%s</div>'
              '<div style="font-size:24px;line-height:1.3;margin:7px 0 4px">%s</div><div style="font-size:16px;color:#e0c070;height:24px">%s</div><div style="text-align:right"><span class="btn go%s">Copy</span><span class=btn>Replace</span><span class=btn>Close</span></div></div></div>'
              % (pop, POST, POST_EN, "&#10004; copied (paste it with Ctrl+V)" if copied else "", " on" if 5.75 < t < 6.05 else ""))
    return card("Outside the game too", "Select text in any program and press Ctrl+Shift+Space.", "Discord, a browser, an e-mail: copy the translation, or let it replace your own text.", art=STYLE + x, note=NOTE)


C["07_windows"] = Film(windows, 7.6, 4.6, fps=10, colours=160)

C["08_bridge"] = card("Google or your own AI", "Google Translate works at once, without an account.", "Or use your own key for Groq, Gemini or Grok, or a local Ollama model.", scene="bg_camp.jpg", light=.7,
    art='<img class="shot abs" src=bridge_card.png style="left:462px;top:44px;width:590px;height:292px"><div class=abs style="left:474px;top:362px;width:566px">'
    + "".join('<div class=row style="height:40px;font-size:25px;text-shadow:0 2px 4px #000"><span class=gold style="width:128px">%s</span><span>%s</span></div>' % r
              for r in (("Everyday", "casual, the way players chat"), ("Plain", "short and simple sentences"), ("Polite", "friendly and correct"))) + "</div>")

C["09_languages"] = card("35 languages", "Pick yours in the game. The desktop program follows.", "The eight golden ones are in the offline dictionary too.", scene="bg_beach.jpg", light=.7,
    art='<img class="shot abs" src=langs_card.png style="left:452px;top:96px;width:610px;height:344px">')

C["10_settings"] = card("Set it up once", "One page for chat, quests and ready messages.", "For WoW Forever, Classic Era and Retail, in English and Turkish.", scene="bg_forest.jpg", light=.7,
    art='<img class="shot abs" src=opt_card.png style="left:446px;top:62px;width:616px;height:429px">')

render(C)
