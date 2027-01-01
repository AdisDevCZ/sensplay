// 0.8.0, motiv Dlaždice: volba z několika možností jako řada polí bez zaoblení. Vybrané pole má barvu motivu; u dvojice Vypnuto/Zapnuto je vybrané „Vypnuto“ šedé
import QtQuick 2.0

Item {
    id: seg
    property variant labels: [plane.w("Vypnuto"), plane.w("Zapnuto")]
    property int at: 0
    property bool binary: true
    property string name: ""
    signal chosen(int which)
    height: 56
    Repeater {
        model: seg.labels.length
        Press {
            objectName: seg.name + index
            property bool on: index === seg.at
            radius: 0
            x: Math.round(seg.width * index / seg.labels.length); width: Math.round(seg.width * (index + 1) / seg.labels.length) - x; height: seg.height
            normal: !on ? skin.line : seg.binary && index === 0 ? skin.off : skin.go; pressed: on ? normal : skin.down
            onTapped: if (!on) seg.chosen(index)
            Say { anchors.centerIn: parent; text: seg.labels[index]; font.pixelSize: 23; color: !parent.on ? skin.sub : seg.binary && index === 0 ? skin.text : skin.dark }
        }
    }
}
