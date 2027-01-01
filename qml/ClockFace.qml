// 0.7.2: hodiny ve zvoleném písmu, tloušťce, velikosti a barvě (úvodní stránka a dlaždice). Dnešní vzhled kreslí dál obrázky číslic, tohle jen ostatní.
// Každá číslice má stejně široké místo a stojí v jeho středu, takže se hodiny při změně času nehýbou. Míry: Faces.js (obrazky/styl.py)
import QtQuick 2.0
import "Faces.js" as F

Item {
    id: face
    property bool tile: false
    property int look: plane.clockMid
    property string time: plane.clockText
    property string key: F.names[look & 7]
    property int wi: (look >> 3) & 7
    property real st: F.m[key].step[wi]
    property real co: F.m[key].colon[wi]
    property real hh: F.m[key].h[wi]
    // výška číslic: úvodní stránka 92, 118, 146 a nejvýš 600 na šířku; dlaždice vždy 48 jako dosud. Vysoké písmo o 30 % víc
    property int em: Math.floor(Math.min((tile ? 48 : [92, 118, 146][(look >> 6) & 3]) * ((look & 7) === 3 ? 1.3 : 1) / hh, (tile ? 230 : 600) / (4 * st + co)))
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
                color: plane.clockInks[(face.look >> 8) & 7]
                font.family: probe.font.family      // kdyby se řez nenačetl, zůstanou hodiny vidět v písmu aplikace
                font.pixelSize: face.em
            }
        }
    }
}
