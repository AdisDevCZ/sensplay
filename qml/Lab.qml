// Zkoušky: novinky, které se teprve zkoušejí. Každá má vlastní vypínač a po instalaci je vypnutá.
import QtQuick 2.0
import "Theme.js" as T
import "Build.js" as B

Item {
    id: page
    Item {
        x: 20; y: 20; width: 708; height: 76
        Press { objectName: "labBack"; width: 76; height: 76; radius: 38; onTapped: plane.scr = "set"; Image { anchors.centerIn: parent; source: "img/zpet.png" } }
        Say { x: 96; anchors.verticalCenter: parent.verticalCenter; text: plane.w("Zkoušky"); weight: 6; font.pixelSize: 42 }
        Press {                                    // 0.6.1: všechno se na jednu stránku nevejde
            objectName: "labMore"
            anchors.right: parent.right; y: 8; width: 200; height: 60; radius: 24
            onTapped: page.part = (page.part + 1) % 3
            Say { anchors.centerIn: parent; text: page.part < 2 ? plane.w("Další strana") : plane.w("První strana"); weight: 5; font.pixelSize: 26 }
        }
    }
    property int part: 0
    Column {
        x: 20; y: 108; width: 708; spacing: 12
        Rectangle {
            // 0.6.1: the copy of Volvo's program is offered only where the song's place was not found; in the car it was (README). 0.7.0: the song itself is chosen on the page "Mezi budíky"
            visible: page.part === 0 && plane.songState === -2
            width: 708; height: 226; radius: 32; color: T.card
            Say { x: 28; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.w("Co hraje"); font.pixelSize: 28 }
            Say { objectName: "songSays"; x: 28; y: 70; width: 652; height: 66; text: plane.songSays; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 2 }
            Rectangle { x: 28; y: 144; width: 652; height: 1; color: T.line }
            Say { objectName: "dumpSays"; x: 28; y: 145; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.dumpSays; font.pixelSize: 28 }
            Press {
                objectName: "saveDump"
                anchors.right: parent.right; anchors.rightMargin: 28; y: 151; width: 150; height: 60; radius: 24
                normal: T.line; pressed: T.down
                onTapped: if (plane.dumpSaid !== 1 && plane.dumpSaid !== 2) plane.command(31, 0)
                Say { anchors.centerIn: parent; text: plane.w("Uložit"); weight: 5 }
            }
        }
        Rectangle {
            visible: page.part === 0
            width: 708; height: 190; radius: 32; color: T.card
            Switch { objectName: "swKey"; x: 28; width: 652; height: 72; label: plane.w("Přepínat CarPlay tlačítkem na volantu"); on: plane.keyOn === 1; onChosen: plane.command(32, yes ? 1 : 0) }
            Say { objectName: "keyHas"; x: 28; y: 70; width: 652; text: plane.keyHas; color: T.sub; font.pixelSize: 24; elide: Text.ElideRight }
            Rectangle { x: 28; y: 110; width: 652; height: 1; color: T.line }
            Say { objectName: "keySays"; x: 28; y: 111; width: 470; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.keySays; font.pixelSize: 26; elide: Text.ElideRight }
            Press {
                objectName: "learnKey"
                anchors.right: parent.right; anchors.rightMargin: 28; y: 117; width: 150; height: 60; radius: 24
                normal: plane.keyLearning === 1 ? T.white : T.line; pressed: plane.keyLearning === 1 ? T.whiteDown : T.down
                onTapped: plane.command(33, plane.keyLearning === 1 ? 0 : 1)
                Say { anchors.centerIn: parent; text: plane.keyLearning === 1 ? plane.w("Zrušit") : plane.w("Vybrat"); weight: 5; color: plane.keyLearning === 1 ? T.dark : T.text }
            }
        }
        Rectangle {
            visible: page.part === 1
            width: 708; height: 146; radius: 32; color: T.card
            Switch { objectName: "swBoot"; x: 28; width: 652; height: 72; label: plane.w("Otevřít po nastartování auta"); on: plane.boot === 1 || plane.boot === 3; onChosen: plane.command(34, yes ? 1 : 0) }
            Say { objectName: "bootSays"; x: 28; y: 70; width: 652; height: 66; text: plane.bootSays; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 2 }
        }
        Rectangle {                                // 0.6.1
            visible: page.part === 1
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swBack"; x: 28; width: 652; height: 72; label: plane.w("Po kameře zpět na celou obrazovku"); on: plane.cameraBack === 1; onChosen: plane.command(37, yes ? 1 : 0) }
            Say { objectName: "backSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("Když při couvání nebo hovoru stiskneš tlačítko pod displejem, aplikace se asi 5 sekund po konci sama zase zvětší. Zatím pokus, v autě nevyzkoušeno.") }
        }
        Rectangle {                                // 0.6.1
            visible: page.part === 1
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swSize"; x: 28; width: 652; height: 72; label: plane.w("Velký CarPlay i se zavřenou aplikací"); on: plane.keepSize === 1; onChosen: plane.command(38, yes ? 1 : 0) }
            Say { objectName: "sizeSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("CarPlay bude velký i po připojení se zavřenou aplikací. Původní CarPlay se pak ukazuje špatně, dokud tohle nevypneš a iPhone znovu nepřipojíš.") }
        }
        Rectangle {
            visible: page.part === 0
            width: 708; height: 78; radius: 32; color: T.card
            Say { x: 28; y: 10; width: 300; text: plane.w("Co na mapě ukázat"); font.pixelSize: 26; elide: Text.ElideRight }
            Say { x: 28; y: 42; width: 300; text: plane.w("až iPhone odpojíš a připojíš"); color: T.sub; font.pixelSize: 20; elide: Text.ElideRight }
            Row {
                anchors.right: parent.right; anchors.rightMargin: 28; y: 11; spacing: 8
                Repeater {
                    model: [plane.w("Odbočku"), plane.w("Příjezd"), plane.w("Jen mapu")]
                    Press {
                        objectName: "shows" + index
                        width: 116; height: 56; radius: 22
                        normal: plane.dimShows === index ? T.white : T.line; pressed: plane.dimShows === index ? T.whiteDown : T.down
                        onTapped: if (plane.dimShows !== index) plane.command(36, index)
                        Say { anchors.centerIn: parent; weight: 5; font.pixelSize: 22; color: plane.dimShows === index ? T.dark : T.text; text: modelData }
                    }
                }
            }
        }
        Rectangle {                                // 0.7.0: co do záznamu píše auto samo, jde na flashku jen na vyžádání
            visible: page.part === 0
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swMore"; x: 28; width: 652; height: 72; label: plane.w("Přidat k záznamu zápisky auta"); on: plane.logFull === 1; onChosen: plane.command(47, yes ? 1 : 0) }
            Say { objectName: "moreSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("Píše je auto, ne aplikace. Může v nich být číslo jednotky nebo názvy telefonů. Zapni, jen když tě o to požádáme.") }
        }
        Rectangle {                                // 0.7.0: z jádra 4a2a447 (ppftt). Třetí strana: na první dvě se nevešlo
            visible: page.part === 2
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swTyped"; x: 28; width: 652; height: 72; label: plane.w("Mapa i přes bezdrátový adaptér"); on: plane.dimTyped === 1; onChosen: plane.command(48, yes ? 1 : 0) }
            Say { objectName: "typedSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("Zapni, když iPhone připojuješ adaptérem a chceš mapu mezi budíky. Platí od dalšího připojení. S kabelem to nech vypnuté.") }
        }
        Rectangle {                                // 0.7.2: mapa se skladbou v plné šířce
            visible: page.part === 2
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swLow"; x: 28; width: 652; height: 72; label: plane.w("Nižší mapa od iPhonu ke skladbě"); on: plane.dimLow === 1; onChosen: plane.command(52, yes ? 1 : 0) }
            Say { objectName: "lowSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("iPhone nakreslí nižší mapu, aby se kvůli řádku skladby nemusela ořezávat. Platí od dalšího připojení. Vypnuté: mapa se nahoře a dole o kousek ořízne.") }
        }
        Rectangle {                                // 0.7.2: jen čtení, jen v sestavení pro majitele (Build.js)
            visible: page.part === 2 && B.owner
            width: 708; height: 250; radius: 32; color: T.card
            Say { x: 28; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.w("Podklad pro ikonu v CarPlay"); font.pixelSize: 28 }
            Say { objectName: "libSays"; x: 28; y: 66; width: 652; height: 100; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("Uloží na flashku kopii programů auta pro CarPlay. Jen čte. Měj zapnutou mapu mezi budíky a připojený iPhone. Soubory nezveřejňuj.") }
            Rectangle { x: 28; y: 172; width: 652; height: 1; color: T.line }
            Say { objectName: "libDumpSays"; x: 28; y: 173; height: 72; verticalAlignment: Text.AlignVCenter; text: plane.dumpSays; font.pixelSize: 28 }
            Press {
                objectName: "saveLib"
                anchors.right: parent.right; anchors.rightMargin: 28; y: 179; width: 150; height: 60; radius: 24
                normal: T.line; pressed: T.down
                onTapped: if (plane.dumpSaid !== 1 && plane.dumpSaid !== 2) plane.command(31, 0)
                Say { anchors.centerIn: parent; text: plane.w("Uložit"); weight: 5 }
            }
        }
        Rectangle {                                // 0.7.0
            visible: page.part === 1
            width: 708; height: 176; radius: 32; color: T.card
            Switch { objectName: "swChip"; x: 28; width: 652; height: 72; label: plane.w("Mapu mezi budíky počítá videočip"); on: plane.dimChip === 1; onChosen: plane.command(5, yes ? 1 : 0) }
            Say { objectName: "chipSays"; x: 28; y: 70; width: 652; height: 96; color: T.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 3
                  text: plane.w("Uleví procesoru, hlavně při širším okolí. Platí, až iPhone odpojíš a připojíš. Kdyby se CarPlay sekal nebo zamrzl, vypni to. V autě nevyzkoušeno.") }
        }
    }
}
