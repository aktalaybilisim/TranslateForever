"""TranslateForever logosu: üstte TRANSLATE, ortada mavi parlayan amblem içinde iki konuşma
balonu (A ve 文), altta FOREVER. Tamamen kodla çizilir; başka bir görsel kullanılmaz.
Çıktı: <klasör>/translateforever-logo.png (400x400) ve translateforever-logo-800.png."""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 4                       # 400'lük tasarım 1600'de çizilir
W = 400 * S
FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
CX, CY, R = 200, 206, 104   # amblem merkezi ve yarıçapı (400'lük ölçekte)


def P(v):
    return v * S


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), P(size))


def solid(color):
    return Image.new("RGB", (W, W), color)


def vgrad(stops, top, bottom):
    """top..bottom arasında dikey renk geçişi; dışı uç renklerle dolu."""
    img = Image.new("RGB", (1, W))
    for y in range(W):
        t = 0.0 if y <= top else 1.0 if y >= bottom else (y - top) / (bottom - top)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                k = (t - p0) / (p1 - p0) if p1 > p0 else 0
                img.putpixel((0, y), tuple(round(a + (b - a) * k) for a, b in zip(c0, c1)))
                break
    return img.resize((W, W), Image.NEAREST)


def radial(center, radius, inner, outer, power=1.0):
    small = 256
    img = Image.new("RGB", (small, small))
    px = img.load()
    cx, cy, rr = center[0] / 400 * small, center[1] / 400 * small, radius / 400 * small
    for y in range(small):
        for x in range(small):
            t = min(1.0, math.hypot(x - cx, y - cy) / rr) ** power
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(inner, outer))
    return img.resize((W, W), Image.BICUBIC)


def circle(r, cx=CX, cy=CY):
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).ellipse((P(cx - r), P(cy - r), P(cx + r), P(cy + r)), fill=255)
    return m


def ring(r_out, r_in, cx=CX, cy=CY):
    return ImageChops.subtract(circle(r_out, cx, cy), circle(r_in, cx, cy))


def grow(mask, px):
    return mask.filter(ImageFilter.GaussianBlur(P(px) / 2)).point(lambda v: 255 if v > 24 else 0) \
        .filter(ImageFilter.GaussianBlur(S / 2))


def blur(mask, px):
    return mask.filter(ImageFilter.GaussianBlur(P(px)))


