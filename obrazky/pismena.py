#!/usr/bin/env python3
"""Vyrobí qml/img/pismena*.bin: písmena pro skladbu mezi budíky (řádek pod mapou a velká skladba místo hodin). Tam nekreslí Qt, ale aplikace sama, bod po bodu (strip.c).
  python obrazky/pismena.py        potřebuje: pip install pillow fonttools

Soubor: "PSM1", výška řádku, počet znaků (po 16 bitech), pak za každý znak kód (16 bitů), posun k dalšímu znaku (8), přesah (8) a místo jeho bodů
v souboru (32), seřazeno podle kódu; pak body, řádek po řádku, bajt krytí na bod. Přesah: horní čtyři bity říkají, o kolik bodů obrázek znaku začíná
vlevo před jeho místem, dolní čtyři, o kolik končí vpravo za posunem; obrázek je tedy široký vlevo + posun + vpravo. Do 0.7.0 (první sestavení) byl
obrázek široký jen jako posun a háček u ď a ľ, který sahá nad další písmeno, se ořízl. Písmo je Figtree (OFL, viz OFL.txt)."""
import os, struct
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__)); QML = os.path.join(HERE, "..", "qml")
NOTE = 0xE000                                      # nota před názvem skladby: vlastní znak, v písmu není


def note(height, scale):
    """nota jako znak: tvar a poměry z návrhu řádku (nahled/nastroje/dimv.py, nota()), 15 x 17 bodů při scale 1, svisle na střed řádku"""
    K = 8; w = round(16 * scale) + 1; im = Image.new("L", (w * K, height * K)); d = ImageDraw.Draw(im)
    q = lambda v: v * scale * K; Y = (height - 16.4 * scale) / 2 * K + q(.4); t = max(1, round(q(1.9)))
    d.ellipse((0, Y + q(11), q(6), Y + q(16)), fill=255); d.ellipse((q(9), Y + q(9), q(15), Y + q(14)), fill=255)
    d.line((q(5.2), Y + q(13), q(5.2), Y + q(2.6)), fill=255, width=t); d.line((q(14.2), Y + q(11), q(14.2), Y + q(.6)), fill=255, width=t)
    d.polygon([(q(4.3), Y + q(2)), (q(15.1), Y + q(-.4)), (q(15.1), Y + q(3.6)), (q(4.3), Y + q(6))], fill=255)
    return im.resize((w, height), Image.LANCZOS)


def make(name, weight, size, height, top, scale):
    face = os.path.join(QML, "pismo%d.ttf" % weight); font = ImageFont.truetype(face, size)
    codes = sorted(c for c in TTFont(face).getBestCmap() if 32 <= c < 0xE000 and c != 0xAD) + [NOTE]
    table, dots, cut = b"", b"", []
    at = 8 + 8 * len(codes)
    for c in codes:
        if c == NOTE: im = note(height, scale); w = im.size[0]
        else:
            w = max(1, min(120, round(font.getlength(chr(c)))))
            box = font.getbbox(chr(c)); left = max(0, -box[0]); right = max(0, box[2] - w)
            mark = 0x300 <= c < 0x370                  # samostatná znaménka stojí celá před svým místem; z názvů skladeb přicházejí už složená s písmenem
            if (left > 15 or right > 15) and not mark: raise SystemExit("%s: znak %04X přesahuje o víc než 15 bodů" % (name, c))
            left, right = min(left, 15), min(right, 15)
            im = Image.new("L", (left + w + right, height)); ImageDraw.Draw(im).text((left, top), chr(c), font=font, fill=255)
            # nic se nesmí oříznout, ani nahoře a dole: totéž písmeno na velké ploše musí mít stejně inkoustu
            whole = Image.new("L", (w + 200, height + 200)); ImageDraw.Draw(whole).text((100, 100 + top), chr(c), font=font, fill=255)
            if whole.crop((100 - left, 100, 100 + w + right, 100 + height)).tobytes() != im.tobytes() or sum(whole.tobytes()) != sum(im.tobytes()): cut.append(c) if not mark else None
        table += struct.pack("<HBBI", c, w, (left << 4 | right) if c != NOTE else 0, at + len(dots)); dots += im.tobytes()
    open(os.path.join(QML, "img", name), "wb").write(b"PSM1" + struct.pack("<HH", height, len(codes)) + table + dots)
    print("%s: %d znaků, %d bajtů" % (name, len(codes), 8 + len(table) + len(dots)))
    if cut: raise SystemExit("%s: oříznuté znaky: %s" % (name, " ".join("%04X %s" % (c, chr(c)) for c in cut)))


# řádek pod mapou: název středním řezem, interpret obyčejným, oba 21; velká skladba místo hodin: název 40, interpret 24
make("pismena.bin", 500, 21, 28, 2, 1)
make("pismena-4.bin", 400, 21, 28, 2, 1)
make("pismena-40.bin", 600, 40, 52, 3, 2.2)
make("pismena-24.bin", 400, 24, 32, 2, 1)
# tatáž nota jako obrázek pro náhled na stránce Mezi budíky
a = note(28, 1); im = Image.new("RGBA", a.size, "#c5ccd4"); im.putalpha(a); im.crop(im.getbbox()).save(os.path.join(QML, "img", "nahled-nota.png"), optimize=True)
