// 0.8.0: stránka „Motiv a auto“: výběr motivu vzhledu a jeho barvy s živým náhledem úvodní stránky; dole cesta na stránku auta (model, lak, pozadí).
// Ťuknutí platí hned. Po instalaci platí původní vzhled; zvolené se ukládá (příkaz 57: motiv + 8 × barva; barva 7 = ta, kterou měl motiv naposled).
// Míry: návrh motivů
import QtQuick 2.0
import "Skins.js" as S
import "Models.js" as M

Item {
    id: page
    Head { x: 20; y: 20; width: 708; title: plane.w("Motiv a auto"); to: "set" }
    Rectangle {                                    // náhled: sama úvodní stránka zmenšená, bez dotyků
        objectName: "themeLive"
        x: 26; y: 110; width: 344; height: 393; color: skin.line
        Item {
            x: 2; y: 2; width: 340; height: 389; clip: true
            Loader { width: 748; height: 856; scale: 340 / 748; transformOrigin: Item.TopLeft; source: "Home" + skin.file + ".qml" }
            MouseArea { anchors.fill: parent }
        }
    }
    Repeater {
        model: S.themes.length
        Press {
            objectName: "theme" + index
            property bool on: index === skin.theme
            x: 392; y: 110 + 101 * index; width: 328; height: 90; radius: 24
            kind: on ? 2 : 0; normal: on ? skin.white : skin.card; pressed: on ? skin.white : skin.down
            onTapped: if (!on) plane.command(57, index + 8 * 7)
            Say { objectName: "themeName" + index; x: 24; anchors.verticalCenter: parent.verticalCenter; text: S.label(S.themes[index], plane.lang); font.pixelSize: 30; color: parent.on ? skin.dark : skin.text }
        }
    }
    Say { x: 28; y: 520; text: plane.lang === 1 ? "Colour" : "Barva"; font.pixelSize: 28 }      // ve Words.js je „Barva“ lak auta (Paint)
    Repeater {
        model: S.themes[skin.theme].tones.length
        MouseArea {
            objectName: "tone" + index
            x: 28 + 138 * index; y: 558; width: 138; height: 120
            onClicked: if (index !== skin.tone) plane.command(57, skin.theme + 8 * index)
            Rectangle { visible: index === skin.tone; anchors.horizontalCenter: parent.horizontalCenter; y: 4; width: 74; height: 74; radius: 37; color: skin.text }
            Rectangle { visible: index === skin.tone; anchors.horizontalCenter: parent.horizontalCenter; y: 8; width: 66; height: 66; radius: 33; color: skin.wall }
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; y: 13; width: 56; height: 56; radius: 28; color: S.themes[skin.theme].tones[index].dot }
            Say { objectName: "toneName" + index; anchors.horizontalCenter: parent.horizontalCenter; y: 86; font.pixelSize: 23; text: S.label(S.themes[skin.theme].tones[index], plane.lang); color: index === skin.tone ? skin.text : skin.sub }
        }
    }
    Rectangle { x: 28; y: 688; width: 692; height: 2; color: skin.rule }
    // 0.8.0: dojezd na palivo vedle data na úvodní stránce (příkaz 58, po instalaci vypnuto); je tady, protože se hned ukáže v náhledu. Elektrický dojezd jednotka nemá
    Switch { objectName: "swRange"; x: 28; y: 692; width: 692; height: 76; label: plane.w("Dojezd na palivo vedle data"); on: plane.rangeOn === 1; onChosen: plane.command(58, yes ? 1 : 0) }
    Rectangle { x: 28; y: 770; width: 692; height: 2; color: skin.rule }
    Say { x: 28; y: 786; height: 56; verticalAlignment: Text.AlignVCenter; text: skin.theme === 0 ? plane.w("Auto a pozadí") : plane.w("Auto"); font.pixelSize: 28 }
    Say { objectName: "carSays"; anchors.right: toLook.left; anchors.rightMargin: 18; y: 786; height: 56; verticalAlignment: Text.AlignVCenter; color: skin.sub; font.pixelSize: 24; width: Math.min(implicitWidth, 280); elide: Text.ElideRight
          text: plane.ownCar === 1 ? plane.w("vlastní obrázek") : plane.w(M.models[M.known(plane.model)].name) + (skin.theme === 0 ? ", " + plane.w(M.scenes[M.knownScene(plane.scene)].name) : "") }
    Press { id: toLook; objectName: "toCarLook"; x: 570; y: 786; width: 150; height: 56; radius: 22; kind: 1; onTapped: plane.scr = "look"; Say { anchors.centerIn: parent; text: plane.w("Upravit"); weight: 5; font.pixelSize: 24 } }
}
