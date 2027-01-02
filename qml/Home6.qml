// 0.8.0, motiv Krajina: úvodní stránka. Krajina přes celou plochu (hotový obrázek v barvě motivu), auto velké, vlevo dole velký CarPlay, vpravo čtyři řádky.
// Míry: návrh motivů. Volba pozadí (Hory, Černá…) platí jen pro původní vzhled
import QtQuick 2.0

Item {
    id: home
    property bool ready: plane.car === 2
    Rectangle { width: 748; height: 856; color: skin.wall }
    Image { objectName: "scene"; source: skin.now.n === 3 ? skin.now.scene + ".png" : "" }
    CarM { at: 74; wide: 600; floor: 520; roof: 270 }

    Say { id: dateLine; objectName: "date"; x: 28; y: 26; text: plane.dateText; color: ((plane.clockMid >> 8) & 7) > 0 ? plane.dateInk : skin.text; font.pixelSize: 30 }
    Pump { id: pump; objectName: "pump"; visible: plane.rangeText !== ""; anchors.left: dateLine.right; anchors.leftMargin: 22; anchors.bottom: dateLine.baseline }      // 0.8.3
    Say { objectName: "range"; visible: text !== ""; anchors.left: pump.right; anchors.leftMargin: 8; anchors.baseline: dateLine.baseline; text: plane.rangeText; color: skin.sub; font.pixelSize: 26 }      // 0.8.0: dojezd na palivo, když si ho řidič zapne (Zkoušky)
    Loader { objectName: "clockFace"; x: 28; y: 91; visible: plane.clock >= 0; source: "ClockFace.qml" }
    Tap { objectName: "toCar"; enabled: !plane.noTyre || plane.carState === -2; x: 0; y: 270; width: 748; height: 250; onTapped: plane.scr = "car" }
    Tap { objectName: "toClock"; x: 0; y: 62; width: 640; height: 180; onTapped: plane.clockSheet = true }
    Tap { objectName: "toSet"; x: 640; y: 14; width: 108; height: 104; onTapped: plane.scr = "set"      // 0.8.1: plocha začíná 14 bodů pod lištou auta (dřív od nuly a místo Nastavení se stáhla nabídka auta), je větší a při stisku je vidět
          Rectangle { x: 22; y: -4; width: 76; height: 76; radius: 38; color: skin.down; visible: parent.pressed }
          Image { x: 42; y: 16; source: "img/nastaveni.png" } }

    Press {
        objectName: "low"
        visible: plane.lowTyre && !plane.clockSheet
        x: 28; y: 526; width: lowWords.width + 90; height: 52; radius: 26
        kind: 2; normal: skin.amber; pressed: skin.amberDown
        onTapped: plane.scr = "car"
        Image { x: 24; anchors.verticalCenter: parent.verticalCenter; source: "img/pozor.png" }
        Say { id: lowWords; objectName: "lowText"; x: 66; anchors.verticalCenter: parent.verticalCenter; text: plane.lowText; weight: 5; color: skin.dark }
    }

    Tap {
        objectName: "carplay"
        visible: !plane.clockSheet      // pod nabídkou hodin nic nezůstává
        x: 0; y: 588; width: 330; height: 268
        onTapped: plane.openCarPlay()
        Rectangle { x: 12; y: 6; width: 310; height: 250; radius: 16; color: skin.down; visible: parent.pressed }
        Image { objectName: "icon0"; x: 24; y: 18; source: skin.now.n === 3 ? skin.now.icons + (home.ready ? "carplay-pripojeno.png" : "carplay-ne.png") : "" }
        Say { x: 28; y: 118; text: "CarPlay"; weight: 5; font.pixelSize: 56; color: home.ready ? skin.accent : skin.dim }
        Say { objectName: "cpText"; x: 29; y: 190; width: 296; elide: Text.ElideRight; font.pixelSize: 24; color: skin.sub; text: plane.shortly !== "" ? plane.shortly : home.ready ? plane.w("iPhone připojený") : "" }
    }
    Repeater {
        model: ["navigace", "hudba", "telefon", "budiky"]
        Tap {
            id: row
            objectName: ["app1", "app2", "app3", "map"][index]
            visible: !plane.clockSheet
            property bool on: index === 3 || plane.canAsk
            property bool hint: index === 3 && plane.mapHint !== ""      // hláška o mapě stojí místo názvu řádku Mezi budíky
            property int tall: plane.lowTyre ? 62 : 68      // 0.8.1: vyšší řádky, kde nepřekáží hláška o tlaku; v autě se do 62 bodů špatně trefovalo
            property int down: (tall - 62) / 2
            x: 336; y: 836 - 4 * tall + tall * index; width: 384; height: tall
            onTapped: if (index === 3) plane.dimTap(); else plane.openApp(index + 1)
            Rectangle { anchors.fill: parent; color: skin.down; visible: parent.pressed && parent.on }
            Rectangle { visible: index > 0; width: 384; height: 2; color: skin.rule }
            Image { objectName: "icon" + (index + 1); x: 14; y: 9 + row.down; source: skin.now.n === 3 ? skin.now.icons + modelData + (parent.on ? "-ano.png" : "-ne.png") : "" }
            Say { id: label; visible: !row.hint; x: 78; y: 14 + row.down; font.pixelSize: 28; text: [plane.w("Navigace"), plane.w("Hudba"), plane.w("Telefon"), plane.w("Mezi budíky")][index]; color: row.on ? skin.text : skin.dim }
            Say { objectName: index === 3 ? "mapText" : ""; visible: row.hint; x: 78; y: 5 + row.down; width: 306; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; lineHeight: 25; lineHeightMode: Text.FixedHeight; font.pixelSize: 22; color: skin.sub; text: row.hint ? plane.mapHint : "" }
            Say { objectName: ["appSays1", "appSays2", "appSays3", "mapWhat"][index]; visible: !row.hint && row.on && text !== ""; anchors.right: parent.right; y: 19 + row.down; font.pixelSize: 23; color: skin.sub
                  width: 384 - 78 - label.width - 16; elide: Text.ElideRight; horizontalAlignment: Text.AlignRight      // pevná šířka: s Math.min(implicitWidth, …) zůstal v Qt 5.1.1 text po zkrácení posunutý za okraj
                  text: index === 0 ? ["Waze", plane.w("Mapy Google"), plane.w("Mapy Apple")][plane.navApp] || "" : index === 1 ? (plane.songOn === 1 ? plane.songLine : "") : index === 3 ? plane.dimWhat : "" }
        }
    }
    Tap { objectName: "clockAway"; visible: plane.clockSheet; x: 0; y: 0; width: 748; height: 326; onTapped: plane.clockSheet = false }
    Loader { objectName: "clockSheet"; y: 326; active: plane.clockSheet; source: "ClockSheet.qml" }
}
