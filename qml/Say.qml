// Text. weight: 4, 5 nebo 6, jak silné je písmo
import QtQuick 2.0
import "Theme.js" as T

Text {
    property int weight: 4
    color: T.text
    font.family: plane.face(weight)
    font.pixelSize: 26
}
