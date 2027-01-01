// 0.8.0: motivy vzhledu a jejich barvy. Motiv 0, barva 0 je dosavadní vzhled (barvy z bývalého Theme.js) a platí po instalaci.
// Pořadí motivů ani barev se nesmí měnit, ukládá se číslo (značka set-theme: motiv v bitech 0 až 2, barva v bitech 3 až 5). Nové patří na konec.
// Tabulka barev je z návrhu motivů. Dopočtené jsou tmavší odstíny pro stisk (mix) a plochy karet u Klidu a Krajiny.
// Žádná průhledná barva: v autě (Qt 5.1 jednotky) byla plocha s barvou "#24ffffff" celá bílá.
// round: kolikrát se násobí zaoblení ploch. outline: tlačítka jsou jen obrys. amber: upozornění na nízký tlak, nesmí splývat s barvou motivu.
// clock: tloušťka výchozích hodin motivu (2 = 500, 0 = 300), tall: výška jejich číslic, cap: nejvyšší číslice jiného stylu, než se dotknou auta
.pragma library
function hex(n) { var s = Math.round(n).toString(16); return s.length < 2 ? "0" + s : s }
function mix(a, b, t) { var o = "#", i; for (i = 1; i < 7; i += 2) o += hex(parseInt(a.substr(i, 2), 16) * (1 - t) + parseInt(b.substr(i, 2), 16) * t); return o }
function classic(q) {
    return { wall: "#0d0f12", card: q.card, line: q.cline, down: q.down || mix(q.cline, "#ffffff", 0.13), faint: q.faint, dim: "#6f757c", text: "#ffffff", sub: "#c9d2dc", pale: "#c5ccd4",
             go: q.go || "#4a525c", goDown: q.go ? mix(q.go, "#ffffff", 0.13) : "#606a76", amber: "#ffb340", amberDown: "#d9962f", switched: "#248a4b", off: "#59616b", knobOn: "#ffffff", knobOff: "#ffffff", white: "#f4f6f8", whiteDown: "#cfd4d9", dark: "#0d1014",
             round: 1, outline: false, top: "#24282d", bottom: "#0a0b0d", says: "#262b32", accent: q.akc, rule: q.cline, clock: 2, tall: 118, cap: 190, car: q.auto, id: q.id }
}
function tiles(q) {
    var a = q.akc, d = mix(q.akc, "#000000", 0.18)
    return { wall: "#000000", card: "#232427", line: "#383a3e", down: "#64676c", faint: "#232427", dim: "#6f757c", text: "#f3f3f1", sub: "#a3a7ab", pale: "#a3a7ab",
             go: a, goDown: d, amber: "#ffd23f", amberDown: "#d6b035", switched: a, off: "#64676c", knobOn: "#000000", knobOff: "#f3f3f1", white: a, whiteDown: d, dark: "#000000",
             round: 0, outline: false, top: "#000000", bottom: "#000000", says: "#232427", accent: a, rule: "#383a3e", clock: 0, tall: 102, cap: 124, car: q.auto, id: q.id }
}
function soft(q, clock, tall, cap) {
    var d = mix(q.akc, "#000000", 0.18)
    return { wall: "#000000", card: "#000000", line: q.line, down: q.off, faint: mix(q.line, "#000000", 0.6), dim: q.off, text: q.tx, sub: q.dim, pale: q.dim,
             go: q.akc, goDown: d, amber: "#ffb340", amberDown: "#d9962f", switched: q.akc, off: q.line, knobOn: "#000000", knobOff: q.dim, white: q.akc, whiteDown: d, dark: "#000000",
             round: 1, outline: true, top: "#000000", bottom: "#000000", says: mix(q.line, "#000000", 0.45), accent: q.akc, rule: q.line, clock: clock, tall: tall, cap: cap, car: q.auto, id: q.id }
}
var charcoal = { id: "uhel", card: "#2c2f33", cline: "#4b4f54", faint: "#1b1d20", akc: "#30d158", auto: "seda", down: "#62666c" }
var softs = {
    denim: { id: "denim", tx: "#eef1f5", dim: "#a3aebf", off: "#667080", line: "#4a5568", akc: "#a9b5ca", ink: "#d3dae5", auto: "chladna" },
    dusk: { id: "soumrak", tx: "#ece7e0", dim: "#aaa59e", off: "#706c67", line: "#4f4a45", akc: "#dbc3a9", ink: "#e6d3bd", auto: "tepla" },
    pine: { id: "jehlici", tx: "#ebf1ed", dim: "#a1b0a6", off: "#65736a", line: "#45534b", akc: "#a3c2ae", ink: "#cfe0d5", auto: "seda" },
    dawn: { id: "usvit", tx: "#f2ebe9", dim: "#b5a8a5", off: "#766b69", line: "#574b49", akc: "#dbb2ab", ink: "#ead0cb", auto: "tepla" },
    ice: { id: "led", tx: "#f4f5f6", dim: "#abb1b6", off: "#6c7176", line: "#4c5156", akc: "#dfe5e9", ink: "#f4f5f6", auto: "seda" }
}
function calm(q) { return soft(q, 0, 96, 172) }      // 172: při 190 se Vysoké hodiny v Qt 5.1.1 dotkly střechy XC90
function land(q) { return soft(q, 2, 100, 160) }
// name, en: jméno česky a anglicky (tady, ne ve Words.js: „Původní“ tam už znamená lak auta); file: přípona souborů stránek; dir: složka ikon v img/m/ikony; tones: jména barev a barva puntíku; skins: barvy
var themes = [
    { name: "Původní", en: "Classic", file: "", dir: "puvodni", tones: [{ name: "Uhel", en: "Charcoal", dot: "#59616b" }, { name: "Denim", en: "Denim", dot: "#a9b5ca" }, { name: "Soumrak", en: "Dusk", dot: "#dbc3a9" }, { name: "Jehličí", en: "Pine", dot: "#a3c2ae" }],
      skins: [classic(charcoal), classic({ id: "denim", go: "#46546a", card: "#2a323d", cline: "#48525f", faint: "#191e25", akc: "#a9b5ca", auto: "chladna" }), classic({ id: "soumrak", go: "#5c5045", card: "#37312b", cline: "#574f47", faint: "#211d1a", akc: "#dbc3a9", auto: "tepla" }),
              classic({ id: "jehlici", go: "#42584c", card: "#27332d", cline: "#44544b", faint: "#181f1b", akc: "#a3c2ae", auto: "seda" })] },
    { name: "Dlaždice", en: "Tiles", file: "2", dir: "dlazdice", tones: [{ name: "Oranžová", en: "Orange", dot: "#f58a33" }, { name: "Denim", en: "Denim", dot: "#8fa5ca" }, { name: "Soumrak", en: "Dusk", dot: "#dbc3a9" }, { name: "Jehličí", en: "Pine", dot: "#8fb89e" }, { name: "Úsvit", en: "Dawn", dot: "#d9a298" }],
      skins: [tiles({ id: "oranzova", akc: "#f58a33", auto: "seda" }), tiles({ id: "denim", akc: "#8fa5ca", auto: "chladna" }), tiles({ id: "soumrak", akc: "#dbc3a9", auto: "tepla" }), tiles({ id: "jehlici", akc: "#8fb89e", auto: "seda" }), tiles({ id: "usvit", akc: "#d9a298", auto: "tepla" })] },
    { name: "Klid", en: "Calm", file: "3", dir: "klid", tones: [{ name: "Denim", en: "Denim", dot: "#a9b5ca" }, { name: "Soumrak", en: "Dusk", dot: "#dbc3a9" }, { name: "Jehličí", en: "Pine", dot: "#a3c2ae" }, { name: "Úsvit", en: "Dawn", dot: "#dbb2ab" }, { name: "Led", en: "Ice", dot: "#dfe5e9" }],
      skins: [calm(softs.denim), calm(softs.dusk), calm(softs.pine), calm(softs.dawn), calm(softs.ice)] },
    { name: "Krajina", en: "Landscape", file: "6", dir: "krajina", tones: [{ name: "Soumrak", en: "Dusk", dot: "#dbc3a9" }, { name: "Denim", en: "Denim", dot: "#a9b5ca" }, { name: "Jehličí", en: "Pine", dot: "#a3c2ae" }, { name: "Úsvit", en: "Dawn", dot: "#dbb2ab" }, { name: "Led", en: "Ice", dot: "#dfe5e9" }],
      skins: [land(softs.dusk), land(softs.denim), land(softs.pine), land(softs.dawn), land(softs.ice)] }
]
// každá sada barev ví, čí je: stránky tak čtou motiv, barvu i cesty k obrázkům z jedné hodnoty a při přepnutí nikdy nevidí půl starého a půl nového
function tag() { var n, t, th; for (n = 0; n < themes.length; n++) for (t = 0; t < themes[n].skins.length; t++) { th = themes[n].skins[t]; th.n = n; th.t = t; th.file = themes[n].file
    th.icons = "img/m/ikony/" + themes[n].dir + (n === 1 ? "/" : "/" + th.id + "/"); th.cars = "img/m/auta/" + th.car + "/"; th.scene = "img/m/krajina/" + th.id } }
tag();
function known(n) { return n > 0 && n < themes.length ? n : 0 }
function tone(n, t) { return t > 0 && t < themes[known(n)].tones.length ? t : 0 }
function pick(n, t) { return themes[known(n)].skins[tone(n, t)] }
function label(o, lang) { return lang === 1 ? o.en : o.name }
