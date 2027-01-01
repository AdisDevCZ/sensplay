// Tlačítko CarPlay na úvodní stránce a v dlaždici. Stav pod ním je jen tehdy, když CarPlay nejde hned otevřít
import QtQuick 2.0

Press {
    id: button
    property bool ready: plane.car === 2
    kind: ready ? 2 : 0; normal: ready ? skin.go : skin.card; pressed: ready ? skin.goDown : skin.down
    Column {
        x: 32; anchors.verticalCenter: parent.verticalCenter
        Say { text: "CarPlay"; weight: 6; font.pixelSize: 42 }
        Say { objectName: "cpText"; visible: text !== ""; width: Math.min(implicitWidth, button.width - 130); elide: Text.ElideRight; text: plane.shortly !== "" ? plane.shortly : plane.songOn === 1 ? plane.songLine : ""; color: button.ready ? skin.text : skin.sub }      // 0.6: když nic nebrání, je tu skladba (jen se zapnutou volbou)
    }
    Image { anchors.right: parent.right; anchors.rightMargin: 32; anchors.verticalCenter: parent.verticalCenter; source: "img/dal.png" }
}
