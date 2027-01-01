// Pneumatiky
import QtQuick 2.0
import "Places.js" as P

Item {
    id: page
    Head { x: 20; y: 20; width: 708; title: plane.w("Pneumatiky") }

    property bool leads: plane.carState === -2     // na něco se přestalo ptát
    property bool hint: leads || plane.noTyre       // pak je dole karta a auto je o to menší
    property real size: hint ? 0.84 : 1
    Item {
        x: 212; y: 119; width: 324; height: 706
        scale: page.size; transformOrigin: Item.Top
        Image { source: "img/shora.png" }
        Image { objectName: "kolo0"; x: P.at.kolo0[0]; y: P.at.kolo0[1]; visible: plane.isLow(plane.tyre0); source: "img/kolo0.png" }
        Image { objectName: "kolo1"; x: P.at.kolo1[0]; y: P.at.kolo1[1]; visible: plane.isLow(plane.tyre1); source: "img/kolo1.png" }
        Image { objectName: "kolo2"; x: P.at.kolo2[0]; y: P.at.kolo2[1]; visible: plane.isLow(plane.tyre2); source: "img/kolo2.png" }
        Image { objectName: "kolo3"; x: P.at.kolo3[0]; y: P.at.kolo3[1]; visible: plane.isLow(plane.tyre3); source: "img/kolo3.png" }
    }
    // číslo je ve výšce svého kola
    Tyre { x: 40; y: 71 + 136 * page.size; toRight: true; millibar: plane.tyre0 }
    Tyre { x: 568; y: 71 + 136 * page.size; millibar: plane.tyre1 }
    Tyre { x: 40; y: 71 + 551 * page.size; toRight: true; millibar: plane.tyre2 }
    Tyre { x: 568; y: 71 + 551 * page.size; millibar: plane.tyre3 }

    Press {
        objectName: "carHint"
        x: 20; width: 708; height: 104
        anchors.bottom: parent.bottom; anchors.bottomMargin: 20
        visible: page.hint
        pressed: page.leads ? skin.down : skin.card
        onTapped: if (page.leads) plane.command(14, 0)
        Say {
            objectName: "carSays"
            anchors.centerIn: parent; width: 640; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; font.pixelSize: 27
            text: page.leads ? plane.w("Aplikace minule při zjišťování tlaku spadla, proto ho teď nezjišťuje. Ťuknutím to zkusíš znovu.")
                : plane.carState === 0 ? plane.w("Zjišťuju tlak v pneumatikách.") : plane.w("Auto tlak v pneumatikách aplikaci neposílá.")
        }
    }
}
