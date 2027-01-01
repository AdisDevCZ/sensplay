// 0.8.0: dlaždice na ploše auta pro motivy Dlaždice, Klid a Krajina. Míry: návrh motivů.
// Horních freeY - safeY řádků kryje lišta auta a dotyky v nich bere jednotka; pruh je ale vidět a datum s hodinami patří do něj (fotka 0.7.0 z auta), jako v Tile.qml
import QtQuick 2.0

Item {
    id: tile
    property int covered: Math.max(0, plane.freeY - plane.safeY)
    property int textY: covered >= 150 ? 36 : covered + 14
    property bool ready: plane.car === 2
    property bool flat: skin.theme === 1
    Item {
        width: 748; height: 576; anchors.bottom: parent.bottom
        Rectangle { anchors.fill: parent; color: skin.wall }
        Image { objectName: "tileScene"; source: skin.now.n === 3 ? skin.now.scene + "-dlazdice.png" : "" }
        Rectangle { visible: skin.theme === 2; y: 388; width: 748; height: 2; color: skin.line }
        CarM { at: 276; wide: 444; floor: 432; roof: 232 }
        Rectangle { visible: skin.theme === 3; x: 28; y: 448; width: 692; height: 2; color: skin.rule }
    }
    MouseArea { objectName: "tileArea"; anchors.fill: parent; onClicked: plane.toFull() }
    Say { id: dateFull; visible: false; text: plane.dateText; font.pixelSize: 32 }
    Say { objectName: "tileDate"; visible: !plane.trouble && text !== ""; x: 28; y: tile.textY; text: plane.dateText; color: skin.theme === 3 && ((plane.clockMid >> 8) & 7) === 0 ? skin.text : plane.dateInk; font.pixelSize: dateFull.contentWidth > 300 ? 25 : 32 }
    Loader { objectName: "tileFace"; x: 28; y: tile.textY + 58; visible: !plane.trouble && plane.clock >= 0; source: "ClockFace.qml"; onLoaded: { item.tall = 66; item.tile = true } }
    Rectangle {
        visible: plane.trouble; x: 28; y: tile.covered + 12; width: 692; height: words.height + 32; radius: 24 * skin.round; color: skin.says
        Say { id: words; objectName: "tileSays"; x: 24; y: 16; width: 644; text: plane.says; wrapMode: Text.WordWrap }
    }
    Press {
        objectName: "tileCarPlay"
        x: 28; width: 692; height: 100; radius: 16
        anchors.bottom: parent.bottom; anchors.bottomMargin: 24
        kind: 2; normal: !tile.flat ? skin.wall : tile.ready ? skin.go : skin.card; pressed: !tile.flat ? skin.faint : tile.ready ? skin.goDown : skin.down
        onTapped: { plane.openCarPlay(); plane.toFull() }
        Image { x: tile.flat ? 614 : 0; y: tile.flat ? 21 : 18; source: skin.now.n === 0 ? "" : skin.now.icons + (!tile.ready ? "carplay-ne.png" : skin.now.n === 1 ? "carplay-velka.png" : "carplay-dlazdice.png") }
        Say { x: tile.flat ? 20 : 94; y: says.text !== "" ? 12 : 26; text: "CarPlay"; font.pixelSize: tile.flat ? 38 : 42; color: tile.flat ? (tile.ready ? skin.dark : skin.text) : tile.ready ? skin.accent : skin.dim }
        Say { id: says; objectName: "cpText"; x: tile.flat ? 20 : 94; y: tile.flat ? 58 : 62; visible: text !== ""; width: 540; elide: Text.ElideRight; font.pixelSize: tile.flat ? 25 : 26; color: tile.flat && tile.ready ? skin.dark : skin.sub
              text: plane.shortly !== "" ? plane.shortly : plane.songOn === 1 ? plane.songLine : "" }
    }
}
