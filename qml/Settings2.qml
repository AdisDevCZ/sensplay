// 0.8.0, motiv Dlaždice: Nastavení. Tytéž volby a příkazy jako Settings.qml, jen jako ploché dlaždice s řadou polí místo přepínače.
// Mřížka: návrh motivů; kratší texty jen tam, kde se dnešní věta do dlaždice nevejde
import QtQuick 2.0

Item {
    id: page
    Tap { objectName: "back"; width: 96; height: 92; visible: !plane.devPad; onTapped: plane.goHome(); Image { anchors.centerIn: parent; source: "img/zpet.png" } }
    Say { x: 96; y: 22; text: plane.w("Nastavení"); font.pixelSize: 42; visible: !plane.devPad }
    Tap {                                    // sedm ťuknutí na nadpis do tří vteřin otevře číselník pro část „Pro vývojáře“
        objectName: "toDev"; quick: true
        property int taps: 0
        x: 116; y: 10; width: 200; height: 76; visible: !plane.devPad
        onTapped: { taps = taps + 1; forget.restart(); if (taps >= 7) { taps = 0; pad.typed = ""; plane.devSaid = 0; plane.devPad = true } }
        Timer { id: forget; interval: 3000; onTriggered: parent.taps = 0 }
    }
    Press { objectName: "toLab"; visible: !plane.devPad; x: 576; y: 18; width: 144; height: 58; onTapped: plane.scr = "lab"; Say { anchors.centerIn: parent; text: plane.w("Pokusy"); font.pixelSize: 24 } }
    Press {
        objectName: "language"; visible: !plane.devPad; x: 346; y: 18; width: 218; height: 58
        onTapped: plane.command(46, (plane.langSet + 1) % 3)
        Say { objectName: "languageSays"; anchors.centerIn: parent; text: plane.langSet === 1 ? "Čeština" : plane.langSet === 2 ? "English" : plane.lang === 1 ? "Auto: English" : "Auto: čeština"; font.pixelSize: 24 }
    }
    Item {
        visible: !plane.devPad
        Repeater {                                 // dva přepínače, každý na své dlaždici
            model: 2
            Rectangle {
                x: 28 + 352 * index; y: 100; width: 340; height: 166; color: skin.card
                Say { x: 20; y: 16; width: 304; wrapMode: Text.WordWrap; maximumLineCount: 2; lineHeight: 0.92; font.pixelSize: 28; text: index ? plane.w("Po připojení iPhonu spustit CarPlay") : plane.w("Po otevření aplikace spustit CarPlay") }
                Seg { name: index ? "swConnect" : "swAuto"; y: 110; width: 340; at: (index ? plane.autoConnect : plane.autoCarPlay) === 1 ? 1 : 0; onChosen: plane.command(index ? 17 : 10, which) }
            }
        }
        Rectangle {
            x: 28; y: 278; width: 340; height: 166; color: skin.card
            Say { x: 20; y: 16; width: 304; elide: Text.ElideRight; font.pixelSize: 28; text: plane.w("Tlačítko zpět z CarPlay") }
            Say { objectName: "buttonSays"; x: 20; y: 52; width: 304; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; color: skin.sub; font.pixelSize: 22; text: plane.w("V CarPlay je to ikona auta dole, někdy nahoře.") }
            Seg { name: "swButton"; y: 110; width: 340; at: plane.homeButton === 1 ? 1 : 0; onChosen: plane.command(11, which) }
        }
        Rectangle {
            x: 380; y: 278; width: 340; height: 166; color: skin.card
            Say { x: 20; y: 16; width: 304; elide: Text.ElideRight; font.pixelSize: 28; text: plane.w("Přibližování dvěma prsty") }
            Say { objectName: "pinchSays"; x: 20; y: 52; width: 304; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; color: skin.sub; font.pixelSize: 22; text: plane.pinchSays }
            Seg { name: "swPinch"; y: 110; width: 340; at: plane.pinch > 0 || plane.pinch === -2 ? 1 : 0; onChosen: plane.command(6, which ? 2 : 1) }
        }
        Rectangle {
            x: 28; y: 456; width: 692; height: 166; color: skin.card
            Say { x: 20; y: 16; font.pixelSize: 28; text: plane.w("Navigace") }
            Say { x: 20; y: 52; color: skin.sub; font.pixelSize: 22; text: plane.w("Kterou aplikaci otevře Navigace") }
            Seg { name: "nav"; y: 110; width: 692; binary: false; labels: ["Waze", plane.w("Mapy Google"), plane.w("Mapy Apple")]; at: plane.navApp; onChosen: plane.command(39, which) }
        }
        Repeater {
            model: 3
            Rectangle {
                x: 28 + 234 * index; y: 634; width: 224; height: 166; color: skin.card
                Say { x: 20; y: 16; font.pixelSize: 28; text: [plane.w("Mezi budíky"), plane.w("Motiv a auto"), plane.w("Záznam chyb")][index] }
                Say { objectName: ["dialsSays", "lookSays", "logSays"][index]; x: 20; y: 52; width: 196; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight; color: skin.sub; font.pixelSize: index === 2 && plane.logSaid === 2 ? 20 : 22
                      text: index === 0 ? (plane.dimOn ? plane.w("Zapnuto") : plane.w("Vypnuto")) : index === 1 ? plane.themeSays : plane.logSaid === 0 ? plane.w("Odpoj iPhone a zasuň flashku") : plane.logSaid === 2 ? plane.w("Uloženo, složka CarPlayV60-zaznam") : plane.logSays }
                Press { objectName: ["toDials", "toLook", "saveLog"][index]; y: 110; width: 224; height: 56; kind: 1
                        onTapped: if (index < 2) plane.scr = ["dials", "theme"][index]; else if (plane.logSaid !== 1) plane.command(15, 0)
                        Say { anchors.centerIn: parent; text: index < 2 ? plane.w("Upravit") : plane.w("Uložit"); font.pixelSize: 23 } }
            }
        }
        Say { objectName: "ownSays"; x: 28; y: 812; width: 692; text: plane.w("Chceš původní CarPlay? Zavři aplikaci a znovu připoj iPhone."); color: skin.sub; font.pixelSize: 22; elide: Text.ElideRight }
    }
    DevPad { id: pad }
}
