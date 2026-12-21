"""TranslateForever's picture cards (CurseForge page and gallery). See gallery.py and store-page.md.

Every game picture is a crop of a real screenshot; src/ keeps the crops so cards can be rendered again later.
No character name or version number may be in any card.
"""
import os
import sys

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFilter

from gallery import ALL, DARK, HERO, LEFT, ROOT, SRC, TOP, page, render, scene

LOGO = "../../../docs/logo/translateforever-logo-800.png"  # seen from src/
PACK_DIR = os.path.join(ROOT, "docs", "logo", "quests")
UP = r"C:\Users\Sabri AKTALAY\.gemini\antigravity\brain\90be10ea-4bce-43b3-beaa-9e35f4325b67\.user_uploaded"
DOCS_SHOTS = os.path.join(ROOT, "docs", "screenshots")

# ---- backgrounds (clean 16:9 pieces of the world, no UI or names) ------------------------------------------------
scene("121526_134310", (480, 60, 1560, 667), "bg_forest")
scene("120826_195319", (90, 40, 1180, 653), "bg_beach")
scene("120626_120453", (300, 60, 1480, 723), "bg_path")
scene("121526_123848", (300, 170, 1250, 704), "bg_dune")
scene("120626_121953", (440, 40, 1250, 496), "bg_camp")


def save_crop(src_path, box, name, blur_boxes=None, size=None, mask_boxes=None):
    """Crop from an image into src/<name>.png, optionally blurring player names or masking version numbers."""
    to = os.path.join(SRC, name + ".png")
    if not os.path.exists(src_path):
        if os.path.exists(to):
            return
        sys.exit("no screenshot for %s: %s" % (name, src_path))
    im = Image.open(src_path).convert("RGB")
    if blur_boxes:
        for bx in blur_boxes:
            region = im.crop(bx).filter(ImageFilter.GaussianBlur(9))
            im.paste(region, bx[:2])
    if mask_boxes:
        d = ImageDraw.Draw(im)
        for mx, color in mask_boxes:
            d.rectangle(mx, fill=color)
    if box:
        im = im.crop(box)
    if size:
        im = im.resize(size, Image.LANCZOS)
    os.makedirs(SRC, exist_ok=True)
    im.save(to)


def save_circle(src_path, cx, cy, r, name):
    """Cut a clean circular RGBA wheel out of a screenshot."""
    to = os.path.join(SRC, name + ".png")
    if not os.path.exists(src_path):
        if os.path.exists(to):
            return
        sys.exit("no screenshot for %s: %s" % (name, src_path))
    im = Image.open(src_path).convert("RGBA").crop((cx - r, cy - r, cx + r, cy + r))
    mask = Image.new("L", (r * 2, r * 2), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, r * 2 - 1, r * 2 - 1), fill=255)
    im.putalpha(mask)
    os.makedirs(SRC, exist_ok=True)
    im.save(to)


# ---- crops (kept in src/ so the repo stays self-contained) -------------------------------------------------------
save_crop(
    os.path.join(UP, "media_1797354982209_33e67df9.jpg"),
    (34, 34, 434, 354),
    "chat_clean",
    blur_boxes=[(216, 130, 326, 150), (269, 170, 369, 192), (217, 250, 299, 272)],
)
save_circle(os.path.join(UP, "media_1797355005515_5cce2335.jpg"), 402, 304, 265, "wheel_circle")
save_crop(os.path.join(UP, "media_1797355049390_7fef1459.jpg"), (48, 86, 540, 485), "dict_clean")
save_crop(os.path.join(DOCS_SHOTS, "12-quest-before-after.png"), None, "quest_before_after")
save_crop(os.path.join(DOCS_SHOTS, "08-everyday-translation-en.png"), None, "everyday_win")
save_crop(
    os.path.join(UP, "media_1797355778857_4c4c361c.png"),
    (6, 6, 436, 248),
    "bridge_main",
    mask_boxes=[((149, 10, 190, 40), Image.open(os.path.join(UP, "media_1797355778857_4c4c361c.png")).convert("RGB").getpixel((148, 14)))],
)
save_crop(os.path.join(UP, "media_1797355914102_c4f43acb.jpg"), (463, 458, 985, 740), "langs_menu")
save_crop(os.path.join(UP, "media_1797355164457_20736d28.jpg"), (254, 152, 932, 610), "opt_chat")
save_crop(os.path.join(UP, "media_1797355104199_8ac590a2.jpg"), (254, 152, 932, 610), "opt_quests")
save_crop(os.path.join(UP, "media_1797355153079_c404fabe.jpg"), (254, 152, 932, 540), "opt_replies")

for code in ("tr", "da", "sv", "hr", "ro", "pl"):
    save_crop(os.path.join(PACK_DIR, "translatequest-forever-%s.png" % code), None, "pack_" + code, size=(200, 200))


# ---- cards -------------------------------------------------------------------------------------------------------
C = {}

