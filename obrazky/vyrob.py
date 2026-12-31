#!/usr/bin/env python3
"""Vyrobí obrázky a písmo ve složce qml/ ze zdrojů v této složce. Displej v autě kreslí Qt 5.1 bez efektů, proto jsou přechody a ikony hotové obrázky.
  python obrazky/vyrob.py        potřebuje: pip install pillow numpy resvg_py fonttools   (pillow s raqm)"""
import io, os, re, struct
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__)); QML = os.path.join(HERE, "..", "qml"); OUT = os.path.join(QML, "img")
os.makedirs(OUT, exist_ok=True)
C = dict(fg="#ffffff", sub="#b4bcc6", card="#262b32", line="#3b424b", strong="#dde3e9", fine="#7d8894", body="#1b2129", wall="#0f1216")


def svg(text):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=text)))).convert("RGBA")


# ---- ikony ----
def icon(name, size, body, stroke=None, colour="#ffffff"):
    how = 'fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (colour, stroke) if stroke else 'fill="%s"' % colour
    svg('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 24 24" %s>%s</svg>' % (size, size, how, body)).save(os.path.join(OUT, name + ".png"))


DIAL = '<path d="M4.5 18A9 9 0 1 1 19.5 18M12 13L15.5 8.5"/><circle cx="12" cy="13" r="1.2"/>'
icon("zpet", 36, '<path d="M15 4L7 12L15 20"/>', 2.4)
icon("dal", 30, '<path d="M9 5L16 12L9 19"/>', 2.4)
# 0.6.1: ikony spodní řady úvodní stránky (img/rada-*.png) kreslí obrazky/ikony.py
icon("nastaveni", 36, '<path d="M4 8H13M19 8H20M4 16H5M11 16H20"/><circle cx="16" cy="8" r="2.6"/><circle cx="8" cy="16" r="2.6"/>', 2)

# ---- cesta domů z CarPlay: kombi z boku, předkem doleva jako na domovské obrazovce. Vzhled se mění jen tady ----
KOMBI = ('<path d="M6.3 14H4.2Q3 14 3 12.8V10.6C3 9.4 3.9 8.9 5 8.7L10.5 7.7L14.8 4.5C15.7 3.8 16.6 3.5 17.7 3.5H28.2C29.3 3.5 30 3.9 30.6 4.8L32.6 8C32.9 8.5 33 8.9 33 9.5V12.8Q33 14 31.8 14H29.7'
         'M12.3 14H23.7M10.5 7.7H31.5M20.5 3.7V7.5"/><circle cx="9.3" cy="14" r="2.5"/><circle cx="26.7" cy="14" r="2.5"/>')
