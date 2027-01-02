// 0.8.1: plocha pro prst. V autě (první jízda s 0.8.0) se ťuknutí často neprovedlo a jedno ťuknutí na ikonu Nastavení stisklo i tlačítko, které se pod prstem objevilo na nové stránce.
// Proto: 1) platí místo, kam prst dopadl; zvednout se smí až o `slack` bodů vedle (MouseArea sama chce dopad i zvednutí uvnitř); 2) dotyk, který dopadl do 300 ms po změně
// stránky nebo do 250 ms po předchozím platném ťuknutí, se nebere (plane.settling, plane.tapping; obojí měří Timer, ne hodiny jednotky, které se za jízdy seřizují): kdyby jednotka doručila jeden dotyk dvakrát, platí jednou. Ta druhá prodleva platí jen do 40 bodů od místa posledního ťuknutí (dvojí doručení padá na stejné místo, rychlé ťukání jinam má platit) a `quick` (číselník, kde se táž číslice píše dvakrát) ji nemá vůbec; 3) dopad a zvednutí jdou do záznamu jako příkazy 61 až 65: jen místo na obrazovce a čas, nic jiného.
// 0.8.3: záznam z auta s 0.8.2 (2. 1. 2027, 204 dotyků): jednotka 75 stisků v nových motivech do 5 ms sama zrušila (onCanceled) a k tomu dotyku už nic neposlala; v Původním motivu žádný.
// Proč, nevíme: v Qt 5.1.1 na počítači se to zopakovat nepodařilo. Proto dvě věci: 1) dotyková plocha je prázdná a kresba je její soused, jako v Původním motivu (Press.qml);
// 2) pojistka nezávislá na příčině: stisk zrušený do 60 ms platí jako ťuknutí v místě dopadu (příkaz 66 do záznamu). Vypíná se v Pokusech (plane.tapFuse). Pozdější zrušení se dál nebere.
// plane.tapLift posune plochu pro prst proti kresbě; je 0, domněnka o posunu se nepotvrdila.
import QtQuick 2.0

Item {
    id: tap
    property int slack: 40
    property bool dull: false                      // dopadl hned po změně stránky
    property bool quick: false                     // rychlé ťukání za sebou je tu v pořádku (číslice)
    property alias pressed: area.pressed
    signal tapped()
    MouseArea {
        id: area
        objectName: "finger"
        y: -plane.tapLift; width: tap.width; height: tap.height
        function note(what, x, y) { var p = area.mapToItem(null, x, y); plane.touched(what, p.x, p.y); return p }
        property real downX: 0
        property real downY: 0
        Timer { id: young; interval: 60 }           // a press that the unit takes back sooner than this is taken for a tap
        onPressed: {
            var p = area.mapToItem(null, mouse.x, mouse.y)
            downX = p.x; downY = p.y
            tap.dull = plane.settling || (plane.tapping && !tap.quick && Math.abs(p.x - plane.tapX) <= 40 && Math.abs(p.y - plane.tapY) <= 40)
            note(tap.dull ? 65 : 61, mouse.x, mouse.y)
            if (tap.dull) young.stop(); else young.restart()
        }
        onReleased: {
            young.stop()
            var ok = !tap.dull && mouse.x > -tap.slack && mouse.x < width + tap.slack && mouse.y > -tap.slack && mouse.y < height + tap.slack
            var p = note(ok ? 62 : 63, mouse.x, mouse.y)
            if (ok) { plane.tapNow(p.x, p.y); tap.tapped() }
        }
        onCanceled: {
            plane.touched(64, 0, 0)
            if (!young.running) return
            young.stop()
            if (plane.tapFuse !== 1) return
            plane.touched(66, downX, downY)
            plane.tapNow(downX, downY); tap.tapped()
        }
    }
}