# 00: Getting started — the addon alone and what the desktop program adds (first picture of the page)
PARTS = [
    ("1", "The addon", "From CurseForge. Works on its own.",
     ["Quests in your language with a free quest pack", "Common chat phrases from the built-in dictionary",
      "The ready-message wheel"]),
    ("2", "The desktop program", "A free Windows installer from GitHub",
     ["Every chat line, both ways, in 35 languages", "Live quest translation for every language",
      "Google Translate or your own AI"]),
]
STEPS = [
    ("1", "Run the setup and keep the program running while you play"),
    ("2", "Windowed or Fullscreen (Windowed), top-left corner uncovered"),
    ("3", "Type <span style=\"color:#ffd24a\">/tf test</span> in game: &ldquo;The connection works.&rdquo;"),
]
C["00_setup"] = page("bg_path", DARK, '''
<div class=in>
<h1>The addon and the desktop program</h1>
<p class=s style="width:1700px">The CurseForge app installs the addon. For full chat translation, add the free desktop program.</p>
</div>
<div class=abs style="left:96px;top:330px;width:1728px;display:grid;grid-template-columns:repeat(2,844px);gap:40px">'''
    + "".join(
        '<div class=plate style="padding:30px 38px 34px;border-radius:8px">'
        '<div class="row" style="gap:22px"><div class=h2 style="font-size:64px;line-height:1">%s</div>'
        '<div><div class=h2>%s</div><div class="lab dim" style="margin-top:4px">%s</div></div></div>'
        '<ul class=lab style="margin-top:22px;padding-left:36px;line-height:1.55">%s</ul></div>'
        % (n, title, sub, "".join("<li>%s</li>" % x for x in items)) for n, title, sub, items in PARTS
    ) + '''</div>
<div class="abs plate" style="left:96px;top:704px;width:1728px;padding:26px 38px 32px;border-radius:8px">
<div class=h2>Setting up the desktop program</div>
<div style="margin-top:20px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px">'''
    + "".join(
        '<div class=row style="gap:16px;align-items:flex-start"><div class=h2 style="font-size:40px;line-height:1.1">%s</div>'
        '<div class=lab style="font-size:28px">%s</div></div>' % st for st in STEPS
    ) + '''</div></div>
''')

# 01: Hero
C["01_hero"] = page("bg_beach", HERO, '''
<img class="abs logo" src=%s style="left:60px;top:22px;width:580px">
<div class=abs style="left:96px;top:636px;width:960px">
<h1>Chat and quests in your language</h1>
<p class=s style="width:900px">Two-way chat in 35 languages, quests right on the parchment, six free offline quest packs, and a translator that works anywhere in Windows.</p>
</div>
<img class="shot abs" src=chat_clean.png style="left:1080px;top:170px;width:744px">
''' % LOGO)

# 02: Two-way chat
C["02_chat"] = page("bg_forest", LEFT, '''
<div class=in><div style="width:820px">
<h1>Click a line to read it, Shift+Enter to reply</h1>
<p class=s>Every chat line gets a clickable tag with your own language code: [EN], [TR], [DE], [RU] and 31 more. Click it and the translation appears right in chat.</p>
<p class=s>Type in your language and press Shift+Enter to translate and send it to the same channel. Party, guild, trade and whispers stay intact.</p>
<p class=s>Three small icons sit beside your chat tabs: Translate every message, Desktop window and Ready messages.</p>
</div></div>
<img class="shot abs" src=chat_clean.png style="left:1040px;top:196px;width:784px">
''')

# 03: Quest translation on parchment
C["03_quests"] = page("bg_camp", ALL, '''
<div class=in>
<h1>Read every quest right on the parchment</h1>
<p class=s style="width:1680px">Click the blue language button on any quest window or in the quest log. Title, story, objectives and item amounts appear in your language, and every translated quest is saved for your whole account.</p>
</div>
<img class="shot abs" src=quest_before_after.png style="left:510px;top:310px;width:900px">
''')

# 04: Six free offline quest packs
PACKS = [
    ("tr", "Turkish", "TranslateQuest Forever TR", "6,886 quests (99.8%)"),
    ("da", "Danish", "TranslateQuest Forever DA", "6,855 quests (99.4%)"),
    ("sv", "Swedish", "TranslateQuest Forever SV", "6,855 quests (99.4%)"),
    ("hr", "Croatian", "TranslateQuest Forever HR", "6,855 quests (99.4%)"),
    ("ro", "Romanian", "TranslateQuest Forever RO", "6,853 quests (99.3%)"),
    ("pl", "Polish", "TranslateQuest Forever PL", "6,845 quests (99.2%)"),
]
C["04_quest_packs"] = page("bg_dune", DARK, '''
<div class=in>
<h1>Six free offline quest packs</h1>
<p class=s style="width:1680px">Install the free pack for your language next to TranslateForever — no desktop program needed. Each pack loads only when your language matches and you open a quest.</p>
</div>
<div class=abs style="left:96px;top:372px;width:1728px;display:grid;grid-template-columns:repeat(2,844px);gap:30px 40px">'''
    + "".join(
        '<div class="plate row" style="padding:20px 28px;gap:28px;border-radius:8px">'
        '<img class=logo src=pack_%s.png style="width:142px;height:142px;flex:none">'
        '<div><div class=h2>%s</div><div class=lab style="margin-top:8px">%s</div>'
        '<div class="lab dim" style="margin-top:4px">%s</div></div></div>' % p for p in PACKS
    ) + '</div>')

