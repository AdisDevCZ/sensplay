// Úvodní stránka: velké auto, hodiny, datum, CarPlay a mapa na budících. Podoba Klidná z makety
import QtQuick 2.0
import "Models.js" as M

Item {
    id: home
    // Pozadí, na něm auto z průhledných obrázků, a nic se nehýbe: v autě byl pohyb přes tři vrstvy trhaný
    Rectangle { width: 748; height: 856; color: "#000000"; visible: M.scene(plane.scene, false) === "" }
    Image { objectName: "scene"; source: M.scene(plane.scene, false); width: 748; height: 856 }
    CarPicture { }                                 // 0.7.0: zvolený lak a kola nebo skica modelu jako vrstvy přes obrázek

    Say { id: dateLine; objectName: "date"; x: 28; y: 32; text: plane.dateText; weight: 5; color: plane.dateInk; font.pixelSize: 30 }
    Pump { id: pump; objectName: "pump"; visible: plane.rangeText !== ""; anchors.left: dateLine.right; anchors.leftMargin: 22; anchors.bottom: dateLine.baseline }      // 0.8.3
    Say { objectName: "range"; visible: text !== ""; anchors.left: pump.right; anchors.leftMargin: 8; anchors.baseline: dateLine.baseline; text: plane.rangeText; color: skin.sub; font.pixelSize: 26 }      // 0.8.0: dojezd na palivo, když si ho řidič zapne (Zkoušky)
    // Číslice jsou obrázky 103 široké a posun k další je 99, dvojtečka 43 a 39 (obrazky/vyrob.py)
    Row {
        objectName: "clock"
        x: 20; y: 74; spacing: -4
        visible: plane.clock >= 0 && plane.clockMid === 80
        property string shown: plane.clockText
        Repeater { model: 5; Image { source: index === 2 ? "img/hx.png" : "img/h" + (plane.clockText.charAt(index) || "0") + ".png" } }
    }

    // 0.7.2: jiný styl hodin než dosavadní kreslí písmo (ClockFace.qml); účaří číslic je na stejném řádku jako u obrázků
    Loader { objectName: "clockFace"; x: 26; y: 98; active: plane.clockMid !== 80; visible: plane.clock >= 0; source: "ClockFace.qml" }

    // Tlaky jen v autě, které je posílá, nebo když se na ně aplikace přestala ptát
    Tap { objectName: "toCar"; enabled: !plane.noTyre || plane.carState === -2; x: 0; y: 250; width: 748; height: 370; onTapped: plane.scr = "car" }
    Tap { objectName: "toClock"; x: 0; y: 78; width: 640; height: plane.clockMid === 80 ? 170 : 240; onTapped: plane.clockSheet = true }      // ťuknutí na hodiny otevře nabídku jejich stylu
    Press { objectName: "toSet"; x: 652; y: 20; width: 76; height: 76; radius: 38; onTapped: plane.scr = "set"; Image { anchors.centerIn: parent; source: "img/nastaveni.png" } }

    Press {
        objectName: "low"
        visible: plane.lowTyre && !plane.clockSheet
        x: 28; y: 632; width: lowWords.width + 90; height: 60; radius: 30
        kind: 2; normal: skin.amber; pressed: skin.amberDown
        onTapped: plane.scr = "car"
        Image { x: 24; anchors.verticalCenter: parent.verticalCenter; source: "img/pozor.png" }
        Say { id: lowWords; objectName: "lowText"; x: 66; anchors.verticalCenter: parent.verticalCenter; text: plane.lowText; weight: 5; color: skin.dark }
    }
    // Jen když mapa sama nepřijde a řidič s tím má něco udělat
    Say {
        id: mapWords; objectName: "mapText"
        visible: plane.mapHint !== "" && !plane.clockSheet
        anchors.right: parent.right; anchors.rightMargin: 24; y: plane.lowTyre ? 584 : 658
        text: plane.mapHint; color: skin.sub; font.pixelSize: 26
    }
    // Stav CarPlay, jen když nejde hned otevřít
    Say { objectName: "cpText"; x: 28; y: plane.lowTyre ? 584 : 658; visible: text !== "" && !plane.clockSheet; text: plane.shortly; color: skin.sub; font.pixelSize: 26
          width: Math.min(implicitWidth, 692 - (mapWords.visible ? mapWords.width + 24 : 0)); elide: Text.ElideRight }      // nikdy přes hlášku o mapě vpravo

    // 0.6.1: jedna řada pěti stejných ikon 128 x 128: stejná plocha, velikost znaku i tah. CarPlay má jen zelený znak. Bez iPhonu zešedne on i zkratky
    // (canAsk v main.qml), místo ale drží. Šedé ikony jsou vlastní obrázky, ne průhlednost
    Repeater {
        model: ["carplay", "navigace", "hudba", "telefon", "budiky"]
        Press {
            objectName: ["carplay", "app1", "app2", "app3", "map"][index]
            property bool ready: index === 0 ? plane.car === 2 : index === 4 || plane.canAsk
            x: 20 + 145 * index; y: 708; width: 128; height: 128; radius: 32
            normal: ready ? skin.card : skin.faint
            pressed: ready || index === 0 ? skin.down : skin.faint                 // CarPlay i bez iPhonu otevře stránku, která řekne, co udělat
            onTapped: {
                if (index === 0) plane.openCarPlay()
                else if (index < 4) plane.openApp(index)
                else plane.dimTap()                 // 0.7.2: zapnuté přepíná mapu a hodiny; vypnout úplně jde na stránce „Mezi budíky“. Vypnutím zmizely i zkratky a mezi budíky zůstala mapa auta
            }
            Image { objectName: "icon" + index; anchors.centerIn: parent; source: index === 0 && parent.ready && skin.now.n === 0 && skin.now.t > 0 ? skin.now.icons + "carplay-pripojeno.png" : "img/rada-" + modelData + (parent.ready ? ".png" : "-ne.png") }      // 0.8.0: jiná barva původního vzhledu má kruh CarPlay ve své barvě
            Rectangle { objectName: index === 4 ? "mapOn" : ""; visible: index === 4 && plane.dimOn; anchors.horizontalCenter: parent.horizontalCenter; y: 106; width: plane.dialGuided === 2 ? 6 : 40; height: 6; radius: 3; color: skin.white }      // čárka: s trasou mapa; tečka: vždy hodiny
        }
    }
    // 0.7.2: nabídka stylu hodin přes spodní část stránky; hodiny nad ní zůstávají vidět. Dotyk nad ní ji zavře
    Tap { objectName: "clockAway"; visible: plane.clockSheet; x: 0; y: 0; width: 748; height: 326; onTapped: plane.clockSheet = false }
    Loader { objectName: "clockSheet"; y: 326; active: plane.clockSheet; source: "ClockSheet.qml" }
}
