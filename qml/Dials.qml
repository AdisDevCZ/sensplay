// Mezi budíky (0.7.0): co je na displeji řidiče v okně mezi budíky a jak to vypadá
import QtQuick 2.0

Item {
    id: page
    property variant tints: ["#ffffff", "#a6ccf7", "#f0d3a0", "#b2dcc3"]      // stejné jako v dial.c
    property color ink: ((plane.clockDim >> 8) & 7) > 0 ? plane.clockInks[(plane.clockDim >> 8) & 7] : (tints[plane.dialTint] || "#ffffff")
    Head { x: 20; y: 20; width: 708; title: plane.w("Mezi budíky"); to: "set" }
    Row {
        anchors.right: parent.right; anchors.rightMargin: 20; y: 28; spacing: 8
        Repeater {
            model: [plane.w("Vypnuto"), plane.w("Zapnuto")]
            Press {
                objectName: "dials" + index
                property bool on: (index === 1) === plane.dimOn
                width: 140; height: 60; radius: 24
                kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
                onTapped: if (on) return; else if (index === 0) plane.dimOff(); else plane.dimBest()
                Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 26; color: parent.on ? skin.dark : skin.text }
            }
        }
    }
    // Náhled: jak okno vypadá, když nejedeš podle navigace. Kreslí ho tahle stránka, na displeji řidiče ho kreslí aplikace sama (dial.c)
    Rectangle {
        objectName: "preview"
        x: 20; y: 108; width: 708; height: 170; radius: 32 * skin.round; color: "#000000"
        Item {
            x: 259; width: 190; height: 170
            Image { objectName: "hills"; visible: plane.dialPlain !== 1 && plane.dialIdle !== 3; source: visible ? "img/nahled-hory.png" : "" }
            Say {
                objectName: "previewClock"
                visible: plane.dialIdle < 2 || (plane.dialIdle === 2 && plane.songLine === "")
                anchors.horizontalCenter: parent.horizontalCenter; y: plane.dialIdle === 1 ? 58 : 44
                text: plane.clockText !== "" ? plane.clockText : "12:00"; weight: 5; font.pixelSize: 46; color: page.ink      // 0.7.2: barva zvolená ve stylu hodin má přednost; písmo náhled neukazuje
            }
            Say {
                objectName: "previewDate"
                visible: plane.dialIdle === 0 || (plane.dialIdle === 2 && plane.songLine === "")
                anchors.horizontalCenter: parent.horizontalCenter; y: 102
                text: plane.dateText !== "" ? plane.dateText : plane.w("čtvrtek 31. prosince"); font.pixelSize: 13; color: Qt.darker(page.ink, 1.28)
            }
            Image { visible: previewSong.visible; anchors.horizontalCenter: parent.horizontalCenter; y: 40; source: "img/nahled-nota.png" }
            Say {
                id: previewSong; objectName: "previewSong"
                visible: plane.dialIdle === 2 && plane.songLine !== ""
                x: 4; y: 72; width: 182; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight
                text: plane.songTitle !== "" ? plane.songTitle : plane.songArtist; weight: 6; font.pixelSize: 19; color: page.tints[plane.dialTint] || "#ffffff"
            }
            Say {
                visible: previewSong.visible && plane.songTitle !== ""
                x: 4; y: 100; width: 182; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight
                text: plane.songArtist; font.pixelSize: 12; color: "#b2bcc7"
            }
            Say {
                objectName: "previewOwn"
                visible: plane.dialIdle === 3
                anchors.centerIn: parent; text: plane.w("okno auta"); font.pixelSize: 20; color: skin.dim
            }
        }
    }
    Rectangle {
        x: 20; y: 290; width: 708; height: 546; radius: 32 * skin.round; color: skin.card
        Say { objectName: "dimSays"; x: 28; y: 12; width: 652; height: 62; text: plane.dimSays; color: skin.sub; font.pixelSize: 24; wrapMode: Text.WordWrap; elide: Text.ElideRight; maximumLineCount: 2; verticalAlignment: Text.AlignVCenter }
        Repeater {
            model: 3
            Item {
                id: line
                property int which: index
                property int now: which === 0 ? plane.dialIdle : which === 1 ? plane.dialGuided : plane.dimFar === 1 ? 1 : 0
                property variant words: which === 0 ? [plane.w("Hodiny a datum"), plane.w("Jen hodiny"), plane.w("Co hraje"), plane.w("Okno auta")] : which === 1 ? [plane.w("Mapa"), plane.w("Mapa a co hraje"), plane.w("Hodiny")] : [plane.w("Blízké okolí"), plane.w("Širší okolí")]
                property variant wide: which === 0 ? [206, 154, 134, 134] : which === 1 ? [180, 276, 180] : [212, 212]
                x: 28; y: 80 + 114 * index; width: 652; height: 104
                Say { text: line.which === 0 ? plane.w("Když nejedeš podle navigace") : line.which === 1 ? plane.w("Když jedeš podle navigace v iPhonu") : plane.w("Záběr mapy"); font.pixelSize: 24; color: skin.sub }
                Say {
                    objectName: line.which === 1 ? "songNote" : line.which === 2 ? "farNote" : ""
                    visible: line.which > 0; anchors.right: parent.right; y: 3; width: line.which === 1 ? 250 : 500; horizontalAlignment: Text.AlignRight; elide: Text.ElideLeft
                    text: line.which === 1 ? plane.songNote : line.which === 2 ? plane.farNote : ""; font.pixelSize: 21; color: skin.sub
                }
                Row {
                    y: 38; spacing: 8
                    Repeater {
                        model: line.words.length
                        Press {
                            objectName: (line.which === 0 ? "idle" : line.which === 1 ? "guided" : "far") + index
                            property bool on: index === line.now
                            width: line.wide[index]; height: 60; radius: 24
                            kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
                            // Širší okolí, které auto nestíhalo, jde zvolit znovu: tím se zkusí ještě jednou
                            onTapped: if (!on || (line.which === 2 && index === 1 && plane.dimFarSlow === 1)) plane.command(line.which === 0 ? 40 : line.which === 1 ? 41 : 35, index)
                            Say { anchors.centerIn: parent; text: line.words[index]; weight: 5; font.pixelSize: 25; color: parent.on ? skin.dark : skin.text }
                        }
                    }
                }
            }
        }
        Item {
            x: 28; y: 422; width: 652; height: 112
            Say { text: plane.w("Pozadí za hodinami"); font.pixelSize: 24; color: skin.sub }
            Row {
                y: 38; spacing: 8
                Repeater {
                    model: [plane.w("Hory"), plane.w("Žádné")]
                    Press {
                        objectName: "plain" + index
                        property bool on: index === plane.dialPlain
                        width: [118, 132][index]; height: 60; radius: 24
                        kind: on ? 2 : 1; normal: on ? skin.white : skin.line; pressed: on ? skin.whiteDown : skin.down
                        onTapped: if (!on) plane.command(42, index)
                        Say { anchors.centerIn: parent; text: modelData; weight: 5; font.pixelSize: 25; color: parent.on ? skin.dark : skin.text }
                    }
                }
            }
            Say { x: 340; text: plane.w("Barva hodin a textu"); font.pixelSize: 24; color: skin.sub }
            Row {
                x: 336; y: 34; spacing: 14
                Repeater {
                    model: page.tints.length
                    Rectangle {
                        objectName: "tint" + index
                        width: 68; height: 68; radius: 34; color: index === plane.dialTint ? "#ffffff" : skin.card
                        Rectangle { anchors.centerIn: parent; width: 60; height: 60; radius: 30; color: skin.card }
                        Rectangle { anchors.centerIn: parent; width: 48; height: 48; radius: 24; color: page.tints[index] }
                        MouseArea { anchors.fill: parent; onClicked: if (index !== plane.dialTint) plane.command(43, index) }
                    }
                }
            }
        }
    }
}
