// 0.8.0: auto na stránkách motivů. Skica modelu je hotový obrázek v tónu barvy motivu (img/m/auta, 600 široký, těsně oříznutý): šířka wide, spodní hrana floor;
// když by přesáhla strop roof, zmenší se celá a zůstane na středu. Základní obrázek s lakem a vlastní obrázek z flashky kreslí dál CarPicture, jen zmenšený:
// v původním rozložení stojí auta koly na řádku 602 a začínají ve sloupci 40 při šířce 669 (Models.js)
import QtQuick 2.0
import "Models.js" as M

Item {
    id: car
    property real at: 94                         // levý kraj (left, top a bottom má Item pro kotvy, proto jiná jména)
    property real wide: 560
    property real floor: 452
    property real roof: 0
    property int model: M.known(plane.model)
    property bool drawn: model > 0 && !old.own
    Item {
        width: 748; height: 856; visible: !car.drawn
        x: car.at - 40 * scale; y: car.floor - 602 * scale
        scale: car.wide / 669; transformOrigin: Item.TopLeft
        CarPicture { id: old; plain: true }
    }
    Image {
        objectName: "sketchM"
        property real k: Math.min(car.wide / 600, car.roof > 0 && implicitHeight > 0 ? (car.floor - car.roof) / implicitHeight : 9)
        visible: car.drawn; smooth: true
        source: car.model && skin.now.n > 0 ? skin.now.cars + M.models[car.model].file + ".png" : ""
        width: 600 * k; height: implicitHeight * k
        x: car.at + (car.wide - width) / 2; y: car.floor - height
    }
}
