// 0.7.0: vlastní obrázek auta z flashky. Leží na pozadí bez auta (img/prazdno.png, img/prazdno-dlazdice.png).
// Soubor smí mít nejvýš 1320 × 580 bodů (car.h), tedy dvojnásobek rámečku.
// Vejde se do rámečku, vystředí se a stojí na jeho spodní hraně, takže kola jsou vždy na stejné zemi. Když ho Qt nenačte, zůstane auto, se kterým aplikace přišla.
import QtQuick 2.0
Item {
    id: own
    property bool tile: false
    property bool ready: plane.ownCar === 1 && photo.status === Image.Ready
    property bool bad: plane.ownCar === 1 && photo.status === Image.Error      // 0.7.2: uložený soubor Qt nepřečte
    // 0.8.0: obrázek se stranami 712 : 332 je „celý“: leží přesně tam, kde do 0.7.2 leželo auto majitele (5, 317, 712 × 332; v dlaždici 181, 204, 558 × 260), a stín pod něj se nekreslí, má ho v sobě
    property bool whole: photo.implicitHeight > 0 && Math.abs(photo.implicitWidth / photo.implicitHeight - 712 / 332) < 0.01
    x: whole ? (tile ? 181 : 5) : tile ? 212 : 44; y: whole ? (tile ? 204 : 317) : tile ? 198 : 310; width: whole ? (tile ? 558 : 712) : tile ? 517 : 660; height: whole ? (tile ? 260 : 332) : tile ? 227 : 290
    Image { visible: own.ready && !own.whole; source: own.ready ? "img/stin.png" : ""; anchors.horizontalCenter: parent.horizontalCenter; width: photo.paintedWidth * 1.06; height: parent.height * .2; y: parent.height * .86; smooth: true }
    Image { id: photo; objectName: "own"; visible: own.ready; anchors.fill: parent; source: plane.ownCar === 1 ? "../../data/auto.png" : ""; fillMode: Image.PreserveAspectFit; verticalAlignment: Image.AlignBottom; smooth: true; cache: false
            sourceSize.width: own.tile ? 558 : 712 }      // Qt ho načte nejvýš tak široký, jak se kreslí: větší obrázek nestojí paměť navíc
}