LINES = 'fill="none" stroke="%s" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
svg('<svg xmlns="http://www.w3.org/2000/svg" width="52" height="26" viewBox="0 0 36 18" %s>%s</svg>' % (LINES % "#e4eaf0", KOMBI)).save(os.path.join(OUT, "auto-domu.png"))
# ikona do lišty iPhonu, 58 x 58 (DOCK_OWN v carplay_core.h), a pod ní táž stisknutá: holé body pro grafiku, barvy vynásobené krytím
raw = b""
for body, line in (("#0b0c0f", "#ffffff"), ("#39414b", "#ffffff")):
    im = svg('<svg xmlns="http://www.w3.org/2000/svg" width="58" height="58" viewBox="0 0 58 58"><rect width="58" height="58" rx="13.6" fill="%s"/><g transform="translate(5 17) scale(1.33333)" %s>%s</g></svg>' % (body, LINES % line, KOMBI))
    raw += b"".join(bytes([(c * p[3] + 127) // 255 for c in p[:3]] + [p[3]]) for p in im.getdata())
assert len(raw) == 2 * 58 * 58 * 4
open(os.path.join(OUT, "lista.raw"), "wb").write(raw)
icon("pozor", 30, '<path d="M12 4L21 20H3ZM12 10V14.5M12 17V17.2"/>', 2.2, "#0d1014")
icon("budiky", 64, DIAL, 1.7)


# ---- úvodní stránka: podoba Klidná, barva Uhel z makety (maketa/zdroj/tapety.py). Pozadí s kopci (prazdno*.png) a zvlášť auto s průhledným
# okolím (uvod*.png), protože pozadí za autem jde vybrat. Ostatní pozadí kreslí pozadi.py. PNG, protože o JPEG se na jednotce nedá opřít. Auto je vlastní neutrální kresba ----
c = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
TOP, SKY, HILLS, GROUND = "#0a0b0d", "#454b53", ("#33383f", "#25292e", "#191c20"), ("#1a1d21", "#060708")
car = Image.alpha_composite(*(Image.open(os.path.join(HERE, n)).convert("RGBA") for n in ("auto.png", "svetla.png")))


def ridge(x, k):
    r = np.random.RandomState(11 + k)
    return sum(a * np.sin(x / w * 2 * np.pi + r.rand() * 6.28) for a, w in ((26, 760), (13, 330), (6, 141), (2.5, 57)))


def wallpaper(name, behind, W, H, s, ox, oy):                      # s, ox, oy: velikost a místo auta
    hor = oy + 354 * s - 118 * s
    y, x = np.mgrid[0:H * 2, 0:W * 2] / 2.
    t = np.clip(y / hor, 0, 1)[..., None] ** 2.2
    im = c(TOP) * (1 - t) + c(SKY) * t
    im += np.exp(-((x - (ox + 374 * s)) / (330 * s)) ** 2 - ((y - hor) / (150 * s)) ** 2)[..., None] * 22
    big = 2 if s > 1 else 1
    for k, col in enumerate(HILLS):                        # za velkým autem jsou kopce vyšší, aby byly vidět
        line = hor - (92 - 34 * k) * max(s, .8) * (1.75 if big == 2 else 1) + ridge(x + 90 * k, k) * (1 - .22 * k) * big
        a = np.clip((y - line) * 1.2, 0, 1)[..., None]
        im = im * (1 - a) + c(col) * (1 - .25 * np.clip((y - line) / 170, 0, 1)[..., None]) * a
    g = np.clip((y - hor) / (H - hor), 0, 1)[..., None] ** .6
    a = np.clip((y - hor) / 26, 0, 1)[..., None]
    im = im * (1 - a) + (c(GROUND[0]) * (1 - g) + c(GROUND[1]) * g) * a
    im += np.random.RandomState(1).normal(0, 1.1, im.shape[:2])[..., None]
    Image.fromarray(np.clip(im, 0, 255).astype("uint8")).resize((W, H), Image.LANCZOS).save(os.path.join(OUT, behind + ".png"), optimize=True)
    layer = Image.new("RGBA", (W * 2, H * 2)); layer.paste(car.resize((round(1496 * s), round(800 * s)), Image.LANCZOS), (round(ox * 2), round(oy * 2)))
    layer.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)


wallpaper("uvod", "prazdno", 748, 856, 1.06, -22, 225)
wallpaper("uvod-dlazdice", "prazdno-dlazdice", 748, 576, .83, 160, 132)

# ---- auto shora, a každé kolo s nízkým tlakem jako obrázek přes něj ----
top = open(os.path.join(HERE, "top.svg")).read()
top = re.sub(r"\{\{t\.(\w+)\}\}", lambda m: C[m[1]], top).replace("{{ty.rlm}}", C["fine"]).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" ')
top = re.sub(r'<use href=', "<use xlink:href=", top)
base = svg(re.sub(r"\{\{[^}]*\}\}", "0", top))


def shape(name, body):
    head = top[:top.index(">") + 1]
    im = svg(head + body + "</svg>"); box = im.getbbox(); im.crop(box).save(os.path.join(OUT, name + ".png"), optimize=True); places[name] = box[:2]


places = {}
base.save(os.path.join(OUT, "shora.png"), optimize=True)
FLIP = '<g transform="translate(920 0) scale(-1 1)">%s</g>'
TYRE = '<path d="M266 %dV%d" stroke="#ff9f0a" stroke-width="13" stroke-linecap="round"/>'
for i, at in enumerate((474, 474, 1012, 1012)): t = TYRE % (at, at + 74); shape("kolo%d" % i, FLIP % t if i % 2 else t)
open(os.path.join(QML, "Places.js"), "w").write("// Vyrobeno: obrazky/vyrob.py. Kde na obrázku auta shora leží který díl\n.pragma library\nvar at = {\n" + ",\n".join('    "%s": [%d, %d]' % (n, *p) for n, p in places.items()) + "\n}\n")

# ---- písmo: Qt 5.1 neumí proměnlivá písma ani střední řezy, proto má každý řez vlastní jméno ----
for weight, family in ((400, "V60 Text"), (500, "V60 Stredni"), (600, "V60 Nadpis")):
    f = instancer.instantiateVariableFont(TTFont(os.path.join(HERE, "figtree.ttf")), {"wght": weight})
    for r in list(f["name"].names):
        if r.nameID in (1, 4, 6, 16): r.string = family.replace(" ", "") if r.nameID == 6 else family
        elif r.nameID in (2, 17): r.string = "Regular"
        elif r.nameID in (3,): r.string = family + " 1"
        elif r.nameID in (21, 22, 25): f["name"].removeNames(nameID=r.nameID)
    f["OS/2"].usWeightClass = 400; f["OS/2"].fsSelection = f["OS/2"].fsSelection & ~0x21 | 0x40; f["head"].macStyle = 0
    f.save(os.path.join(QML, "pismo%d.ttf" % weight))

# ---- číslice hodin: hotové obrázky ve velikosti, v jaké jsou vidět, všechny stejně široké. Qt by takhle velké písmo zvětšovalo z malého ----
def words(text, size, ls=0):
    """písmo 500 na řádku vysokém jako písmo samo: krytí 0 až 255 a šířka, o kterou se jde dál"""
    f = ImageFont.truetype(os.path.join(QML, "pismo500.ttf"), size * 4)
    w = round(f.getlength(text, features=["tnum"]) / 4 + ls)
    im = Image.new("L", ((w + 4) * 4, size * 4), 0)
    ImageDraw.Draw(im).text((8 + ls * 2, round(size * 4 * .85)), text, font=f, fill=255, anchor="ls", features=["tnum"])
    return im.resize((w + 4, size), Image.LANCZOS), w


for i, ch in enumerate("0123456789:"):
    a, w = words(ch, 168, -6)
    im = Image.new("RGBA", a.size, "#ffffff"); im.putalpha(a); im.save(os.path.join(OUT, "h%s.png" % (i if i < 10 else "x")), optimize=True)
    print("h%d: posun %d, obrázek %d" % (i, w, a.size[0]))

# ---- hodiny mezi budíky (dial.c): pozadí 640 x 384 jako Y a UV, v jakých chodí i mapa z iPhonu, a krytí číslic, dnů a měsíců. V okně displeje řidiče je z toho vidět 396 x 355 od 122, 20 ----
W, H, S = 396, 355, 1.5556
y, x = np.mgrid[0:H * 2, 0:W * 2] / 2. * S
hor = 392; t = np.clip(y / hor, 0, 1)[..., None] ** 1.8
im = c(TOP) * (1 - t) + c(SKY) * t
for k, col in enumerate(HILLS):
    a = np.clip((y - (hor - (74 - 44 * k) + ridge(x * 1.15 + 90 * k, k) * 1.25)) * 1.2, 0, 1)[..., None]
    im = im * (1 - a) + c(col) * a
im *= 1 - np.clip((y - 400) / 152, 0, 1)[..., None]
e = np.clip(np.minimum(x, W * S - x) / 120, 0, 1) * np.clip(y / 110, 0, 1); im *= (e * e * (3 - 2 * e))[..., None]
im += np.random.RandomState(1).normal(0, .9, im.shape[:2])[..., None] * (im.max(axis=2, keepdims=True) > 3)
small = Image.fromarray(np.clip(im, 0, 255).astype("uint8")).resize((W, H), Image.LANCZOS)
whole = Image.new("RGB", (640, 384)); whole.paste(small, (122, 20))
small.resize((190, 170), Image.LANCZOS).save(os.path.join(OUT, "nahled-hory.png"), optimize=True)      # 0.7.0: totéž pozadí pro náhled na stránce Mezi budíky
r, g, b = (np.asarray(whole, float)[..., i] for i in range(3))
Y = 16 + (65.738 * r + 129.057 * g + 25.064 * b) / 256
half = lambda v: v.reshape(192, 2, 320, 2).mean(axis=(1, 3))
U, V = (128 + half(v) / 256 for v in (-37.945 * r - 74.494 * g + 112.439 * b, 112.439 * r - 94.154 * g - 18.285 * b))
dial = np.round(Y).astype("uint8").tobytes() + np.round(np.stack([U, V], axis=2)).astype("uint8").tobytes()
assert len(dial) == 640 * 384 * 3 // 2
DAYS = "neděle pondělí úterý středa čtvrtek pátek sobota".split()
MONTHS = "ledna února března dubna května června července srpna září října listopadu prosince".split()
head, body = b"", b""
for text, size in [(ch, 95) for ch in "0123456789:"] + [(d + " ", 24) for d in DAYS] + [("%d. " % d, 24) for d in range(1, 32)] + [(m, 24) for m in MONTHS]:
    a, w = words(text, size, -3 if size == 95 else 0)
    head += struct.pack("<IHHHH", len(body), a.size[0], a.size[1], w, 0); body += a.tobytes()
open(os.path.join(OUT, "hodiny.raw"), "wb").write(dial + head + body)
print("hodiny.raw: %d obrázků, %d bajtů" % (len(head) // 12, len(dial + head + body)))
