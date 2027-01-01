// 0.7.2: hodiny ve zvoleném písmu, tloušťce, velikosti a barvě (úvodní stránka a dlaždice). Dnešní vzhled kreslí dál obrázky číslic, tohle jen ostatní.
// Každá číslice má stejně široké místo a stojí v jeho středu, takže se hodiny při změně času nehýbou. Míry: Faces.js (obrazky/styl.py)
import QtQuick 2.0
import "Faces.js" as F

Item {
    id: face
    property bool tile: false
    property int tall: 48                          // 0.8.0: výška číslic v dlaždici; motivy ji mají větší
    property int look: plane.clockMid
    property bool old: look === 80                 // 0.8.0: výchozí styl jsou v motivech hodiny motivu: dnešní písmo v jeho tloušťce a velikosti. V původním vzhledu kreslí 80 obrázky a sem se nedojde
    property string time: plane.clockText
    property string key: old ? "dnesni" : F.names[look & 7]
    property int wi: old ? skin.now.clock : (look >> 3) & 7
    property real st: F.m[key].step[wi]
    property real co: F.m[key].colon[wi]
    property real hh: F.m[key].h[wi]
    // výška číslic: úvodní stránka 92, 118, 146 a nejvýš 600 na šířku; dlaždice vždy 48 jako dosud. Vysoké písmo o 30 % víc
    // 0.8.0: motiv má strop (skin.now.cap), aby se číslice nedotkly auta; v dlaždici motivu je výška vždy jeho (vysoké písmo bez přídavku)
    property real want: tile ? tall * (skin.theme === 0 && (look & 7) === 3 ? 1.3 : 1) : old ? skin.now.tall : Math.min([92, 118, 146][(look >> 6) & 3] * ((look & 7) === 3 ? 1.3 : 1), skin.now.cap)
    property int em: Math.floor(Math.min(want / hh, (tile ? 230 * tall / 48 : 600) / (4 * st + co)))
    property int high: Math.round(em * hh)
    width: Math.ceil(em * (4 * st + co)); height: high
    FontLoader { id: cut; source: "hodiny/" + face.key + "-" + F.weights[face.wi] + ".ttf" }
    // řádek písma je vyšší než číslice: neviditelná číslice řekne, kde má účaří, a řádek se posadí tak, aby účaří bylo na spodku hodin
    Text { id: probe; visible: false; text: "0"; font.family: cut.status === FontLoader.Ready ? cut.name : plane.face(5); font.pixelSize: face.em }
    Item {
        y: face.high - probe.baselineOffset; width: face.width; height: probe.height
        Repeater {
            model: 5
            Text {
                objectName: "digit" + index
                x: face.em * (index < 3 ? index * face.st : (index - 1) * face.st + face.co)
                width: face.em * (index === 2 ? face.co : face.st)
                horizontalAlignment: Text.AlignHCenter
                text: face.time.charAt(index)
                color: !face.old && ((face.look >> 8) & 7) > 0 ? plane.clockInks[(face.look >> 8) & 7] : skin.text      // 0.8.0: zvolená barva hodin má přednost před barvou motivu
                font.family: probe.font.family      // kdyby se řez nenačetl, zůstanou hodiny vidět v písmu aplikace
                font.pixelSize: face.em
            }
        }
    }
}
