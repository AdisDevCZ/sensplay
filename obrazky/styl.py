#!/usr/bin/env python3
"""0.7.2: styl hodin. Z třiceti řezů (šest písem OFL, pět tlouštěk, jen číslice a dvojtečka, obrazky/pisma-hodin/) vyrobí

  qml/hodiny/<písmo>-<tloušťka>.ttf   řez s vlastním jménem rodiny: Qt 5.1 jednotky neumí proměnlivá písma ani střední řezy
  qml/hodiny/<písmo>-<tloušťka>.bin   krytí číslic pro displej řidiče (dial.c) ve třech velikostech: 3 x 11 záhlaví po 12 bajtech a za nimi body
  qml/Faces.js                        míry písem pro stránku

Míry (miry.json, v em): step je šířka místa číslice, colon dvojtečky, h výška číslic, tr o kolik se k sobě stahují. Vše počítá jako ukázka,
kterou majitel 31. 12. 2026 viděl: výška číslic 92/118/146 na středním displeji do šířky 600, 52/66,5/86 mezi budíky do šířky 372,
vysoké písmo o 30 % víc."""
import json, os, struct
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "pisma-hodin"); QML = os.path.join(HERE, "..", "qml"); OUT = os.path.join(QML, "hodiny")
M = json.load(open(os.path.join(SRC, "miry.json")))["F"]
FACES = ["dnesni", "oble", "patkove", "vysoke", "technicke", "siroke"]; WEIGHTS = [300, 400, 500, 700, 900]
DIAL = [52, 66.5, 86]; DIAL_WIDE = 372; PAD = 6                    # PAD: řádků nad číslicemi a pod účařím v každém obrázku (přetahy oblých číslic)
os.makedirs(OUT, exist_ok=True)