def put(base, mask, fill, opacity=255):
    if opacity < 255:
        mask = mask.point(lambda v: v * opacity // 255)
    base.paste(fill if isinstance(fill, Image.Image) else solid(fill), (0, 0), mask)


def glow(base, mask, color, strength=1.0):
    """Ekran (screen) karışımıyla parlama ekler."""
    layer = Image.new("RGB", (W, W), (0, 0, 0))
    layer.paste(solid(color), (0, 0), mask.point(lambda v: min(255, int(v * strength))))
    return ImageChops.screen(base, layer)


def drop_shadow(base, mask, dy=4, size=5, opacity=190):
    sh = ImageChops.offset(blur(mask, size), 0, round(P(dy)))
    put(base, sh, (0, 0, 0), opacity)


# ---------------- arka plan ----------------
img = radial((200, 190), 300, (40, 36, 48), (6, 6, 9), power=1.2)
img = glow(img, blur(circle(R + 30), 26), (20, 70, 150), 0.55)          # amblemin arkasında hafif mavi ışık

# ---------------- amblem ----------------
drop_shadow(img, circle(R + 2), dy=6, size=8, opacity=200)
# dış parlama halkası
img = glow(img, blur(ring(R + 6, R - 8), 7), (80, 180, 255), 1.0)
# metal dış halka (gümüş-mavi)
put(img, circle(R + 1), (10, 18, 34))
put(img, ring(R + 1, R - 2), vgrad([(0, (255, 238, 176)), (1, (140, 92, 26))], P(CY - R), P(CY + R)))
put(img, ring(R - 2, R - 15), vgrad([(0, (200, 236, 255)), (0.4, (92, 160, 236)), (1, (22, 52, 118))],
                                    P(CY - R), P(CY + R)))
img = glow(img, blur(ring(R - 4, R - 13), 2), (90, 190, 255), 0.6)
# halkadaki altın baklava süsleri
dots = Image.new("L", (W, W), 0)
dd = ImageDraw.Draw(dots)
for i in range(16):
    a = math.radians(i * 22.5)
    x, y = CX + (R - 8.5) * math.cos(a), CY + (R - 8.5) * math.sin(a)
    big = 3.4 if i % 4 == 0 else 2.2
    dd.polygon([(P(x + big * math.cos(a)), P(y + big * math.sin(a))),
                (P(x - big * 0.6 * math.sin(a)), P(y + big * 0.6 * math.cos(a))),
                (P(x - big * math.cos(a)), P(y - big * math.sin(a))),
                (P(x + big * 0.6 * math.sin(a)), P(y - big * 0.6 * math.cos(a)))], fill=255)
put(img, grow(dots, 1), (40, 24, 6))
put(img, dots, vgrad([(0, (255, 240, 180)), (1, (196, 140, 50))], P(CY - R), P(CY + R)))
# ince altın halka
put(img, ring(R - 15, R - 19), vgrad([(0, (255, 236, 170)), (1, (150, 100, 30))], P(CY - R), P(CY + R)))
# iç disk: derin mavi, ortası aydınlık
put(img, circle(R - 19), radial((CX, CY - 18), R - 10, (70, 160, 255), (8, 28, 84), power=0.9))
img = glow(img, blur(ring(R - 19, R - 27), 3), (110, 200, 255), 0.75)  # iç kenar ışığı
# büyü parıltıları
spark = Image.new("L", (W, W), 0)
sd = ImageDraw.Draw(spark)
for (x, y, r) in [(150, 150, 1.6), (258, 168, 1.3), (140, 250, 1.2), (262, 262, 1.6), (205, 128, 1.1), (178, 280, 1.0)]:
    sd.ellipse((P(x - r), P(y - r), P(x + r), P(y + r)), fill=255)
img = glow(img, blur(spark, 1.5), (190, 230, 255), 1.6)
img = glow(img, spark, (255, 255, 255), 1.0)


# ---------------- konuşma balonları ----------------
def bubble(box, radius, tail):
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(tuple(P(v) for v in box), radius=P(radius), fill=255)
    d.polygon([(P(x), P(y)) for x, y in tail], fill=255)
    return m


def center_text(base, box, text, fnt, color, dy=0, dx=0):
    d = ImageDraw.Draw(base)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    x = P((box[0] + box[2]) / 2 + dx) - (l + r) / 2
    y = P((box[1] + box[3]) / 2 + dy) - (t + b) / 2
    d.text((x, y), text, font=fnt, fill=color)


gold_rim = vgrad([(0, (255, 234, 160)), (1, (140, 92, 26))], P(130), P(290))

back_box = (124, 146, 220, 218)
back = bubble(back_box, 20, [(142, 210), (168, 210), (130, 240)])
drop_shadow(img, back, dy=3, size=4, opacity=200)
put(img, grow(back, 3.5), gold_rim)
put(img, back, vgrad([(0, (252, 244, 222)), (1, (216, 192, 140))], P(150), P(244)))
center_text(img, back_box, "A", font("georgiab.ttf", 46), (74, 44, 16), dy=-6, dx=-14)

front_box = (182, 196, 278, 268)
front = bubble(front_box, 20, [(240, 260), (262, 260), (266, 288)])
drop_shadow(img, front, dy=4, size=5, opacity=220)
put(img, grow(front, 3.5), gold_rim)
put(img, front, vgrad([(0, (255, 255, 255)), (1, (190, 214, 240))], P(192), P(286)))
center_text(img, front_box, "文", font("msyhbd.ttc", 44), (16, 50, 120), dy=-2)


# ---------------- başlık yazıları ----------------
TITLE_FONT = os.environ.get("TF_FONT", "FELIXTI.TTF")       # Felix Titling: klasik Roma büyük harfleri
WEIGHT = float(os.environ.get("TF_WEIGHT", "1.2"))           # ince yazı tipini kalınlaştırma (400'lük px)
SPACING = float(os.environ.get("TF_SPACING", "3"))           # harf aralığı (400'lük px)
GOLD = os.environ.get("TF_COLOR", "gold") == "gold"         # varsayılan: altın harf; "silver" gümüş-beyaz


def title(base, word, baseline, big, small, max_width=372):
    """İlk harfi biraz büyük büyük harfler; altın (ya da gümüş) renk, koyu kenar ve gölge."""
    stroke = round(P(WEIGHT))
    while True:
        fb, fs = font(TITLE_FONT, big), font(TITLE_FONT, small)
        width = fb.getlength(word[0]) + fs.getlength(word[1:]) + P(SPACING) * (len(word) - 1) + 2 * stroke
        if width <= P(max_width):
            break
        big, small = big * 0.97, small * 0.97
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    x = (W - width) / 2 + stroke
    for i, ch in enumerate(word):
        f = fb if i == 0 else fs
        d.text((x, P(baseline)), ch, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
        x += f.getlength(ch) + P(SPACING)
    cap_top = P(baseline) + fb.getbbox(word[0], anchor="ls")[1]
    outer = grow(m, 5)
    drop_shadow(base, outer, dy=4, size=4, opacity=230)
    if GOLD:
        put(base, outer, (26, 14, 4))
        put(base, grow(m, 2.2), vgrad([(0, (255, 226, 140)), (1, (120, 74, 18))], cap_top, P(baseline)))
        fill = vgrad([(0, (255, 252, 226)), (0.42, (250, 214, 110)), (0.55, (214, 156, 52)), (1, (150, 90, 22))],
                     cap_top, P(baseline))
    else:   # gümüş-beyaz harf, altın kenar
        put(base, outer, (14, 22, 36))
        put(base, grow(m, 2.2), vgrad([(0, (255, 230, 150)), (1, (150, 100, 30))], cap_top, P(baseline)))
        fill = vgrad([(0, (255, 255, 255)), (0.5, (236, 242, 250)), (1, (170, 186, 206))], cap_top, P(baseline))
    put(base, m, fill)
    # üst kenarda ince parlaklık
    shine = ImageChops.subtract(m, ImageChops.offset(m, 0, round(P(1.6))))
    put(base, shine, (255, 255, 240), 150)


title(img, "TRANSLATE", 112, 58, 50)
title(img, "FOREVER", 362, 62, 54)

NAME = os.environ.get("TF_NAME", "translateforever-logo")
img.resize((400, 400), Image.LANCZOS).save(os.path.join(OUT, NAME + ".png"), optimize=True)
img.resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, NAME + "-800.png"), optimize=True)
print("ok")
