// Plocha, na kterou se dá ťuknout. 0.8.0: zaoblení se násobí podle motivu (skin.round), proto je plocha uvnitř a ne sám prvek.
// kind 0 je plocha v barvě karty, 1 vedlejší tlačítko (barva skin.line), 2 vybraná nebo jinak barevná plocha. V motivech s obrysem (Klid, Krajina) je z 0 a 1 jen obrys
import QtQuick 2.0

Item {
    id: press
    property int kind: 0
    property color normal: kind === 1 ? skin.line : skin.card
    property color pressed: skin.down
    property real radius: 32
    property bool lined: kind < 2 && skin.outline      // 2: vybraná nebo jinak barevná plocha, ta obrys nemá
    property alias color: back.color
    signal tapped()
    Rectangle { anchors.fill: parent; visible: press.lined; radius: back.radius; color: skin.line }
    Rectangle { id: back; anchors.fill: parent; anchors.margins: press.lined ? 2 : 0; radius: Math.max(0, press.radius * skin.round - (press.lined ? 2 : 0)); color: area.pressed ? press.pressed : press.lined ? skin.wall : press.normal }
    property alias quick: area.quick
    Tap { id: area; anchors.fill: parent; onTapped: press.tapped() }
}
