// 0.8.0, motiv Klid (Skandinávský klid): úvodní stránka. Černá, tenké hodiny, menší auto na jedné lince, pod ní pět ikon se jménem jako v původní řadě.
// CarPlay má barvu motivu. Míry: návrh motivů
import QtQuick 2.0

Item {
    id: home
    Rectangle { width: 748; height: 856; color: skin.wall }
    Rectangle { y: 474; width: 748; height: 2; color: skin.line }      // linka je za autem: kresba auta má plnou černou plochu
    CarM { at: 214; wide: 478; floor: 528; roof: 236 }

    Say { id: dateLine; objectName: "date"; x: 48; y: 46; text: plane.dateText; color: plane.dateInk; font.pixelSize: 30 }
    Pump { id: pump; objectName: "pump"; visible: plane.rangeText !== ""; anchors.left: dateLine.right; anchors.leftMargin: 22; anchors.bottom: dateLine.baseline }      // 0.8.3
    Say { objectName: "range"; visible: text !== ""; anchors.left: pump.right; anchors.leftMargin: 8; anchors.baseline: dateLine.baseline; text: plane.rangeText; color: skin.sub; font.pixelSize: 26 }      // 0.8.0: dojezd na palivo, když si ho řidič zapne (Zkoušky)
    Loader { objectName: "clockFace"; x: 50; y: 114; visible: plane.clock >= 0; source: "ClockFace.qml" }
    Tap { objectName: "toCar"; enabled: !plane.noTyre || plane.carState === -2; x: 180; y: 300; width: 568; height: 240; onTapped: plane.scr = "car" }
    Tap { objectName: "toClock"; x: 0; y: 80; width: 640; height: 170; onTapped: plane.clockSheet = true }
    Tap { objectName: "toSet"; x: 630; y: 20; width: 108; height: 100; onTapped: plane.scr = "set"      // 0.8.1: větší, níž pod lištou auta a při stisku je vidět
          Rectangle { x: 22; y: 0; width: 76; height: 76; radius: 38; color: skin.down; visible: parent.pressed }
          Image { x: 42; y: 20; source: "img/nastaveni.png" } }

    Press {
        objectName: "low"
        visible: plane.lowTyre && !plane.clockSheet
        x: 48; y: 586; width: lowWords.width + 90; height: 52; radius: 26
        kind: 2; normal: skin.amber; pressed: skin.amberDown
        onTapped: plane.scr = "car"
        Image { x: 24; anchors.verticalCenter: parent.verticalCenter; source: "img/pozor.png" }
        Say { id: lowWords; objectName: "lowText"; x: 66; anchors.verticalCenter: parent.verticalCenter; text: plane.lowText; weight: 5; color: skin.dark }
    }
    Say { id: mapWords; objectName: "mapText"; visible: plane.mapHint !== "" && !plane.clockSheet; anchors.right: parent.right; anchors.rightMargin: 48; y: plane.lowTyre ? 546 : 600; text: plane.mapHint; color: skin.sub; font.pixelSize: 26 }
    Say { objectName: "cpText"; x: 48; y: plane.lowTyre ? 546 : 600; visible: text !== "" && !plane.clockSheet; text: plane.shortly; color: skin.sub; font.pixelSize: 26
          width: Math.min(implicitWidth, 652 - (mapWords.visible ? mapWords.width + 24 : 0)); elide: Text.ElideRight }

    Repeater {
        model: ["carplay", "navigace", "hudba", "telefon", "budiky"]
        Tap {
            objectName: ["carplay", "app1", "app2", "app3", "map"][index]
            property bool ready: index === 0 ? plane.car === 2 : index === 4 || plane.canAsk
            x: 12 + 145 * index; y: 650; width: 144; height: 186
            onTapped: { if (index === 0) plane.openCarPlay(); else if (index < 4) plane.openApp(index); else plane.dimTap() }
            Rectangle { anchors.fill: parent; radius: 16; color: skin.down; visible: parent.pressed && (parent.ready || index === 0) }
            Image { objectName: "icon" + index; x: 43; y: 22; source: skin.now.n === 2 ? skin.now.icons + modelData + (index === 0 ? (parent.ready ? "-pripojeno.png" : "-ne.png") : parent.ready ? "-ano.png" : "-ne.png") : "" }
            Say { objectName: "name" + index; anchors.horizontalCenter: parent.horizontalCenter; y: 100; font.pixelSize: 25
                  text: index === 0 ? "CarPlay" : [plane.w("Navigace"), plane.w("Hudba"), plane.w("Telefon"), plane.w("Budíky")][index - 1]; color: !parent.ready ? skin.dim : index === 0 ? skin.accent : skin.text }
            Rectangle { objectName: index === 4 ? "mapOn" : ""; visible: index === 4 && plane.dimOn; anchors.horizontalCenter: parent.horizontalCenter; y: 146; width: plane.dialGuided === 2 ? 6 : 40; height: plane.dialGuided === 2 ? 6 : 4; radius: plane.dialGuided === 2 ? 3 : 2; color: skin.text }
        }
    }
    Tap { objectName: "clockAway"; visible: plane.clockSheet; x: 0; y: 0; width: 748; height: 326; onTapped: plane.clockSheet = false }
    Loader { objectName: "clockSheet"; y: 326; active: plane.clockSheet; source: "ClockSheet.qml" }
}
