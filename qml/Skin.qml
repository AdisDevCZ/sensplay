// 0.8.0: barvy zvoleného motivu (Skins.js). Jedna instance v main.qml, id skin; stránky čtou skin.card a podobně, takže se po změně motivu překreslí
import QtQuick 2.0
import "Skins.js" as S

QtObject {
    property var now: S.pick(plane.theme, plane.tone)
    // vše ostatní jen z now, aby se při změně nepotkal nový motiv se starými barvami
    property int theme: now.n
    property int tone: now.t
    property real round: now.round
    property bool outline: now.outline
    property string file: now.file                 // přípona souborů stránek motivu, u původního vzhledu prázdná
    property string icons: now.icons
    property string car: now.cars
    property color wall: now.wall
    property color card: now.card
    property color line: now.line
    property color down: now.down
    property color faint: now.faint
    property color dim: now.dim
    property color text: now.text
    property color sub: now.sub
    property color pale: now.pale
    property color go: now.go
    property color goDown: now.goDown
    property color amber: now.amber
    property color amberDown: now.amberDown
    property color switched: now.switched
    property color off: now.off
    property color knobOn: now.knobOn
    property color knobOff: now.knobOff
    property color white: now.white
    property color whiteDown: now.whiteDown
    property color dark: now.dark
    property color top: now.top
    property color bottom: now.bottom
    property color says: now.says
    property color accent: now.accent
    property color rule: now.rule
}
