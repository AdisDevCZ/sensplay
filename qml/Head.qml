// Horní řádek podstránky: zpět a nadpis
import QtQuick 2.0

Item {
    id: head
    property string title: ""
    property string to: "home"
    height: 76
    Press {
        objectName: "back"; width: 76; height: 76; radius: 38
        onTapped: if (head.to === "home") plane.goHome(); else plane.scr = head.to
        Image { anchors.centerIn: parent; source: "img/zpet.png" }
    }
    Say { x: 96; anchors.verticalCenter: parent.verticalCenter; text: head.title; weight: 6; font.pixelSize: 42 }
}
