// Dlaždice na ploše auta. Horních freeY - safeY řádků kryje lišta auta a dotyky v nich bere jednotka
import QtQuick 2.0
import "Models.js" as M
import "Theme.js" as T

Item {
    id: tile
    property int covered: Math.max(0, plane.freeY - plane.safeY)
    Rectangle { width: 748; height: 576; anchors.bottom: parent.bottom; color: "#000000"; visible: M.scene(plane.scene, true) === "" }
    Image { objectName: "tileScene"; source: M.scene(plane.scene, true); width: 748; height: 576; anchors.bottom: parent.bottom; CarPicture { tile: true } }
    MouseArea { objectName: "tileArea"; anchors.fill: parent; onClicked: plane.toFull() }
    // 0.6.1: hodiny i v dlaždici pod datem, stejné číslice jako na úvodní stránce, zmenšené tak, aby se vešly vlevo od auta
    Row {
        objectName: "tileClock"
        visible: !plane.trouble && plane.clock >= 0
        x: 24; y: tile.covered + 60; spacing: -2
        Repeater { model: 5; Image { width: index === 2 ? 18 : 42; height: 68; smooth: true; source: index === 2 ? "img/hx.png" : "img/h" + (plane.clockText.charAt(index) || "0") + ".png" } }
    }
    Say { objectName: "tileDate"; visible: !plane.trouble && text !== ""; x: 28; y: tile.covered + 14; text: plane.dateText; weight: 5; color: T.pale; font.pixelSize: 34 }
    Rectangle {
        visible: plane.trouble; x: 20; y: tile.covered + 12; width: 708; height: words.height + 32; radius: 24; color: "#262b32"
        Say { id: words; objectName: "tileSays"; x: 24; y: 16; width: 660; text: plane.says; wrapMode: Text.WordWrap }
    }
    CarPlayButton {
        objectName: "tileCarPlay"
        x: 20; width: 708; height: 104
        anchors.bottom: parent.bottom; anchors.bottomMargin: 20
        onTapped: { plane.openCarPlay(); plane.toFull() }
    }
}
