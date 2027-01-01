// Auto na úvodní stránce, v dlaždici a v náhledu, leží na pozadí z M.scene(). Základní obrázek: vrstvy laku a kol, načte se jen to, co je zvolené.
// Skica modelu: jedna vrstva místo toho všeho.
// Vlastní obrázek z flashky má přednost před modelem i lakem: když je načtený, kreslí se jen on
import QtQuick 2.0
import "Models.js" as M
import "Paint.js" as P

Item {
    id: picture
    property bool tile: false
    property bool plain: false                     // 0.8.0: bez skici modelu; motivy ji kreslí samy ve své barvě (CarM.qml)
    property string end: tile ? "-d.png" : ".png"
    property int model: M.known(plane.model)
    property variant box: M.place(model, tile)
    property variant paint: P.paints[plane.paint] || P.paints[0]
    property variant wheel: P.wheels[plane.wheel] || P.wheels[0]
    property alias ownBad: mine.bad
    property alias own: mine.ready                 // 0.7.0: vlastní obrázek z flashky je načtený: místo auta, laku a kol
    Image { objectName: "car"; source: picture.model === 0 && !mine.ready ? (picture.tile ? "img/uvod-dlazdice.png" : "img/uvod.png") : "" }
    OwnCar { id: mine; tile: picture.tile }
    Image { objectName: "paint"; visible: !mine.ready; x: (picture.tile ? picture.paint.tile : picture.paint.at)[0]; y: (picture.tile ? picture.paint.tile : picture.paint.at)[1]; source: picture.model === 0 && picture.paint.file ? "img/auto/" + picture.paint.file + picture.end : "" }
    Image { objectName: "wheel"; visible: !mine.ready; x: (picture.tile ? picture.wheel.tile : picture.wheel.at)[0]; y: (picture.tile ? picture.wheel.tile : picture.wheel.at)[1]; source: picture.model === 0 && picture.wheel.file ? "img/auto/" + picture.wheel.file + picture.end : "" }
    Image { objectName: "sketch"; visible: !mine.ready; x: picture.box[0]; y: picture.box[1]; width: picture.box[2]; height: picture.box[3]; smooth: true; source: picture.model && !picture.plain ? skin.now.n === 0 && skin.now.t > 0 ? skin.now.cars + M.models[picture.model].file + ".png" : "img/modely/" + M.models[picture.model].file + ".png" : "" }
    //      // 0.8.0: původní vzhled v jiné barvě má i kresbu auta v jejím tónu (tytéž kresby, 600 široké)
}
