// 0.8.0: číselník pro část „Pro vývojáře“ přes celou stránku Nastavení, neprůhledný (průhledné barvy jsou v autě bílé). Otevírá ho sedm ťuknutí na nadpis
import QtQuick 2.0

Rectangle {
    id: pad
    objectName: "devPad"
    property string typed: ""
    property int said: plane.devSaid
    visible: plane.devPad
    anchors.fill: parent; color: skin.wall
    MouseArea { anchors.fill: parent }         // nic pod ním se nedá stisknout
    onSaidChanged: { if (said === 1 && plane.devPad) { plane.devPad = false; plane.scr = "lab" } else if (said === 2) typed = "" }
    function key(d) { if (typed.length < 4) { plane.devSaid = 0; typed = typed + d; if (typed.length === 4) plane.command(56, 10000 + parseInt(typed, 10)) } }
    Say { x: 48; y: 40; text: plane.w("Pro vývojáře"); weight: 6; font.pixelSize: 42 }
    Say { objectName: "devVersion"; x: 48; y: 100; color: skin.sub; text: "SensPlay " + (plane.appVer >> 16) + "." + ((plane.appVer >> 8) & 255) + "." + (plane.appVer & 255) }
    Press { objectName: "devClose"; anchors.right: parent.right; anchors.rightMargin: 20; y: 28; width: 76; height: 76; radius: 38; kind: 1; onTapped: plane.devPad = false; Rectangle { anchors.centerIn: parent; width: 30; height: 4; radius: 2; rotation: 45; color: skin.text } Rectangle { anchors.centerIn: parent; width: 30; height: 4; radius: 2; rotation: -45; color: skin.text } }
    Row {
        anchors.horizontalCenter: parent.horizontalCenter; y: 176; spacing: 28
        Repeater { model: 4; Rectangle { objectName: "devDot" + index; width: 28; height: 28; radius: 14; color: index < pad.typed.length ? skin.white : skin.line } }
    }
    Say { objectName: "devSays"; anchors.horizontalCenter: parent.horizontalCenter; y: 226; color: skin.sub; text: plane.devSaid === 2 ? plane.w("Kód nesedí.") : plane.w("Zadej kód.") }
    Grid {
        anchors.horizontalCenter: parent.horizontalCenter; y: 290; columns: 3; spacing: 16
        Repeater {
            model: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "", "0", "<"]
            Press {
                quick: true
                objectName: modelData === "<" ? "devBack" : "devKey" + modelData
                width: 150; height: 110; radius: 32; visible: modelData !== ""
                onTapped: if (modelData === "<") pad.typed = pad.typed.slice(0, -1); else pad.key(modelData)
                Say { anchors.centerIn: parent; visible: modelData !== "<"; text: modelData; weight: 5; font.pixelSize: 44 }
                Image { anchors.centerIn: parent; visible: modelData === "<"; source: modelData === "<" ? "img/zpet.png" : "" }
            }
        }
    }
}