def thin(path):
    """Qt 5.1 kreslí velká písmena ze zmenšené předlohy (vysoké 54 bodů) a zvětšuje ji: velké číslice pak mají hranaté oblouky a u Širokého písma někdy tečku u rohu.
    U písma s tenkými tahy bere předlohu dvojnásobnou, a pozná ho podle písmene O. Proto je v každém řezu tenké obdélníkové O, které se nikde nekreslí.
    Nález a úprava: vlákno „Odladit polohu grafiky bez auta“ v Qt 5.1.1 (0.7.2/snimky-qt51/hladke-pismo/hladke.py), tady beze změny. Číslice, šířky a výška řádku zůstávají."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    t = TTFont(path); g = t["glyf"]; z = g[t.getBestCmap()[ord("0")]]; u = t["head"].unitsPerEm; s = u * 0.022
    x0, y0, x1, y1 = u * .08, 0, u * .48, z.yMax * .9; pen = TTGlyphPen(None)
    for a, b, c, d, r in ((x0, y0, x1, y1, 0), (x0 + s, y0 + s, x1 - s, y1 - s, 1)):
        q = [(a, b), (a, d), (c, d), (c, b)]; q = q[::-1] if r else q
        q = [(round(x), round(y)) for x, y in q]; pen.moveTo(q[0]); [pen.lineTo(v) for v in q[1:]]; pen.closePath()
    n = "O_tenke"; t.setGlyphOrder(t.getGlyphOrder() + [n]); g[n] = pen.glyph(); t["hmtx"][n] = (round(u * .56), round(x0))
    for c in t["cmap"].tables: c.cmap[ord("O")] = n
    t.save(path)

total = 0
for fi, k in enumerate(FACES):
    for wi, w in enumerate(WEIGHTS):
        name = "%s-%d" % (k, w); family = "V60 H %s %d" % (k, w)
        f = TTFont(os.path.join(SRC, name + ".ttf"))
        for r in list(f["name"].names): f["name"].removeNames(nameID=r.nameID)
        for i, s in ((1, family), (2, "Regular"), (3, family + " 1"), (4, family), (6, family.replace(" ", ""))): f["name"].setName(s, i, 3, 1, 0x409); f["name"].setName(s, i, 1, 0, 0)
        # Místo každé číslice je v řezu přesně tak široké, jak ji hodiny kladou (číslice v jeho středu), a řádek jen tak vysoký jako číslice s přetahy:
        # stránka pak klade pět znaků vedle sebe bez přesahů a nic kolem hodin nezabírá místo navíc
        m = M[k]; upm = f["head"].unitsPerEm; cmap = f.getBestCmap(); glyf = f["glyf"]
        for ch in "0123456789:":
            g = cmap[ord(ch)]; adv, lsb = f["hmtx"][g]; new = round((m["colon" if ch == ":" else "step"][wi] - m["tr"][wi]) * upm); dx = (new - adv) // 2
            if glyf[g].isComposite():
                for part in glyf[g].components: part.x += dx
            else: glyf[g].coordinates.translate((dx, 0))
            glyf[g].recalcBounds(glyf); f["hmtx"][g] = (new, glyf[g].xMin)
            assert glyf[g].xMin >= 0 and glyf[g].xMax <= new, (name, ch, glyf[g].xMin, glyf[g].xMax, new)      # číslice se do svého místa vejde celá
        for t in ("GPOS", "GSUB", "kern"):
            if t in f: del f[t]
        up = max(glyf[cmap[ord(c)]].yMax for c in "0123456789:") + round(.02 * upm); down = max(0, -min(glyf[cmap[ord(c)]].yMin for c in "0123456789:")) + round(.02 * upm)
        f["hhea"].ascent = up; f["hhea"].descent = -down; f["hhea"].lineGap = 0; f["hhea"].advanceWidthMax = max(f["hmtx"][cmap[ord(c)]][0] for c in "0123456789:")
        o = f["OS/2"]; o.sTypoAscender = up; o.sTypoDescender = -down; o.sTypoLineGap = 0; o.usWinAscent = up; o.usWinDescent = down
        f["OS/2"].usWeightClass = 400; f["OS/2"].fsSelection = f["OS/2"].fsSelection & ~0x21 | 0x40; f["head"].macStyle = 0
        f.save(os.path.join(OUT, name + ".ttf"))
        thin(os.path.join(OUT, name + ".ttf"))
        st = m["step"][wi] - m["tr"][wi]; co = m["colon"][wi] - m["tr"][wi]; h = m["h"][wi]
        head, body = b"", b""
        for s in range(3):
            fs = min(DIAL[s] * (1.3 if fi == 3 else 1) / h, DIAL_WIDE / (4 * st + co)); tall = round(fs * h)
            font = ImageFont.truetype(os.path.join(SRC, name + ".ttf"), fs * 4)
            for ch in "0123456789:":
                step = round(fs * (co if ch == ":" else st)); wide = step + 4
                im = Image.new("L", (wide * 4, (tall + 2 * PAD) * 4), 0)
                ImageDraw.Draw(im).text((wide * 2, (tall + PAD) * 4), ch, font=font, fill=255, anchor="ms")
                box = im.getbbox()
                assert box and box[0] > 0 and box[1] > 0 and box[2] < im.width and box[3] < im.height, (name, s, ch, box)      # nic neuřízlé
                im = im.resize((wide, tall + 2 * PAD), Image.LANCZOS)
                head += struct.pack("<IHHHH", len(body), wide, tall + 2 * PAD, step, tall); body += im.tobytes()
            assert 4 * round(fs * st) + round(fs * co) <= DIAL_WIDE + 2, (name, s)
        open(os.path.join(OUT, name + ".bin"), "wb").write(head + body); total += len(head + body)
open(os.path.join(QML, "Faces.js"), "w").write("// Vyrobeno: obrazky/styl.py. Míry písem hodin v em: místo číslice, místo dvojtečky, výška číslic\n.pragma library\nvar names = %s\nvar weights = %s\nvar m = %s\n" % (
    json.dumps(FACES), json.dumps(WEIGHTS), json.dumps({k: {"step": [round(M[k]["step"][i] - M[k]["tr"][i], 4) for i in range(5)], "colon": [round(M[k]["colon"][i] - M[k]["tr"][i], 4) for i in range(5)], "h": M[k]["h"]} for k in FACES})))
print("30 řezů, krytí pro budíky %d bajtů" % total)
