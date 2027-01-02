// 0.8.3: malý čerpací stojan před dojezdem na palivo. Jen plné obdélníky v barvě textu, žádný obrázek: barva se řídí motivem
import QtQuick 2.0

Item {
    id: pump
    property color ink: skin.sub
    width: 24; height: 26
    Rectangle { x: 2; y: 1; width: 13; height: 3; color: pump.ink }       // skříň: rám okénka
    Rectangle { x: 2; y: 1; width: 3; height: 11; color: pump.ink }
    Rectangle { x: 12; y: 1; width: 3; height: 11; color: pump.ink }
    Rectangle { x: 2; y: 10; width: 13; height: 13; color: pump.ink }     // skříň pod okénkem
    Rectangle { x: 0; y: 23; width: 17; height: 3; color: pump.ink }      // podstavec
    Rectangle { x: 15; y: 14; width: 5; height: 2; color: pump.ink }      // hadice
    Rectangle { x: 19; y: 7; width: 2; height: 13; color: pump.ink }
    Rectangle { x: 17; y: 18; width: 4; height: 2; color: pump.ink }
    Rectangle { x: 18; y: 4; width: 4; height: 4; color: pump.ink }       // pistole
}
