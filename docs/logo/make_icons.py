"""Sohbet satırındaki üç simgeyi çizer: addon/TranslateForever/Icons/{translate,desktop,quick}.tga

Oyunun teması: koyu, hafif ışıklı yuvarlak bir madalyon, kenarında bronz-altın halka; ortasında
oyunun altın yazı rengindeki (FFD100) parlak, koyu kahve kenarlı bir şekil. 64x64 (oyun 2'nin kuvveti
boyut ister); 4 kat büyük çizilip küçültülür ki kenarlar yumuşak olsun.
Çalıştırmak için: python docs/logo/make_icons.py  (Pillow ve Windows yazı tipleri gerekir)
"""
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "addon", "TranslateForever", "Icons")
FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
S = 256


def vertical(top, bottom, stops=None):
    """Yukarıdan aşağı renk geçişi (altın parıltısı için ortada açık bir şerit)."""
    image = Image.new("RGBA", (S, S))
    stops = stops or [(0.0, top), (1.0, bottom)]
    px = image.load()
    for y in range(S):
        t = y / (S - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a) if b > a else 0
                color = tuple(round(ca[i] + (cb[i] - ca[i]) * k) for i in range(4))
                break
        for x in range(S):
            px[x, y] = color
    return image


GOLD = vertical(None, None, [(0.0, (255, 246, 190, 255)), (0.35, (255, 209, 0, 255)),
                             (0.62, (214, 148, 20, 255)), (1.0, (140, 82, 12, 255))])
RIM = vertical(None, None, [(0.0, (236, 204, 120, 255)), (0.5, (150, 108, 46, 255)),
                            (1.0, (92, 60, 24, 255))])


def paint(layer, mask, fill):
    """mask'in olduğu yere fill'i koyar."""
    piece = fill.copy()
    piece.putalpha(ImageChops.multiply(mask, fill.getchannel("A")))
    layer.alpha_composite(piece)


def medallion():
    """Koyu zemin ve bronz-altın halka."""
    image = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    disc = Image.new("L", (S, S), 0)
    ImageDraw.Draw(disc).ellipse((6, 6, S - 6, S - 6), fill=255)
    # zemin: ortası hafif ışıklı koyu kahve
    ground = Image.new("RGBA", (S, S))
    gp = ground.load()
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - S * 0.45, y - S * 0.38) / (S * 0.6)
            k = max(0.0, min(1.0, d))
            gp[x, y] = (round(62 - 44 * k), round(44 - 32 * k), round(24 - 18 * k), 255)
    paint(image, disc, ground)
    ring = Image.new("L", (S, S), 0)
    draw = ImageDraw.Draw(ring)
    draw.ellipse((6, 6, S - 6, S - 6), fill=255)
    draw.ellipse((26, 26, S - 26, S - 26), fill=0)
    paint(image, ring, RIM)
    edge = Image.new("L", (S, S), 0)                       # halkanın iç ve dış ince koyu çizgisi
    draw = ImageDraw.Draw(edge)
    draw.ellipse((6, 6, S - 6, S - 6), outline=255, width=4)
    draw.ellipse((24, 24, S - 24, S - 24), outline=255, width=4)
    paint(image, edge, Image.new("RGBA", (S, S), (40, 24, 8, 255)))
    return image


def emboss(image, mask):
    """Şekli altın yapar: koyu kahve kenar, gölge ve üstte ince ışık."""
    shadow = mask.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5))
    shadow = ImageChops.offset(shadow, 4, 6)
    paint(image, shadow, Image.new("RGBA", (S, S), (0, 0, 0, 200)))
    outline = mask.filter(ImageFilter.MaxFilter(11))
    paint(image, outline, Image.new("RGBA", (S, S), (48, 26, 4, 255)))
    paint(image, mask, GOLD)
    light = ImageChops.subtract(mask, ImageChops.offset(mask, 0, 5))   # üst kenarda parlama
    paint(image, light, Image.new("RGBA", (S, S), (255, 255, 230, 180)))
    return image


def shape(draw_fn):
    mask = Image.new("L", (S, S), 0)
    draw_fn(ImageDraw.Draw(mask))
    return mask


def translate():
    latin = ImageFont.truetype(os.path.join(FONTS, "segoeuib.ttf"), 118)
    cjk = ImageFont.truetype(os.path.join(FONTS, "msyhbd.ttc"), 92)

    def draw(d):
        d.text((100, 104), "A", font=latin, fill=255, anchor="mm")
        d.text((160, 166), "文", font=cjk, fill=255, anchor="mm")
    return emboss(medallion(), shape(draw))


def desktop():
    def draw(d):
        d.rounded_rectangle((62, 70, 194, 158), radius=10, outline=255, width=16)
        d.rectangle((116, 158, 140, 182), fill=255)
        d.rounded_rectangle((86, 178, 170, 194), radius=8, fill=255)
    return emboss(medallion(), shape(draw))


def quick():
    def draw(d):
        d.rounded_rectangle((58, 66, 198, 166), radius=30, outline=255, width=15)
        d.polygon([(86, 158), (82, 200), (122, 162)], fill=255)
        d.polygon([(140, 78), (100, 124), (126, 124), (110, 156), (156, 108), (130, 108)], fill=255)
    return emboss(medallion(), shape(draw))


def save(image, name):
    os.makedirs(OUT, exist_ok=True)
    small = image.resize((64, 64), Image.LANCZOS)
    small.save(os.path.join(OUT, name + ".tga"))
    small.save(os.path.join(os.path.dirname(__file__), "icon-" + name + ".png"))


if __name__ == "__main__":
    save(translate(), "translate")
    save(desktop(), "desktop")
    save(quick(), "quick")
    print("->", OUT)
