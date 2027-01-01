// Nastavení
import QtQuick 2.0

Item {
    id: page
    Head { x: 20; y: 20; width: 708; title: plane.w("Nastavení"); visible: !plane.devPad }
    Tap {                                    // 0.8.0: sedm ťuknutí na nadpis do tří vteřin otevře číselník pro část „Pro vývojáře“. Nic tajného za ním není, zdroj je otevřený
        objectName: "toDev"; quick: true
        property int taps: 0
        x: 116; y: 20; width: 200; height: 76; visible: !plane.devPad
        onTapped: { taps = taps + 1; forget.restart(); if (taps >= 7) { taps = 0; pad.typed = ""; plane.devSaid = 0; plane.devPad = true } }
        Timer { id: forget; interval: 3000; onTriggered: parent.taps = 0 }
    }
    Press {                                        // 0.6: novinky, které se teprve zkoušejí, mají vlastní stránku
        objectName: "toLab"; visible: !plane.devPad
        x: 560; y: 28; width: 144; height: 60; radius: 24      // 0.8.1: Zkoušky a jazyk si vyměnily místo, jazyk už neleží pod ikonou Nastavení úvodní stránky
        kind: 1
        onTapped: plane.scr = "lab"
        Say { anchors.centerIn: parent; text: plane.w("Pokusy"); weight: 5; font.pixelSize: 26 }
    }
    Press {                                        // 0.7.0: jazyk. Jedno tlačítko, které jde dokola, a je na něm jméno jazyka v tom jazyce, aby ho našel i ten, kdo česky neumí
        objectName: "language"; visible: !plane.devPad
        x: 328; y: 28; width: 220; height: 60; radius: 24
        kind: 1
        onTapped: plane.command(46, (plane.langSet + 1) % 3)
        Say { objectName: "languageSays"; anchors.centerIn: parent; text: plane.langSet === 1 ? "Čeština" : plane.langSet === 2 ? "English" : plane.lang === 1 ? "Auto: English" : "Auto: čeština"; weight: 5; font.pixelSize: 26 }
    }
    Column {
        visible: !plane.devPad                     // 0.8.0: pod číselníkem nic není
        x: 20; y: 108; width: 708; spacing: 12
        Rectangle {
            width: 708; height: 373; radius: 32 * skin.round; color: skin.card
            Switch { objectName: "swAuto"; x: 28; width: 652; height: 72; label: plane.w("Po otevření aplikace spustit CarPlay"); on: plane.autoCarPlay === 1; onChosen: plane.command(10, yes ? 1 : 0) }
            Rectangle { x: 28; y: 72; width: 652; height: 1; color: skin.line }
            Switch { objectName: "swConnect"; x: 28; y: 73; width: 652; height: 72; label: plane.w("Po připojení iPhonu spustit CarPlay"); on: plane.autoConnect === 1; onChosen: plane.command(17, yes ? 1 : 0) }
            Rectangle { x: 28; y: 145; width: 652; height: 1; color: skin.line }
            Switch { objectName: "swButton"; x: 28; y: 146; width: 652; height: 72; label: plane.w("Tlačítko zpět z CarPlay"); on: plane.homeButton === 1; onChosen: plane.command(11, yes ? 1 : 0) }
            Say { objectName: "buttonSays"; x: 28; y: 213; width: 652; text: plane.w("V CarPlay je to ikona auta dole, někdy nahoře."); color: skin.sub; font.pixelSize: 24; elide: Text.ElideRight }
            Rectangle { x: 28; y: 255; width: 652; height: 1; color: skin.line }
            Say { objectName: "logSays"; x: 28; y: 256; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.logSays; font.pixelSize: 28 }
            Press {
                objectName: "saveLog"
                anchors.right: parent.right; anchors.rightMargin: 28; y: 262; width: 150; height: 60; radius: 24
                kind: 1
                onTapped: if (plane.logSaid !== 1) plane.command(15, 0)
                Say { anchors.centerIn: parent; text: plane.w("Uložit"); weight: 5 }
            }
            Say { objectName: "logMore"; x: 28; y: 325; width: 652; text: plane.logSaid === 2 ? plane.w("Najdeš ho na flashce ve složce CarPlayV60-zaznam.") : plane.w("Odpoj iPhone, zasuň flashku a ťukni na Uložit."); color: skin.sub; font.pixelSize: 24; elide: Text.ElideRight }
        }
        Rectangle {                                // 0.7.0
            width: 708; height: 315; radius: 32 * skin.round; color: skin.card
            Say { x: 28; height: 68; verticalAlignment: Text.AlignVCenter; text: plane.w("Navigace"); font.pixelSize: 28 }
            Row {
                y: 6; anchors.right: parent.right; anchors.rightMargin: 28; spacing: 8
                Repeater {
                    model: ["Waze", plane.w("Mapy Google"), plane.w("Mapy Apple")]
                    Press {
                        objectName: "nav" + index
                        property bool on: index === plane.navApp
                        width: [100, 180, 170][index]; height: 56; radius: 22
                        kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
                        onTapped: if (!on) plane.command(39, index)
                        Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 24; color: parent.on ? skin.dark : skin.text }
                    }
                }
            }
            Rectangle { x: 28; y: 68; width: 652; height: 1; color: skin.line }
            Repeater {
                model: 2
                Item {
                    x: 28; y: 69 + 69 * index; width: 652; height: 69
                    Say { height: 68; verticalAlignment: Text.AlignVCenter; text: index === 0 ? plane.w("Mezi budíky") : plane.w("Motiv a auto"); font.pixelSize: 28 }      // 0.8.0: motiv, jeho barva a auto na jedné stránce
                    Say { objectName: index === 0 ? "dialsSays" : "lookSays"; anchors.right: go.left; anchors.rightMargin: 18; height: 68; verticalAlignment: Text.AlignVCenter; color: skin.sub; font.pixelSize: 24; width: Math.min(implicitWidth, 300); elide: Text.ElideRight
                          text: index === 0 ? (plane.dimOn ? plane.w("zapnuto") : plane.w("vypnuto")) 
                              : plane.themeSays }
                    Press {
                        id: go; objectName: index === 0 ? "toDials" : "toLook"
                        anchors.right: parent.right; y: 6; width: 150; height: 56; radius: 22
                        kind: 1
                        onTapped: plane.scr = index === 0 ? "dials" : "theme"
                        Say { anchors.centerIn: parent; text: plane.w("Upravit"); weight: 5; font.pixelSize: 24 }
                    }
                    Rectangle { y: 68; width: 652; height: 1; color: skin.line }
                }
            }
            Item {
                x: 28; y: 207; width: 652
                Switch { objectName: "swPinch"; width: 652; height: 68; label: plane.w("Přibližování dvěma prsty"); on: plane.pinch > 0 || plane.pinch === -2; onChosen: plane.command(6, yes ? 2 : 1) }
                Say { objectName: "pinchSays"; y: 64; width: 652; text: plane.pinchSays; color: skin.sub; font.pixelSize: 24; elide: Text.ElideRight }
            }
        }
        Say { objectName: "ownSays"; x: 28; width: 652; text: plane.w("Chceš původní CarPlay? Zavři aplikaci a znovu připoj iPhone."); color: skin.sub; font.pixelSize: 24; elide: Text.ElideRight }
    }
    DevPad { id: pad }
}
