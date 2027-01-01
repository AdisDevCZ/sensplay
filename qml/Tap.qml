// 0.8.1: plocha pro prst. V autě (první jízda s 0.8.0) se ťuknutí často neprovedlo a jedno ťuknutí na ikonu Nastavení stisklo i tlačítko, které se pod prstem objevilo na nové stránce.
// Proto: 1) platí místo, kam prst dopadl; zvednout se smí až o `slack` bodů vedle (MouseArea sama chce dopad i zvednutí uvnitř); 2) dotyk, který dopadl do 300 ms po změně
// stránky nebo do 250 ms po předchozím platném ťuknutí, se nebere (plane.settling, plane.tapping; obojí měří Timer, ne hodiny jednotky, které se za jízdy seřizují): kdyby jednotka doručila jeden dotyk dvakrát, platí jednou. Ta druhá prodleva platí jen do 40 bodů od místa posledního ťuknutí (dvojí doručení padá na stejné místo, rychlé ťukání jinam má platit) a `quick` (číselník, kde se táž číslice píše dvakrát) ji nemá vůbec; 3) dopad a zvednutí jdou do záznamu jako příkazy 61 až 65: jen místo na obrazovce a čas, nic jiného.
import QtQuick 2.0

MouseArea {
    id: tap
    property int slack: 40
    property bool dull: false                      // dopadl hned po změně stránky
    property bool quick: false                     // rychlé ťukání za sebou je tu v pořádku (číslice)
    signal tapped()
    function note(what, x, y) { var p = tap.mapToItem(null, x, y); plane.touched(what, p.x, p.y); return p }
    onPressed: {
        var p = tap.mapToItem(null, mouse.x, mouse.y)
        dull = plane.settling || (plane.tapping && !quick && Math.abs(p.x - plane.tapX) <= 40 && Math.abs(p.y - plane.tapY) <= 40)
        note(dull ? 65 : 61, mouse.x, mouse.y)
    }
    onReleased: {
        var ok = !dull && mouse.x > -slack && mouse.x < width + slack && mouse.y > -slack && mouse.y < height + slack
        var p = note(ok ? 62 : 63, mouse.x, mouse.y)
        if (ok) { plane.tapNow(p.x, p.y); tapped() }
    }
    onCanceled: plane.touched(64, 0, 0)
}
