// 0.7.2: nabídka stylu hodin, vyjede po ťuknutí na hodiny na úvodní stránce. Podle ukázky z 31. 12. 2026: písmo, tloušťka, velikost, barva
// a kde to platí (všude, jen na téhle stránce, jen mezi budíky). Bez průhledných ploch: v autě je taková plocha bílá
import QtQuick 2.0
import "Faces.js" as F

Rectangle {
    id: sheet
    property int look: plane.clockPlace === 2 ? plane.clockDim : plane.clockMid      // co nabídka právě mění
    property int wi: (look >> 3) & 7
    width: 748; height: 566; radius: 36 * skin.round; color: skin.card
    MouseArea { anchors.fill: parent }             // dotyky nepropadnou na ikony pod nabídkou
    Say { x: 28; y: 26; text: plane.w("Hodiny"); weight: 6; font.pixelSize: 32 }
    Repeater {
        model: [plane.w("Všude"), plane.w("Jen tady"), plane.w("Mezi budíky")]
        Press {
            objectName: "clockPlace" + index
            x: [178, 304, 454][index]; y: 18; width: [118, 142, 178][index]; height: 60; radius: 24
            kind: plane.clockPlace === index ? 2 : 1; normal: plane.clockPlace === index ? skin.white : skin.line; pressed: plane.clockPlace === index ? skin.whiteDown : skin.down
            onTapped: plane.clockWhere(index)
            Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 24; color: plane.clockPlace === index ? skin.dark : skin.text }
        }
    }
    Press {
        objectName: "clockClose"
        x: 668; y: 18; width: 60; height: 60; radius: 30; kind: 1
        onTapped: plane.clockSheet = false
        Rectangle { anchors.centerIn: parent; width: 30; height: 4; radius: 2; rotation: 45; color: skin.text }
        Rectangle { anchors.centerIn: parent; width: 30; height: 4; radius: 2; rotation: -45; color: skin.text }
    }
    Repeater {
        model: [plane.w("Dnešní"), plane.w("Oblé"), plane.w("Patkové"), plane.w("Vysoké"), plane.w("Technické"), plane.w("Široké")]
        Press {
            id: one
            objectName: "clockFont" + index
            property bool on: (sheet.look & 7) === index
            property string key: F.names[index]
            x: 20 + Math.round(118.8 * index); y: 94; width: 114; height: 112; radius: 24
            kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
            onTapped: plane.clockChoose(0, index)
            FontLoader { id: cut; source: one.key ? "hodiny/" + one.key + "-" + F.weights[sheet.wi] + ".ttf" : "" }      // dokud jméno není, nic nehledat (Qt 5.1 jinak zapíše varování o souboru „-500.ttf“)
            Text {
                anchors.horizontalCenter: parent.horizontalCenter; anchors.baseline: parent.top; anchors.baselineOffset: 66
                text: "12"; color: one.on ? skin.dark : skin.text
                font.family: cut.status === FontLoader.Ready ? cut.name : plane.face(5)
                font.pixelSize: Math.floor(Math.min(48 / F.m[one.key].h[sheet.wi], 88 / (2 * F.m[one.key].step[sheet.wi])))
            }
            Say { anchors.horizontalCenter: parent.horizontalCenter; y: 76; text: modelData; font.pixelSize: 19; color: one.on ? skin.dark : skin.text }
        }
    }
    Say { x: 28; y: 240; text: plane.w("Tloušťka"); color: skin.sub; font.pixelSize: 24 }
    Item {
        objectName: "clockWeight"
        x: 200; y: 222; width: 494; height: 66
        Rectangle { x: 26; y: 27; width: 444; height: 12; radius: 6; color: skin.line }
        Repeater { model: 5; Rectangle { x: 22 + 111 * index; y: 29; width: 8; height: 8; radius: 4; color: skin.sub } }
        Rectangle { objectName: "clockKnob"; x: 1 + 111 * sheet.wi; y: 8; width: 50; height: 50; radius: 25; color: skin.text }
        MouseArea {
            anchors.fill: parent
            function at(x) { var w = Math.max(0, Math.min(4, Math.round((x - 26) / 111))); if (w !== sheet.wi) plane.clockChoose(1, w) }
            onPressed: at(mouse.x)
            onPositionChanged: at(mouse.x)
        }
    }
    Say { x: 28; y: 314; text: plane.w("Velikost"); color: skin.sub; font.pixelSize: 24 }
    Repeater {
        model: [plane.w("Malé"), plane.w("Střední"), plane.w("Velké")]
        Press {
            objectName: "clockSize" + index
            property bool on: ((sheet.look >> 6) & 3) === index
            x: 178 + 186 * index; y: 300; width: 178; height: 60; radius: 24
            kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
            onTapped: plane.clockChoose(2, index)
            Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 24; color: parent.on ? skin.dark : skin.text }
        }
    }
    Say { x: 28; y: 396; text: plane.w("Barva hodin"); color: skin.sub; font.pixelSize: 24 }
    Repeater {
        model: 8
        Item {
            x: 174 + 70 * index; y: 372; width: 68; height: 80
            Rectangle { visible: ((sheet.look >> 8) & 7) === index; anchors.centerIn: parent; width: 64; height: 64; radius: 32; color: skin.text }
            Rectangle { visible: ((sheet.look >> 8) & 7) === index; anchors.centerIn: parent; width: 56; height: 56; radius: 28; color: skin.card }
            Rectangle { anchors.centerIn: parent; width: 46; height: 46; radius: 23; color: plane.clockInks[index] }
            MouseArea { objectName: "clockInk" + index; anchors.fill: parent; onClicked: plane.clockChoose(3, index) }
        }
    }
    Press {
        objectName: "clockReset"
        x: 178; y: 462; width: 550; height: 56; radius: 24; kind: 1
        onTapped: plane.clockReset()
        Say { anchors.centerIn: parent; text: plane.w("Vrátit původní vzhled"); weight: 5; font.pixelSize: 24 }
    }
}
