// Vzhled auta na úvodní stránce a v dlaždici: model, u základního obrázku i lak a kola, nebo vlastní obrázek z flashky
import QtQuick 2.0
import "Models.js" as M
import "Paint.js" as P

Item {
    id: page
    Head { x: 20; y: 20; width: 708; title: plane.w("Vzhled auta"); to: "theme" }      // 0.8.0: otevírá se ze stránky Motiv a auto
    property int part: 0                     // 0.7.0: 0 model, lak a kola, 1 vlastní obrázek z flashky
    property bool choice: M.models.length > 1 || P.paints.length > 1 || P.wheels.length > 1      // jinak zbývá jen vlastní obrázek
    Component.onCompleted: part = plane.ownCar === 1 || !choice ? 1 : 0      // jen při otevření: po návratu k původnímu autu stránka zůstane, kde byla
    property int shown: plane.ownCar === 1 ? 1 : part            // vlastní obrázek má přednost: dokud platí, není tu co jiného volit
    property bool more: shown === 0 && M.known(plane.model) === 0 && (P.paints.length > 1 || P.wheels.length > 1)      // je co volit i u základního obrázku
    property int up: shown === 1 ? -300 : more ? -322 : -192      // se skicou bez laků jde výřez až dolů: je vidět spodek obrázku i vysoká střecha
    Press {
        objectName: "lookMore"; visible: page.choice && plane.ownCar !== 1
        x: 468; y: 28; width: 260; height: 60; radius: 24
        onTapped: page.part = 1 - page.part
        Say { anchors.centerIn: parent; text: page.part === 0 ? plane.w("Vlastní obrázek") : plane.w("Model auta"); weight: 5; font.pixelSize: 26 }
    }
    Rectangle {
        visible: page.shown === 0 && M.models.length > 1
        x: 20; y: 104; width: 708; height: 80; radius: 32 * skin.round; color: skin.card
        Row {
            x: 10; y: 8
            Repeater {
                model: M.models.length
                Press {
                    objectName: "model" + index
                    property bool on: index === M.known(plane.model)
                    width: index ? 80 : 128; height: 64; radius: 24
                    kind: on ? 2 : 0; normal: on ? skin.white : skin.card; pressed: on ? skin.whiteDown : skin.down
                    onTapped: if (!on) plane.command(50, index)
                    Say { anchors.centerIn: parent; text: plane.w(M.models[index].name); weight: 5; font.pixelSize: 24; color: parent.on ? skin.dark : skin.text }
                }
            }
        }
    }
    Rectangle {
        visible: page.shown === 1
        x: 20; y: 504; width: 708; height: 332; radius: 32 * skin.round; color: skin.card
        Say { objectName: "ownHelp"; x: 28; y: 16; width: 652; height: 150; color: skin.sub; font.pixelSize: 23; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 5
              text: plane.w("Ulož na flashku obrázek auta s názvem auto.png, ne do složky. Má to být PNG s průhledným pozadím, oříznuté těsně kolem auta, široké 660 pixelů, nejvýš 1 MB. Pak odpoj iPhone, zasuň flashku a ťukni na Načíst z flashky.") }
        Say { objectName: "ownSays"; x: 28; y: 172; width: 652; height: 60; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 2
              text: plane.ownSaid === 1 ? (pictureShown.own ? plane.w("Obrázek je načtený.") : plane.w("Soubor se zkopíroval, ale obrázek nejde zobrazit. Zůstává původní auto."))
                    : plane.ownSaid === -1 ? plane.w("Flashka není zasunutá. Odpoj iPhone a zasuň ji.") : plane.ownSaid === -2 ? plane.w("Na flashce není soubor auto.png.")
                    : plane.ownSaid === -3 ? plane.w("Soubor je větší než 1 MB.") : plane.ownSaid === -4 ? plane.w("Soubor není ve formátu PNG.")
                    : plane.ownSaid === -5 ? plane.w("Obrázek je větší než 1320 × 580 pixelů.") : plane.ownSaid === -6 ? plane.w("Obrázek se nepodařilo uložit. Zůstává původní auto.")
                    : plane.ownCar === 1 ? (pictureShown.ownBad ? plane.w("Uložený obrázek nejde zobrazit, proto vidíš původní auto.") : plane.w("Ukazuje se tvůj obrázek. Model a barvu auta u něj vybrat nejde.")) : plane.ownKept === 1 ? plane.w("Aplikace při načítání obrázku spadla, proto je vypnutý. Můžeš ho zkusit znovu.") : plane.w("Ukazuje se původní auto.") }
        Press {
            objectName: "ownTake"; x: 28; y: 248; width: 300; height: 64; radius: 24
            kind: 1
            onTapped: plane.command(49, 1)
            Say { anchors.centerIn: parent; text: plane.w("Načíst z flashky"); weight: 5 }
        }
        Press {
            objectName: "ownDrop"; visible: plane.ownCar === 1; x: 380; y: 248; width: 300; height: 64; radius: 24
            kind: 1
            onTapped: plane.command(49, 0)
            Say { anchors.centerIn: parent; text: plane.w("Vrátit původní auto"); weight: 5 }
        }
        Press {
            objectName: "ownAgain"; visible: plane.ownCar !== 1 && plane.ownKept === 1; x: 380; y: 248; width: 300; height: 64; radius: 24
            kind: 1
            onTapped: plane.command(49, 2)
            Say { anchors.centerIn: parent; text: plane.w("Zkusit znovu"); weight: 5 }
        }
    }
    // Výřez úvodní stránky: tytéž soubory, takže náhled nestojí žádnou paměť navíc. Skica nemá co dalšího volit, výřez pak jde až dolů
    Item {
        x: 0; y: page.shown === 1 ? 108 : 192; width: 748; height: page.shown === 1 ? 384 : page.more ? 320 : 664; clip: true
        Rectangle { anchors.fill: parent; color: "#000000"; visible: skin.theme !== 0 || M.scene(plane.scene, false) === "" }
        Image { y: page.up; source: skin.theme === 0 ? M.scene(plane.scene, false) : ""; width: 748; height: 856 }      // 0.8.0: pozadí za autem má jen původní vzhled
        CarPicture { id: pictureShown; y: page.up }
        // Pozadí za autem: každé ťuknutí ukáže další. Leží v rohu, kam žádné auto nesahá
        Press {
            objectName: "sceneNext"; visible: skin.theme === 0; x: 20; y: 6; width: 184; height: 68; radius: 24
            kind: 1
            onTapped: plane.command(51, (M.knownScene(plane.scene) + 1) % M.scenes.length)
            Say { x: 20; y: 7; text: plane.w("Pozadí"); color: skin.sub; font.pixelSize: 20 }
            Say { objectName: "sceneName"; x: 20; y: 32; text: plane.w(M.scenes[M.knownScene(plane.scene)].name); weight: 5; font.pixelSize: 24 }
        }
    }
    Rectangle {
        visible: page.more
        x: 20; y: 520; width: 708; height: P.wheels.length > 1 ? 320 : 236; radius: 32 * skin.round; color: skin.card
        Say { x: 28; y: 14; text: plane.w("Barva"); color: skin.sub; font.pixelSize: 26 }
        Say { objectName: "paintName"; anchors.right: parent.right; anchors.rightMargin: 28; y: 14; text: P.paints[plane.paint] ? P.paints[plane.paint].name : P.paints[0].name; weight: 5; font.pixelSize: 26 }
        Grid {
            x: 18; y: 58; columns: 7; columnSpacing: 0; rowSpacing: 0
            Repeater {
                model: P.paints.length
                Item {
                    objectName: "paint" + index
                    width: 96; height: 84
                    property bool on: plane.paint === index
                    Rectangle { anchors.centerIn: parent; width: 76; height: 76; radius: 38; visible: parent.on; color: skin.white }
                    Rectangle { anchors.centerIn: parent; width: 68; height: 68; radius: 34; visible: parent.on; color: skin.card }
                    Rectangle { anchors.centerIn: parent; width: 58; height: 58; radius: 29; color: "#7b8087" }
                    Rectangle { anchors.centerIn: parent; width: 55; height: 55; radius: 27.5; color: P.paints[index].dot }
                    Tap { anchors.fill: parent; onTapped: if (index !== plane.paint) plane.command(44, index) }
                }
            }
        }
        Rectangle { visible: P.wheels.length > 1; x: 28; y: 226; width: 652; height: 1; color: skin.line }      // 0.7.0: jedna kola: není co volit
        Say { visible: P.wheels.length > 1; x: 28; y: 227; height: 92; verticalAlignment: Text.AlignVCenter; text: plane.w("Kola"); color: skin.sub; font.pixelSize: 26 }
        Row {
            visible: P.wheels.length > 1
            anchors.right: parent.right; anchors.rightMargin: 28; y: 241; spacing: 8
            Repeater {
                model: P.wheels.length
                Press {
                    objectName: "wheel" + index
                    property bool on: index === plane.wheel
                    width: index ? 210 : 150; height: 64; radius: 24
                    kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
                    onTapped: if (index !== plane.wheel) plane.command(45, index)
                    Say { anchors.centerIn: parent; text: plane.w(P.wheels[index].name); weight: 5; color: parent.on ? skin.dark : skin.text }
                }
            }
        }
    }
}
