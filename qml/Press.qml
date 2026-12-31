// Plocha, na kterou se dá ťuknout
import QtQuick 2.0
import "Theme.js" as T

Rectangle {
    id: press
    property color normal: T.card
    property color pressed: T.down
    signal tapped()
    radius: 32
    color: area.pressed ? pressed : normal
    MouseArea { id: area; anchors.fill: parent; onClicked: press.tapped() }
}
