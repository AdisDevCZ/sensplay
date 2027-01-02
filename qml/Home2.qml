// 0.8.0, motiv Dlaždice: úvodní stránka. Černá, ploché dlaždice bez zaoblení, barva motivu znamená „připojeno, zapnuto“.
// Míry: návrh motivů. Dělá totéž co Home.qml: CarPlay, tři zkratky, Mezi budíky, hodiny se stylem, tlaky
import QtQuick 2.0

Item {
    id: home
    property bool ready: plane.car === 2
    Rectangle { width: 748; height: 856; color: skin.wall }
    CarM { at: 94; wide: 560; floor: 452; roof: 242 }

    Say { id: dateLine; objectName: "date"; x: 28; y: 26; text: plane.dateText; color: plane.dateInk; font.pixelSize: 30 }
    Pump { id: pump; objectName: "pump"; visible: plane.rangeText !== ""; anchors.left: dateLine.right; anchors.leftMargin: 22; anchors.bottom: dateLine.baseline }      // 0.8.3
    Say { objectName: "range"; visible: text !== ""; anchors.left: pump.right; anchors.leftMargin: 8; anchors.baseline: dateLine.baseline; text: plane.rangeText; color: skin.sub; font.pixelSize: 26 }      // 0.8.0: dojezd na palivo, když si ho řidič zapne (Zkoušky)
    Loader { objectName: "clockFace"; x: 26; y: 84; visible: plane.clock >= 0; source: "ClockFace.qml" }
    Tap { objectName: "toCar"; enabled: !plane.noTyre || plane.carState === -2; x: 0; y: 250; width: 748; height: 200; onTapped: plane.scr = "car" }
    Tap { objectName: "toClock"; x: 0; y: 60; width: 640; height: 180; onTapped: plane.clockSheet = true }
    Tap { objectName: "toSet"; x: 640; y: 14; width: 108; height: 104; onTapped: plane.scr = "set"      // 0.8.1: plocha začíná 14 bodů pod lištou auta (dřív od nuly a místo Nastavení se stáhla nabídka auta), je větší a při stisku je vidět
          Rectangle { x: 22; y: -4; width: 76; height: 76; radius: 38; color: skin.down; visible: parent.pressed }
          Image { x: 42; y: 16; source: "img/nastaveni.png" } }

    Press {
        objectName: "low"
        visible: plane.lowTyre && !plane.clockSheet
        x: 28; y: 460; width: lowWords.width + 90; height: 52
        kind: 2; normal: skin.amber; pressed: skin.amberDown
        onTapped: plane.scr = "car"
        Image { x: 24; anchors.verticalCenter: parent.verticalCenter; source: "img/pozor.png" }
        Say { id: lowWords; objectName: "lowText"; x: 66; anchors.verticalCenter: parent.verticalCenter; text: plane.lowText; weight: 5; color: skin.dark }
    }

    Press {
        objectName: "carplay"
        visible: !plane.clockSheet      // pod nabídkou hodin nic nezůstává
        x: 28; y: 522; width: 222; height: 150
        kind: 2; normal: home.ready ? skin.go : skin.card; pressed: home.ready ? skin.goDown : skin.down
        onTapped: plane.openCarPlay()
        Say { x: 20; y: 14; text: "CarPlay"; font.pixelSize: 28; color: home.ready ? skin.dark : skin.text }
        Say { objectName: "cpText"; x: 20; y: 48; width: 186; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; font.pixelSize: 23; lineHeight: 0.9
              text: plane.shortly !== "" ? plane.shortly : home.ready ? plane.w("iPhone připojený") : ""; color: home.ready ? skin.dark : skin.sub }
        Image { objectName: "icon0"; x: 150; y: 84; source: skin.now.n === 1 ? skin.now.icons + (home.ready ? "carplay-pripojeno.png" : "carplay-ne.png") : "" }
    }
    Repeater {
        model: ["navigace", "hudba", "telefon"]
        Press {
            objectName: "app" + (index + 1)
            visible: !plane.clockSheet
            property bool on: plane.canAsk
            x: [262, 496, 28][index]; y: index < 2 ? 522 : 682; width: index === 1 ? 224 : 222; height: 150
            kind: 2; normal: skin.card; pressed: on ? skin.down : skin.card
            onTapped: plane.openApp(index + 1)
            Say { x: 20; y: 14; text: [plane.w("Navigace"), plane.w("Hudba"), plane.w("Telefon")][index]; font.pixelSize: 28; color: parent.on ? skin.text : skin.dim }
            Say { objectName: "appSays" + (index + 1); x: 20; y: 48; width: parent.width - 32; elide: Text.ElideRight; font.pixelSize: 23; color: parent.on ? skin.sub : skin.dim
                  text: index === 0 ? ["Waze", plane.w("Mapy Google"), plane.w("Mapy Apple")][plane.navApp] || "" : index === 1 && plane.songOn === 1 && parent.on ? plane.songLine : "" }
            Image { objectName: "icon" + (index + 1); x: parent.width - 72; y: 84; source: skin.now.n === 1 ? skin.now.icons + modelData + (parent.on ? "-ano.png" : "-ne.png") : "" }
        }
    }
    Rectangle {
        x: 262; y: 682; width: 458; height: 150; color: skin.card
        visible: !plane.clockSheet
        Tap { objectName: "mapSwap"; width: 458; height: 92; onTapped: if (plane.dimOn) plane.dimSwap(); Rectangle { anchors.fill: parent; color: skin.down; visible: parent.pressed && plane.dimOn } }      // horní část přepíná mapu a hodiny, jako ikona Budíky původní stránky
        Say { x: 20; y: 14; text: plane.w("Mezi budíky"); font.pixelSize: 28 }
        Say { objectName: "mapText"; x: 20; y: 48; width: 420; elide: Text.ElideRight; font.pixelSize: 23; color: skin.sub; text: plane.mapHint === plane.w("Zkratky fungují jen s mapou mezi budíky") ? plane.w("Zkratky fungují jen s mapou") : plane.mapHint !== "" ? plane.mapHint : plane.dimOn ? plane.dimWhat : "" }      // kratší věta: dlaždice má nadpis „Mezi budíky“ a delší se anglicky nevešla
        Repeater {
            model: 2
            Press {
                objectName: index ? "map" : "mapOff"
                property bool on: (index === 1) === plane.dimOn
                x: 229 * index; y: 92; width: 229; height: 58
                kind: 2; normal: on ? (index ? skin.go : skin.off) : skin.line; pressed: on ? normal : skin.down
                onTapped: if (!on) { if (index) plane.dimTap(); else plane.dimOff() }
                Say { objectName: index ? "mapOn" : "mapOffText"; anchors.centerIn: parent; text: index ? plane.w("Zapnuto") : plane.w("Vypnuto"); font.pixelSize: 24; color: !parent.on ? skin.sub : index ? skin.dark : skin.text }
            }
        }
    }
    Tap { objectName: "clockAway"; visible: plane.clockSheet; x: 0; y: 0; width: 748; height: 326; onTapped: plane.clockSheet = false }
    Loader { objectName: "clockSheet"; y: 326; active: plane.clockSheet; source: "ClockSheet.qml" }
}