# 05: Ready-message radial wheel
C["05_wheel"] = page("bg_forest", LEFT, '''
<div class=in><div style="width:820px">
<h1>Say it in one flick with the message wheel</h1>
<p class=s>Bind one key, hold it, flick toward a ready message and let go: Hello, Ready, Wait for mana, Summon please, Thanks, Sorry, GG.</p>
<p class=s>Your message goes out in the group’s language without typing a word. Edit icons, labels and texts for up to eight slots in Options &gt; AddOns.</p>
</div></div>
<img class=abs src=wheel_circle.png style="left:1100px;top:210px;width:660px;height:660px;filter:drop-shadow(0 20px 38px #000d)">
''')

# 06: Built-in offline dictionary & translation memory
C["06_offline"] = page("bg_path", LEFT, '''
<div class=in><div style="width:760px">
<h1>Built-in dictionary for offline chat</h1>
<p class=s>Even without the desktop program, a built-in game dictionary covers eight languages: greetings, roles, dungeons, trading and abbreviations like inv, lf2m or sm.</p>
<p class=s>Short phrases the dictionary knows and messages you already translated answer at once, without calling any service again.</p>
<p class=s>Browse, search or click any line into chat with /tf dict.</p>
</div></div>
<img class="shot abs" src=dict_clean.png style="left:960px;top:158px;width:864px">
''')

# 07: Everyday Windows translator outside the game
C["07_windows"] = page("bg_dune", LEFT, '''
<div class=in><div style="width:760px">
<h1>Translate anywhere in Windows</h1>
<p class=s>Not only inside the game: while the desktop program runs in the background, select text in a browser, Discord, WhatsApp Web or an e-mail and press Ctrl+Shift+Space.</p>
<p class=s>The translation opens right beside your cursor in 35 languages. Click Copy to take it, or Replace to write back in another language.</p>
</div></div>
<img class="shot abs" src=everyday_win.png style="left:960px;top:146px;width:864px">
''')

# 08: Companion desktop program + channel picker + Google/AI services
SERVICES = [
    ("Google Translate", "Works out of the box, no key needed"),
    ("Groq (free plan)", "Natural casual chat with your own key"),
    ("Gemini, Grok, Ollama", "Cloud AI or local models, Everyday / Plain / Polite styles"),
]
C["08_bridge"] = page("bg_camp", LEFT, '''
<div class=in><div style="width:820px">
<h1>Google Translate or your own AI</h1>
<p class=s>Run the small open-source Windows companion for full translations. Pick the target channel right beside the text box — Say, Party, Raid, Guild, General or Whisper — and it remembers your last five recipients.</p>
<div style="margin-top:34px;display:flex;flex-direction:column;gap:18px">'''
    + "".join(
        '<div class=plate style="padding:16px 24px;border-radius:6px"><div class=h2 style="font-size:34px">%s</div>'
        '<div class="lab dim" style="margin-top:4px;font-size:28px">%s</div></div>' % s for s in SERVICES
    ) + '''</div></div></div>
<img class="shot abs" src=bridge_main.png style="left:980px;top:240px;width:844px">
<div class="abs lab dim" style="left:980px;top:760px;width:844px">Never reads game memory, never modifies game files, and never plays the game.</div>
''')

# 09: 35 languages chosen inside the game
C["09_languages"] = page("bg_beach", ALL, '''
<div class=in>
<h1>35 languages, chosen right inside the game</h1>
<p class=s style="width:1680px">Pick your language and the game’s language on the Settings tab and the desktop program follows automatically. Languages in gold also work in the offline dictionary.</p>
</div>
<img class="shot abs" src=langs_menu.png style="left:320px;top:322px;width:1280px">
''')

# 10: Settings across Forever, Classic Era and Retail
C["10_settings"] = page("bg_forest", ALL, '''
<div class=in>
<h1>Set up once, across all three clients</h1>
<p class=s style="width:1680px">One addon and one desktop program work on WoW Forever (1.60.1), Classic Era (1.15.9) and Retail (12.1.7). Switch between English and Turkish any time.</p>
</div>
<div class=abs style="left:96px;top:340px;width:840px"><img class=shot src=opt_chat.png style="width:840px"><div class=lab style="margin-top:24px;font-size:34px">Chat translation, languages and connection</div></div>
<div class=abs style="left:984px;top:340px;width:840px"><img class=shot src=opt_quests.png style="width:840px"><div class=lab style="margin-top:24px;font-size:34px">Automatic quests, quest packs and library</div></div>
''')

render(C)
