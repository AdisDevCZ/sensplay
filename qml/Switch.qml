// Řádek s přepínačem
import QtQuick 2.0

Item {
    id: item
    property string label: ""
    property bool on: false
    signal chosen(bool yes)
    height: 76
    Say { anchors.verticalCenter: parent.verticalCenter; text: item.label; font.pixelSize: 28 }
    Rectangle {
        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
        width: 92; height: 56; radius: 28
        color: item.on ? skin.switched : skin.off
        Rectangle { x: item.on ? 40 : 4; y: 4; width: 48; height: 48; radius: 24; color: item.on ? skin.knobOn : skin.knobOff }
    }
    MouseArea { anchors.fill: parent; onClicked: item.chosen(!item.on) }
}
