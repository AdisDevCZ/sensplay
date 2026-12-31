// Nastavení
import QtQuick 2.0
import "Theme.js" as T
import "Models.js" as M
import "Paint.js" as P

Item {
    id: page
    Head { x: 20; y: 20; width: 708; title: plane.w("Nastavení") }
    Press {                                        // 0.6: novinky, které se teprve zkoušejí, mají vlastní stránku
        objectName: "toLab"
        x: 328; y: 28; width: 144; height: 60; radius: 24
        normal: T.line; pressed: T.down
        onTapped: plane.scr = "lab"
        Say { anchors.centerIn: parent; text: plane.w("Zkoušky"); weight: 5; font.pixelSize: 26 }
    }
    Press {                                        // 0.7.0: jazyk. Jedno tlačítko, které jde dokola, a je na něm jméno jazyka v tom jazyce, aby ho našel i ten, kdo česky neumí
        objectName: "language"
        anchors.right: parent.right; anchors.rightMargin: 20; y: 28; width: 220; height: 60; radius: 24
        normal: T.line; pressed: T.down
        onTapped: plane.command(46, (plane.langSet + 1) % 3)
        Say { objectName: "languageSays"; anchors.centerIn: parent; text: plane.langSet === 1 ? "Čeština" : plane.langSet === 2 ? "English" : plane.lang === 1 ? "Auto: English" : "Auto: čeština"; weight: 5; font.pixelSize: 26 }
    }
    Column {
        x: 20; y: 108; width: 708; spacing: 12
        Rectangle {
            width: 708; height: 373; radius: 32; color: T.card
            Switch { objectName: "swAuto"; x: 28; width: 652; height: 72; label: plane.w("Po otevření aplikace rovnou CarPlay"); on: plane.autoCarPlay === 1; onChosen: plane.command(10, yes ? 1 : 0) }
            Rectangle { x: 28; y: 72; width: 652; height: 1; color: T.line }
            Switch { objectName: "swConnect"; x: 28; y: 73; width: 652; height: 72; label: plane.w("Po připojení iPhonu rovnou CarPlay"); on: plane.autoConnect === 1; onChosen: plane.command(17, yes ? 1 : 0) }
            Rectangle { x: 28; y: 145; width: 652; height: 1; color: T.line }
            Switch { objectName: "swButton"; x: 28; y: 146; width: 652; height: 72; label: plane.w("Tlačítko z CarPlay zpět do aplikace"); on: plane.homeButton === 1; onChosen: plane.command(11, yes ? 1 : 0) }
            Say { objectName: "buttonSays"; x: 28; y: 213; width: 652; text: plane.w("Je to ikona auta dole v CarPlay, někdy záložka nahoře."); color: T.sub; font.pixelSize: 24; elide: Text.ElideRight }
            Rectangle { x: 28; y: 255; width: 652; height: 1; color: T.line }
            Say { objectName: "logSays"; x: 28; y: 256; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.logSays; font.pixelSize: 28 }
            Press {
                objectName: "saveLog"
                anchors.right: parent.right; anchors.rightMargin: 28; y: 262; width: 150; height: 60; radius: 24
                normal: T.line; pressed: T.down
                onTapped: if (plane.logSaid !== 1) plane.command(15, 0)
                Say { anchors.centerIn: parent; text: plane.w("Uložit"); weight: 5 }
            }
            Say { objectName: "logMore"; x: 28; y: 325; width: 652; text: plane.logSaid === 2 ? plane.w("Je na flashce ve složce CarPlayV60-zaznam.") : plane.w("Zasuň flashku a ťukni na Uložit."); color: T.sub; font.pixelSize: 24; elide: Text.ElideRight }
        }
        Rectangle {                                // 0.7.0
            width: 708; height: 315; radius: 32; color: T.card
            Say { x: 28; height: 68; verticalAlignment: Text.AlignVCenter; text: plane.w("Navigace"); font.pixelSize: 28 }
            Row {
                y: 6; anchors.right: parent.right; anchors.rightMargin: 28; spacing: 8
                Repeater {
                    model: ["Waze", plane.w("Google Mapy"), plane.w("Apple Mapy")]
                    Press {
                        objectName: "nav" + index
                        property bool on: index === plane.navApp
                        width: [100, 180, 170][index]; height: 56; radius: 22
                        normal: on ? T.white : T.line; pressed: on ? T.whiteDown : T.down
                        onTapped: if (!on) plane.command(39, index)
                        Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 24; color: parent.on ? T.dark : T.text }
                    }
                }
            }
            Rectangle { x: 28; y: 68; width: 652; height: 1; color: T.line }
            Repeater {
                model: 2
                Item {
                    x: 28; y: 69 + 69 * index; width: 652; height: 69
                    Say { height: 68; verticalAlignment: Text.AlignVCenter; text: index === 0 ? plane.w("Mezi budíky") : plane.w("Vzhled auta"); font.pixelSize: 28 }
                    Say { objectName: index === 0 ? "dialsSays" : "lookSays"; anchors.right: go.left; anchors.rightMargin: 18; height: 68; verticalAlignment: Text.AlignVCenter; color: T.sub; font.pixelSize: 24
                          text: index === 0 ? (plane.dimOn ? plane.w("zapnuto") : plane.w("vypnuto")) 
                              : plane.ownCar === 1 ? plane.w("vlastní obrázek") : M.known(plane.model) || (P.paints.length < 2 && M.models.length > 1) ? plane.w(M.models[M.known(plane.model)].name) : P.paints.length > 1 && P.paints[plane.paint] ? P.paints[plane.paint].name : "" }
                    Press {
                        id: go; objectName: index === 0 ? "toDials" : "toLook"
                        anchors.right: parent.right; y: 6; width: 150; height: 56; radius: 22
                        normal: T.line; pressed: T.down
                        onTapped: plane.scr = index === 0 ? "dials" : "look"
                        Say { anchors.centerIn: parent; text: plane.w("Upravit"); weight: 5; font.pixelSize: 24 }
                    }
                    Rectangle { y: 68; width: 652; height: 1; color: T.line }
                }
            }
            Item {
                x: 28; y: 207; width: 652
                Switch { objectName: "swPinch"; width: 652; height: 68; label: plane.w("Přibližování dvěma prsty"); on: plane.pinch > 0 || plane.pinch === -2; onChosen: plane.command(6, yes ? 2 : 1) }
                Say { objectName: "pinchSays"; y: 64; width: 652; text: plane.pinchSays; color: T.sub; font.pixelSize: 24; elide: Text.ElideRight }
            }
        }
        Say { objectName: "ownSays"; x: 28; width: 652; text: plane.w("Chceš původní CarPlay? Zavři aplikaci a znovu připoj iPhone."); color: T.sub; font.pixelSize: 24; elide: Text.ElideRight }
    }
}
