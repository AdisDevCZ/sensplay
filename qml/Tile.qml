// Dlaždice na ploše auta. Horních freeY - safeY řádků kryje lišta auta a dotyky v nich bere jednotka
import QtQuick 2.0
import "Models.js" as M
import "Theme.js" as T

Item {
    id: tile
    property int covered: Math.max(0, plane.freeY - plane.safeY)
    // 0.7.2, z fotky 0.7.0 v autě: horní pruh, kde dotyky bere jednotka, je vidět a byl prázdný; datum a hodiny patří do něj, nad auto, ne vedle střechy
    property int textY: covered >= 150 ? 36 : covered + 14
    Rectangle { width: 748; height: 576; anchors.bottom: parent.bottom; color: "#000000"; visible: M.scene(plane.scene, true) === "" }
    Image { objectName: "tileScene"; source: M.scene(plane.scene, true); width: 748; height: 576; anchors.bottom: parent.bottom; CarPicture { tile: true } }
    MouseArea { objectName: "tileArea"; anchors.fill: parent; onClicked: plane.toFull() }
    // 0.6.1: hodiny i v dlaždici pod datem, stejné číslice jako na úvodní stránce, zmenšené tak, aby se vešly vlevo od auta
    Row {
        objectName: "tileClock"
        visible: !plane.trouble && plane.clock >= 0 && plane.clockMid === 80
        x: 24; y: tile.textY + 46; spacing: -2
        Repeater { model: 5; Image { width: index === 2 ? 18 : 42; height: 68; smooth: true; source: index === 2 ? "img/hx.png" : "img/h" + (plane.clockText.charAt(index) || "0") + ".png" } }
    }
    // 0.7.2: zvolený styl hodin platí i tady, ve velikosti dlaždice
    Loader { objectName: "tileFace"; x: 25; y: tile.textY + 56; active: plane.clockMid !== 80; visible: !plane.trouble && plane.clock >= 0; source: "ClockFace.qml"; onLoaded: item.tile = true }
    // 0.7.2: dlouhé datum („Wednesday 30 September“) sahalo do střechy auta; měří se v plné velikosti a podle šířky se zmenší
    Say { id: dateFull; visible: false; text: plane.dateText; weight: 5; font.pixelSize: 34 }
    Say { objectName: "tileDate"; visible: !plane.trouble && text !== ""; x: 28; y: tile.textY; text: plane.dateText; weight: 5; color: plane.clockPale[(plane.clockMid >> 8) & 7]; font.pixelSize: dateFull.contentWidth > 360 ? 26 : dateFull.contentWidth > 320 ? 30 : 34 }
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
