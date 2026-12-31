// Tlak jedné pneumatiky
import QtQuick 2.0
import "Theme.js" as T

Column {
    id: tyre
    property int millibar: -1
    property bool toRight: false
    width: 140
    Say { width: parent.width; horizontalAlignment: tyre.toRight ? Text.AlignRight : Text.AlignLeft; text: plane.bars(tyre.millibar); weight: 5; font.pixelSize: 56; color: plane.isLow(tyre.millibar) ? T.amber : T.text }
    Say { width: parent.width; horizontalAlignment: tyre.toRight ? Text.AlignRight : Text.AlignLeft; text: tyre.millibar < 0 ? "" : "bar"; font.pixelSize: 26; color: T.sub }
}
