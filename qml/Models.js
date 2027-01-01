// Auta na úvodním obrázku: soubor v img/modely a kde na úvodní stránce leží (x, y, šířka, výška). V dlaždici je týž soubor zmenšený.
// Číslo 0 je základní auto (uvod.png, průhledné okolí) s vrstvami laku a kol. Pořadí se nesmí měnit, ukládá se číslo. Nový model patří na konec
.pragma library
var models = [
    { file: "", name: "Základní", at: [0, 0, 0, 0] },
    { file: "v60", name: "V60", at: [40, 313, 669, 289] },
    { file: "s60", name: "S60", at: [40, 316, 669, 286] },
    { file: "v90", name: "V90", at: [40, 367, 671, 235] },
    { file: "s90", name: "S90", at: [40, 368, 669, 234] },
    { file: "xc60", name: "XC60", at: [40, 341, 675, 261] },
    { file: "xc90", name: "XC90", at: [40, 280, 672, 322] },
    { file: "xc40", name: "XC40", at: [40, 280, 671, 322] }
]
// Číslo, které stránka nezná, je základní obrázek
function known(n) { return n > 0 && n < models.length ? n : 0 }
// Pozadí za autem, pod každým autem stejné. Černá nemá soubor, jen plochu. Pořadí se nesmí měnit, ukládá se číslo
var scenes = [
    { file: "prazdno", name: "Hory" },
    { file: "", name: "Černá" },
    { file: "studio", name: "Studio" },
    { file: "zare", name: "Polární záře" }
]
function knownScene(n) { return n > 0 && n < scenes.length ? n : 0 }
function scene(n, tile) { var s = scenes[knownScene(n)]; return s.file ? "img/" + s.file + (tile ? "-dlazdice.png" : ".png") : "" }
// Auto je v dlaždici menší a jinde: měřítka a místa z wallpaper() v obrazky/vyrob.py
var small = 0.83 / 1.06
function place(n, tile) { var a = models[n].at; return tile ? [160 + (a[0] + 22) * small, 132 + (a[1] - 225) * small, a[2] * small, a[3] * small] : a }
