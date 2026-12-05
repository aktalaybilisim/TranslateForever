"""Görev paketlerinin logoları: ana logonun (make_logo.py) tarzında, üstte TRANSLATE QUEST, ortada mavi
parlayan amblem içinde dil kodu yazılı bir görev parşömeni, altta FOREVER. Tamamen kodla çizilir.

Kullanım: python make_pack_logos.py <klasör>
Çıktı: her dil için translatequest-forever-<kod>.png (400x400, CurseForge) ve -800.png."""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 4                       # 400'lük tasarım 1600'de çizilir
W = 400 * S
FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
CX, CY, R = 200, 210, 100   # amblem merkezi ve yarıçapı (400'lük ölçekte)
LANGS = ["TR", "DA", "SV", "HR", "PL", "RO"]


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


def hgrad(stops, left, right):
    return vgrad(stops, left, right).transpose(Image.TRANSPOSE)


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
    layer = Image.new("RGB", (W, W), (0, 0, 0))
    layer.paste(solid(color), (0, 0), mask.point(lambda v: min(255, int(v * strength))))
    return ImageChops.screen(base, layer)


def drop_shadow(base, mask, dy=4, size=5, opacity=190):
    sh = ImageChops.offset(blur(mask, size), 0, round(P(dy)))
    put(base, sh, (0, 0, 0), opacity)


def rect(box, radius=0):
    m = Image.new("L", (W, W), 0)
    ImageDraw.Draw(m).rounded_rectangle(tuple(P(v) for v in box), radius=P(radius), fill=255)
    return m


def emblem():
    img = radial((200, 190), 300, (40, 36, 48), (6, 6, 9), power=1.2)
    img = glow(img, blur(circle(R + 30), 26), (20, 70, 150), 0.55)
    drop_shadow(img, circle(R + 2), dy=6, size=8, opacity=200)
    img = glow(img, blur(ring(R + 6, R - 8), 7), (80, 180, 255), 1.0)
    put(img, circle(R + 1), (10, 18, 34))
    put(img, ring(R + 1, R - 2), vgrad([(0, (255, 238, 176)), (1, (140, 92, 26))], P(CY - R), P(CY + R)))
    put(img, ring(R - 2, R - 15), vgrad([(0, (200, 236, 255)), (0.4, (92, 160, 236)), (1, (22, 52, 118))],
                                        P(CY - R), P(CY + R)))
    img = glow(img, blur(ring(R - 4, R - 13), 2), (90, 190, 255), 0.6)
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
    put(img, ring(R - 15, R - 19), vgrad([(0, (255, 236, 170)), (1, (150, 100, 30))], P(CY - R), P(CY + R)))
    put(img, circle(R - 19), radial((CX, CY - 18), R - 10, (70, 160, 255), (8, 28, 84), power=0.9))
    img = glow(img, blur(ring(R - 19, R - 27), 3), (110, 200, 255), 0.75)
    spark = Image.new("L", (W, W), 0)
    sd = ImageDraw.Draw(spark)
    for (x, y, r) in [(146, 160, 1.6), (262, 176, 1.3), (144, 258, 1.2), (258, 262, 1.6), (205, 136, 1.1)]:
        sd.ellipse((P(x - r), P(y - r), P(x + r), P(y + r)), fill=255)
    img = glow(img, blur(spark, 1.5), (190, 230, 255), 1.6)
    return glow(img, spark, (255, 255, 255), 1.0)


