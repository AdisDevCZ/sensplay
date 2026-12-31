// Úvodní stránka: velké auto, hodiny, datum, CarPlay a mapa na budících. Podoba Klidná z makety
import QtQuick 2.0
import "Models.js" as M
import "Theme.js" as T

Item {
    id: home
    // Pozadí, na něm auto z průhledných obrázků, a nic se nehýbe: v autě byl pohyb přes tři vrstvy trhaný
    Rectangle { width: 748; height: 856; color: "#000000"; visible: M.scene(plane.scene, false) === "" }
    Image { objectName: "scene"; source: M.scene(plane.scene, false); width: 748; height: 856 }
    CarPicture { }                                 // 0.7.0: zvolený lak a kola nebo skica modelu jako vrstvy přes obrázek

    Say { objectName: "date"; x: 28; y: 32; text: plane.dateText; weight: 5; color: T.pale; font.pixelSize: 30 }
    // Číslice jsou obrázky 103 široké a posun k další je 99, dvojtečka 43 a 39 (obrazky/vyrob.py)
    Row {
        objectName: "clock"
        x: 20; y: 74; spacing: -4
        visible: plane.clock >= 0
        property string shown: plane.clockText
        Repeater { model: 5; Image { source: index === 2 ? "img/hx.png" : "img/h" + (plane.clockText.charAt(index) || "0") + ".png" } }
    }

    // Tlaky jen v autě, které je posílá, nebo když se na ně aplikace přestala ptát
    MouseArea { objectName: "toCar"; enabled: !plane.noTyre || plane.carState === -2; x: 0; y: 250; width: 748; height: 370; onClicked: plane.scr = "car" }
    Press { objectName: "toSet"; x: 652; y: 20; width: 76; height: 76; radius: 38; onTapped: plane.scr = "set"; Image { anchors.centerIn: parent; source: "img/nastaveni.png" } }

    Press {
        objectName: "low"
        visible: plane.lowTyre
        x: 28; y: 632; width: lowWords.width + 90; height: 60; radius: 30
        normal: T.amber; pressed: "#d9962f"
        onTapped: plane.scr = "car"
        Image { x: 24; anchors.verticalCenter: parent.verticalCenter; source: "img/pozor.png" }
        Say { id: lowWords; objectName: "lowText"; x: 66; anchors.verticalCenter: parent.verticalCenter; text: plane.lowText; weight: 5; color: T.dark }
    }
    // Jen když mapa sama nepřijde a řidič s tím má něco udělat
    Say {
        id: mapWords; objectName: "mapText"
        visible: plane.mapHint !== ""
        anchors.right: parent.right; anchors.rightMargin: 24; y: plane.lowTyre ? 584 : 658
        text: plane.mapHint; color: T.sub; font.pixelSize: 26
    }
    // Stav CarPlay, jen když nejde hned otevřít
    Say { objectName: "cpText"; x: 28; y: plane.lowTyre ? 584 : 658; visible: text !== ""; text: plane.shortly; color: T.sub; font.pixelSize: 26
          width: Math.min(implicitWidth, 692 - (mapWords.visible ? mapWords.width + 24 : 0)); elide: Text.ElideRight }      // nikdy přes hlášku o mapě vpravo

    // 0.6.1: jedna řada pěti stejných ikon 128 x 128: stejná plocha, velikost znaku i tah. CarPlay má jen zelený znak. Bez iPhonu zešedne on i zkratky
    // (canAsk v main.qml), místo ale drží. Šedé ikony jsou vlastní obrázky, ne průhlednost
    Repeater {
        model: ["carplay", "navigace", "hudba", "telefon", "budiky"]
        Press {
            objectName: ["carplay", "app1", "app2", "app3", "map"][index]
            property bool ready: index === 0 ? plane.car === 2 : index === 4 || plane.canAsk
            x: 20 + 145 * index; y: 708; width: 128; height: 128; radius: 32
            normal: ready ? T.card : T.faint
            pressed: ready || index === 0 ? T.down : T.faint                 // CarPlay i bez iPhonu otevře stránku, která řekne, co udělat
            onTapped: {
                if (index === 0) plane.openCarPlay()
                else if (index < 4) plane.openApp(index)
                else if (plane.dimOn) plane.dimOff()
                else plane.dimBest()
            }
            Image { objectName: "icon" + index; anchors.centerIn: parent; source: "img/rada-" + modelData + (parent.ready ? ".png" : "-ne.png") }
            Rectangle { objectName: index === 4 ? "mapOn" : ""; visible: index === 4 && plane.dimOn; anchors.horizontalCenter: parent.horizontalCenter; y: 106; width: 40; height: 6; radius: 3; color: T.white }
        }
    }
}
