#!/usr/bin/env python3
"""Vlastní neutrální auto pro testera, který obrázek nepošle: kombi z boku, předkem doleva, bez značky a bez předlohy. auto.png 1496 x 800 bez pozadí.
  python neutralni_auto.py auto.png        potřebuje: pip install pillow resvg_py"""
import io, sys
import resvg_py
from PIL import Image, ImageFilter

G = 690                                                      # zem
TOP = "M118 500C136 472 168 458 214 448C300 428 392 420 478 410C552 356 620 312 694 294C760 280 960 276 1096 286C1196 296 1290 356 1352 412C1378 424 1390 448 1392 486"
BODY = TOP + "C1396 530 1394 566 1386 592C1382 606 1372 612 1354 612H146C126 612 116 604 112 588C104 556 106 524 118 500Z"
GLASS = "M532 410C590 364 646 328 704 314C760 302 950 298 1078 306C1160 312 1222 344 1272 382C1280 390 1274 396 1262 397L548 418C530 419 524 416 532 410Z"
wheel = lambda x: ('<circle cx="{0}" cy="590" r="100" fill="#050608"/><circle cx="{0}" cy="590" r="99" fill="none" stroke="#2b3138" stroke-width="2"/><circle cx="{0}" cy="590" r="72" fill="#101418"/><circle cx="{0}" cy="590" r="72" fill="none" stroke="#59636e" stroke-width="3"/>'
                   + "".join('<path d="M%d 582L%d 522H%dL%d 582Z" fill="#4a535d" transform="rotate(%d {0} 590)"/>' % (x - 5, x - 10, x + 10, x + 5, k * 72 + d) for k in range(5) for d in (-11, 11))
                   + '<circle cx="{0}" cy="590" r="13" fill="#59636e"/>').format(x)
CAR = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1496" height="800" viewBox="0 0 1496 800"><defs>
<linearGradient id="b" x1="0" y1="280" x2="0" y2="612" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#5a6570"/><stop offset=".34" stop-color="#3a434c"/><stop offset=".5" stop-color="#46505a"/><stop offset=".6" stop-color="#252b32"/><stop offset="1" stop-color="#0e1114"/></linearGradient>
<linearGradient id="g" x1="0" y1="300" x2="0" y2="418" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#232a31"/><stop offset="1" stop-color="#090b0e"/></linearGradient>
<linearGradient id="e" x1="110" y1="0" x2="1392" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#aeb9c4" stop-opacity=".2"/><stop offset=".45" stop-color="#e6edf4"/><stop offset="1" stop-color="#aeb9c4" stop-opacity=".25"/></linearGradient>
<linearGradient id="l" x1="300" y1="0" x2="1390" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#cfd9e3" stop-opacity="0"/><stop offset=".5" stop-color="#cfd9e3" stop-opacity=".55"/><stop offset="1" stop-color="#cfd9e3" stop-opacity="0"/></linearGradient>
<clipPath id="c"><path d="{BODY}"/></clipPath></defs>
<path d="{BODY}" fill="url(#b)"/>
<g clip-path="url(#c)"><path d="M250 470C600 446 1000 440 1390 452" fill="none" stroke="url(#l)" stroke-width="4"/><path d="M470 560C700 548 900 548 1030 556" fill="none" stroke="url(#l)" stroke-width="3" opacity=".5"/>
<circle cx="352" cy="590" r="114" fill="#050608"/><circle cx="1140" cy="590" r="114" fill="#050608"/>
<path d="M112 512L236 474" stroke="#f1f6fb" stroke-width="7" stroke-linecap="round"/><path d="M1340 462L1400 470" stroke="#c4414b" stroke-width="7" stroke-linecap="round"/></g>
<path d="{GLASS}" fill="url(#g)"/><path d="{GLASS}" fill="none" stroke="#7d8894" stroke-width="2"/>
<path d="M828 303L814 409M1076 306L1100 402" stroke="#050608" stroke-width="12"/>
<path d="M556 420C552 480 556 540 572 580M814 412C820 470 820 540 814 580M1100 404C1102 438 1086 462 1060 484" fill="none" stroke="#0a0c0f" stroke-width="2.5"/>
<path d="M578 414C576 394 590 384 616 385C632 387 636 402 630 413Z" fill="#3d4650" stroke="#7d8894" stroke-width="1.5"/>
<path d="{TOP}" fill="none" stroke="url(#e)" stroke-width="3.5" stroke-linecap="round"/>
{wheel(352)}{wheel(1140)}</svg>'''
draw = lambda t: Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=t)))).convert("RGBA")
car = draw(CAR)
shade = draw(f'<svg xmlns="http://www.w3.org/2000/svg" width="1496" height="800"><ellipse cx="746" cy="{G - 4}" rx="640" ry="20" fill="#000"/></svg>').filter(ImageFilter.GaussianBlur(14))
mirror = car.transpose(Image.FLIP_TOP_BOTTOM).transform(car.size, Image.AFFINE, (1, 0, 0, 0, 1, 800 - 2 * G)).filter(ImageFilter.GaussianBlur(2))
fade = Image.new("L", (1, 800)); fade.putdata([int(255 * .26 * max(0, 1 - (y - G) / 100) ** 1.6) if y > G else 0 for y in range(800)])
a = Image.composite(mirror.getchannel("A"), Image.new("L", car.size), Image.new("L", car.size, 255)); f = fade.resize(car.size)
mirror.putalpha(Image.frombytes("L", car.size, bytes(p * q // 255 for p, q in zip(a.tobytes(), f.tobytes()))))
out = Image.alpha_composite(Image.alpha_composite(shade, mirror), car); out.save(sys.argv[1], optimize=True); print(sys.argv[1])