def scroll(img, code):
    """Görev parşömeni: açık yaprak, üstte ve altta sarılı uçlar, ortada dil kodu."""
    sheet_box = (150, 158, 250, 262)
    sheet = rect(sheet_box, 3)
    rolls = [(140, 148, 260, 166), (140, 254, 260, 272)]
    shadow = sheet.copy()
    for box in rolls:
        shadow = ImageChops.lighter(shadow, rect(box, 9))
    drop_shadow(img, shadow, dy=4, size=5, opacity=220)
    put(img, grow(sheet, 2.5), (92, 60, 24))
    put(img, sheet, radial((200, 205), 80, (252, 240, 210), (214, 184, 128), power=1.4))
    # yaprağın kenarında hafif eskime
    put(img, ImageChops.subtract(sheet, grow(rect((156, 164, 244, 256), 3), 0)), (176, 136, 76), 120)
    for box in rolls:
        roll = rect(box, 9)
        put(img, grow(roll, 2.5), (70, 42, 14))
        put(img, roll, vgrad([(0, (246, 226, 180)), (0.45, (220, 186, 124)), (1, (146, 104, 52))],
                             P(box[1]), P(box[3])))
        # uçlardaki altın tokmaklar
        for x in (box[0] - 4, box[2] + 4):
            knob = circle(6.5, x, (box[1] + box[3]) / 2)
            put(img, grow(knob, 1.5), (40, 24, 6))
            put(img, knob, vgrad([(0, (255, 238, 170)), (1, (150, 98, 28))], P(box[1] - 2), P(box[3] + 2)))
    # dil kodu: koyu kahverengi mürekkep, altında ince süs çizgisi
    fnt = font("georgiab.ttf", 50)
    d = ImageDraw.Draw(img)
    l, t, r, b = d.textbbox((0, 0), code, font=fnt)
    x, y = P(200) - (l + r) / 2, P(207) - (t + b) / 2
    ink = Image.new("L", (W, W), 0)
    ImageDraw.Draw(ink).text((x, y), code, font=fnt, fill=255)
    put(img, ImageChops.offset(ink, 0, round(P(1))), (255, 246, 222), 160)     # kabartma ışığı
    put(img, ink, vgrad([(0, (110, 62, 20)), (1, (58, 30, 8))], y + t, y + b))
    line = Image.new("L", (W, W), 0)
    ld = ImageDraw.Draw(line)
    ld.line([(P(170), P(238)), (P(230), P(238))], fill=255, width=round(P(1.6)))
    ld.polygon([(P(200), P(234.5)), (P(203.5), P(238)), (P(200), P(241.5)), (P(196.5), P(238))], fill=255)
    put(img, line, (122, 76, 28))


TITLE_FONT = "FELIXTI.TTF"      # Felix Titling, ana logoyla aynı
WEIGHT, SPACING = 1.2, 3


def title(base, text, baseline, big, small, max_width=372):
    """Her sözcüğün ilk harfi biraz büyük; altın harf, koyu kenar ve gölge (ana logodaki gibi)."""
    stroke = round(P(WEIGHT))
    while True:
        fb, fs = font(TITLE_FONT, big), font(TITLE_FONT, small)
        chars = [(ch, fb if i == 0 or text[i - 1] == " " else fs) for i, ch in enumerate(text)]
        width = sum(f.getlength(ch) for ch, f in chars) + P(SPACING) * (len(text) - 1) + 2 * stroke
        if width <= P(max_width):
            break
        big, small = big * 0.97, small * 0.97
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    x = (W - width) / 2 + stroke
    for ch, f in chars:
        if ch != " ":
            d.text((x, P(baseline)), ch, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
        x += f.getlength(ch) + P(SPACING)
    cap_top = P(baseline) + fb.getbbox(text[0], anchor="ls")[1]
    outer = grow(m, 5)
    drop_shadow(base, outer, dy=4, size=4, opacity=230)
    put(base, outer, (26, 14, 4))
    put(base, grow(m, 2.2), vgrad([(0, (255, 226, 140)), (1, (120, 74, 18))], cap_top, P(baseline)))
    fill = vgrad([(0, (255, 252, 226)), (0.42, (250, 214, 110)), (0.55, (214, 156, 52)), (1, (150, 90, 22))],
                 cap_top, P(baseline))
    put(base, m, fill)
    shine = ImageChops.subtract(m, ImageChops.offset(m, 0, round(P(1.6))))
    put(base, shine, (255, 255, 240), 150)


base = emblem()
title(base, "TRANSLATE QUEST", 92, 44, 37)
title(base, "FOREVER", 368, 58, 50)
for code in LANGS:
    img = base.copy()
    scroll(img, code)
    name = "translatequest-forever-" + code.lower()
    img.resize((400, 400), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)
    img.resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, name + "-800.png"), optimize=True)
    print("->", name)
