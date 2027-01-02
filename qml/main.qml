// CarPlay V60 - stránka: domovská obrazovka s údaji o voze, a místo pro obraz z iPhonu.
// Vychází z CarPlay Full 0.6.16 (qml/main.qml), odkud je i pořadí, v jakém se žádá o CarPlay a o celé zobrazení.
//
// The window covers all 768 x 1024 pixels, see-through; shell.cpp sets the properties below. 748 x 856 of it are the app's in full view. The core draws the
// iPhone's picture over this page, around the tab that leads home.
//
// What is on the screen is one word, scr: "home", "car", "set", "lab", or "cp". CarPlay is asked for while it is "cp", and only then.
// On an IHU 3.0 (`under`) the picture lies under this page and only in full view, so the page is see-through there.
import QtQuick 2.0
import "Words.js" as W
import "Skins.js" as Sk
import "Models.js" as Mo

Item {
    id: plane
    width: 768; height: 1024

    property int safeX: 0
    property int safeY: 0
    property int safeWidth: 0
    property int safeHeight: 0
    property int freeY: 0                         // on the home screen the unit takes the touches above this
    property int layoutState: 0                   // 2: closed on the home screen, 3: open there, 4: full view
    property int car: 0                           // the car's CarPlay program. -3: another app shows CarPlay already, -2: another one than we know, -1: out of reach, 0: not found yet, 1: there, 2: with an iPhone
    property int sum: 0                           // with car -2: the checksum of that program, to be reported
    property int under: 0                         // 1: an IHU 3.0. It is told before `car` is
    property int size: 0                          // 0: the car's own, 1: full once the iPhone is unplugged, 2: full
    property int live: 0                          // 0: no, 1: the iPhone is asked, 2: its picture is there, 3: it connects once more for the full size (an IHU 3.0), below 0: why it ended
    property int pictureHeight: 0                 // of the iPhone's picture while it is on the screen
    property int dim: 0                           // the iPhone's map on the driver display: 0 off, 1 waits for the iPhone, 2 it has to be connected again, 3 it is asked, 4 it sends none, 5 there; below 0: why not (DIM_ in carplay_core.h)
    property int dimRate: 0                       // pictures a second that were chosen, 0: never
    property int ownCar: 0                        // 0.7.0: 1: the owner's own picture of the car is in data/auto.png
    property int ownKept: 0                       // 1: a picture is kept but was turned off, as the app ended while the page read it
    property int ownSaid: 0                       // what came of taking it from a stick: 1 taken, -1 no stick, -2 no auto.png, -3 over a megabyte, -4 no PNG, -5 over 1320 x 580, -6 the unit did not keep it
    property int dimTyped: 0                      // 0.7.0: 1: the second screen is told with its type, for adapters without a cable
    property int dimChip: 0                       // 1: the car's video chip decodes the map, 0: the processor
    property int route: 0                         // who guides a route: 0 nobody, 1 the iPhone, 2 the car's own navigation, which ends the iPhone's
    property int pinch: 0                         // two fingers on CarPlay: 0 off, 1 waits for the iPhone, 2 it has to be connected again, 3 on; -1: not on this unit, -2: not with this iPhone (PINCH_ in carplay_core.h)
    property int lent: 0                          // 1: the reversing camera, a call or a dark screen has the screen, 2: for three seconds after that
    // from car.c: -1 is not known
    property int carState: 0                      // -2: the app ended while it asked for something, which is left out now, -1: this unit says nothing, 0: not asked yet, 1: it says something
    property int tyre0: -1                        // thousandths of a bar: front left, front right, rear left, rear right
    property int tyre1: -1
    property int tyre2: -1
    property int tyre3: -1
    // the unit's clock
    property int clock: -1                        // minutes since midnight, -1: the unit does not know the time
    property int day: 0
    property int month: 0
    property int weekday: 0                       // 0: Sunday
    property int range: -1                        // 0.8.0: the range on fuel as the car says it, -1: not known
    property int rangeOn: 0                       // shown next to the date, if the driver wants it (command 58)
    property string rangeText: rangeOn === 1 && range > 0 && carState === 1 ? range + " km" : ""
    property int logFull: 0                       // 0.7.0, a trial's switch: 1: the car's own notes of its restarts and its values byte by byte go along with the log
    property int lang: 0                          // 0.7.0: the language of the page and of what is drawn between the dials: 0 Czech, 1 English
    property int langSet: 1                       // what was chosen: 0 as the unit has it, 1 Czech, 2 English
    function w(s) { return lang === 1 && W.en[s] !== undefined ? W.en[s] : s }      // every text of the pages goes through this; Words.js has the English
    property int dialIdle: 3                      // 0.7.0, between the dials while no iPhone guides: 0 the clock and the date, 1 the clock, 2 the song that plays, 3 nothing of ours (the car's own window)
    property int dialGuided: 0                    // and while one does: 0 its map, 1 the map and the song under it, 2 the clock
    property int dialPlain: 0                     // 1: black behind the clock instead of the hills
    property int dialTint: 0                      // the colour of the clock and the text, 0 to 3 (Dials.qml)
    property int dimFarSlow: 0                    // 1: the wider view was too much for the unit, so the near one is in use until the wider one is chosen again
    property int paint: 0                         // the car's paint and wheels on the home page and the tile (Paint.js)
    property int wheel: 0
    property int scene: 0                         // what lies behind the car: 0 the hills, 1 black, 2 a studio, 3 northern lights (Models.js)
    property int model: 0                         // which car is drawn there (Models.js): 0 the basic picture with its paint and wheels, else a sketch
    property int dialClock: 0                     // 1: the clock is between the dials while nobody guides
    property int logSaid: 0                       // the log for a USB stick. 1: on its way, 2: it is there, 3: no stick, 4: the stick did not take it
    // what was chosen
    property int autoCarPlay: 0
    property int autoConnect: 0                   // 1: an iPhone that is connected opens CarPlay. 0.6.1: off unless chosen; full view comes either way, with the page that was there
    property int navApp: 0                        // 0.6.1: what the arrow of the home page opens: 0 Waze, 1 Google Maps, 2 Apple's Maps (carplay_open's 1, 4, 5)
    property int keepSize: 0                      // 0.6.1, a trial: 1: iPhones are told the large size even after the app has ended
    property int cameraBack: 0                    // 0.6.1, a trial: 1: an app that the home button put into its tile during the camera goes back to full view some seconds after it
    property int homeButton: 1                    // the tab at the top of CarPlay
    property int strip: 0                         // 1: touches above the picture, in the unit's own strip, come to the app
    property int dock: 0                          // 1: the car is an icon in the Dock of the iPhone; -1: there is no such Dock, so there is the tab at the top; 0: neither for the moment
    // ---- 0.6: three things to try out, each off until it is turned on (Lab.qml) ----
    property int songOn: 0                        // the song under the map on the driver display
    property int songState: 0                     // -2: its place was not found, -1: another program than the one that was looked at, 0: off, 1: waits for an iPhone, 2: looks for the place, 3: reads
    property int songIs: 0
    property int songPlays: 0
    property int songSeconds: -1                  // -1: not known
    property string songTitle: ""
    property string songArtist: ""
    property int tapFuse: 1                       // 0.8.3: a press that the unit takes back at once counts as a tap (Tap.qml; command 67 turns it off and on)
    property int iconFill: 0                      // 0.8.0: an icon that is missing in the car's menu is put there again at the app's next start (command 59)
    property int iconSaid: 0                      // what the start found: tens the menu's icon, ones the store's; 1 there and ours, 2 there and another, 3 not there, 4 put there, 5 not known
    property int dumpSaid: 0                      // the copy of the car's CarPlay program for a USB stick. 1: reads, 2: writes, 3: done, 4: no stick, 5: the stick did not take it, 6: there is no such program yet. 0.8.3: 7: kept in the unit, 8 and 9: kept, and no stick or the stick did not take it, 10: no room in the unit, 11: copies to the stick
    property int dev: 0                           // 0.8.0: 1: the part "Pro vývojáře" is open (kept). Opened by seven taps on the title of the settings and a code; what lies behind it is safe for anybody
    property int devSaid: 0                       // what the program said to the last code: 0 nothing yet, 1 right, 2 wrong
    property int appVer: 0                        // the app's version as major << 16 | minor << 8 | patch, for the page to show
    property int theme: 0                         // 0.8.0: the look (Skins.js): 0 the one of old, which it is after the installation, 1 tiles, 2 Nordic calm, 3 landscape
    property int tone: 0                          // and which of its colours
    Skin { id: skin }
    property bool devPad: false                   // the keys for the code are open over the settings
    property int keyOn: 0                         // a button on the steering wheel changes between home and CarPlay
    property int keyLearnt: 0                     // which one, 0: none yet
    property int keyLearning: 0                   // 1: the next one that is pressed is it
    property int keyCode: 0                       // the last one that came, 0: none so far
    property int keyCount: 0
    property int lateKeys: 1                      // 0: the unit's Qt lacks what reading the wheel's keys needs
    property int lateWords: 1                     // 0: it lacks what brings a song's words to the page; the line on the driver display does without
    property int keyTaps: 0                       // goes up with each press of the one that was taught
    property int dimFar: 0                        // the map on the driver display is seen from farther: 0 as it is, 1 a larger picture made to fit, 2 only the millimetres
    property int dimShows: 0                      // what the map on the driver display comes with: 0 the next turn, as it has been, 1 the time of arrival, 2 nothing
    property int boot: 0                          // start with the car. -2: the small program does not load here, -1: the manifest cannot be changed, 0: off, 1: on, 2: it has gone off by itself, 3: being tried
    onKeyTapsChanged: if (keyOn === 1 && full && lent === 0) {      // not while the camera or a call has the screen: a button on the wheel can be pressed then, a finger could not tap
        if (wants) goHome(); else if (car === 2) openCarPlay() }
    property string songLine: songIs !== 1 ? "" : songTitle + (songTitle !== "" && songArtist !== "" ? " – " : "") + songArtist
    property string songSays: {
        if (songOn !== 1) return w("Pod mapou z iPhonu uvidíš skladbu a interpreta.")
        if (songState === -1) return w("S verzí CarPlay v tomhle autě to nefunguje.")
        if (songState === -2) return w("Název skladby se nenašel. Zjistit proč pomůže soubor z auta. Patří Volvu, nikde ho nezveřejňuj.")
        if (songState === 1 || songState === 0) return w("Čekám na iPhone.")
        if (songState === 2) return w("Hledám název skladby. Pusť v iPhonu hudbu.")
        if (lateWords === 0) return w("Připraveno. Název se ukáže, až bude mezi budíky mapa.")
        return songLine !== "" ? songLine : w("Teď nic nehraje.")
    }
    // 0.7.0, on the page of the driver display: said only while the song is wanted and something stands in its way
    property string songNote: songOn !== 1 ? "" : songState === -1 ? w("V tomhle autě to nejde") : songState === -2 ? w("Název se nenašel") : songState === 2 ? w("Pusť hudbu, hledám název") : ""
    property string farNote: dimFar === 1 && dimFarSlow === 1 ? w("Širší okolí auto nezvládlo, zůstává blízké") : w("Projeví se po novém připojení iPhonu")
    property bool dumpKept: dumpSaid >= 7 && dumpSaid <= 9      // 0.8.3: the button copies what is kept in the unit to a stick
    property bool dumpBusy: dumpSaid === 1 || dumpSaid === 2 || dumpSaid === 11
    property string dumpSays: dumpSaid === 1 ? w("Načítám soubor") : dumpSaid === 2 ? w("Ukládám na flashku") : dumpSaid === 3 ? w("Uloženo na flashku") : dumpSaid === 4 ? w("Flashka není zasunutá") : dumpSaid === 5 ? w("Na flashku nejde zapsat") : dumpSaid === 6 ? w("Soubor se zatím nenašel") : dumpSaid === 7 ? w("Staženo do auta") : dumpSaid === 8 ? w("Flashka není zasunutá") : dumpSaid === 9 ? w("Na flashku nejde zapsat") : dumpSaid === 10 ? w("V jednotce není místo") : dumpSaid === 11 ? w("Kopíruju na flashku") : w("Soubor z auta")
    function hex(n) { return "0x" + (n >>> 0).toString(16).toUpperCase() }
    function keyName(n) { return n === 0x01000080 ? w("přehrát") : n === 0x01000082 ? w("předchozí") : n === 0x01000083 ? w("další") : n === 0x01000085 || n === 0x01000086 ? w("pauza") : hex(n) }
    property string keySays: lateKeys === 0 ? w("Auto aplikaci tlačítka nehlásí.") : keyLearning === 1 ? w("Stiskni tlačítko na volantu.") : keyCount === 0 ? w("Zatím žádné stisknutí.") : w("Naposled: ") + keyName(keyCode) + (keyCount > 1 ? w(", celkem ") + keyCount : "")
    property string keyHas: keyLearnt === 0 ? w("Zatím není vybrané žádné tlačítko.") : w("Vybrané tlačítko: ") + keyName(keyLearnt) + w(". Jeho běžná funkce zůstane.")
    property string bootSays: {
        if (boot === -2) return w("V tomhle autě se to nepodařilo spustit, proto je to vypnuté.")
        if (boot === -1) return w("Nastavení se nepodařilo uložit.")
        if (boot === 2) return w("Dvakrát po sobě to nevyšlo, proto se to samo vypnulo.")
        if (boot === 3) return w("Zkouším, jestli to v tomhle autě funguje.")
        if (boot === 1) return w("Začne fungovat, až auto zamkneš a pár minut počkáš. Nouzově to vypneš flashkou se složkou CarPlayV60-off.")
        return w("Aplikace se po nastartování auta otevře sama. V autě zatím nevyzkoušeno.")
    }

    property bool slow: false                     // CarPlay takes longer to open than it should
    Timer { interval: 2500; running: plane.full && plane.wants && !plane.showing && plane.car === 2; onRunningChanged: plane.slow = false; onTriggered: plane.slow = true }
    signal fullScreenAsked()
    signal command(int what, int value)           // 1: the full size, from the iPhone's next connection on; 2: show CarPlay, 0 ends it; 3: a finger comes down on it; 4: the map on the driver display, 30 or 60 a second, 0 off; 5: 1 the video chip decodes it, 0 the processor; 6: 2 or 1 fingers;
                                                  // 10, 11: autoCarPlay, homeButton; 13: the page shows the car's values, 0: not; 14: ask once more for what was left out; 15: the log to a USB stick; 20: dialClock; 21: the iPhone is to open an app of its own: 1 Waze, 2 music, 3 the telephone; 37: cameraBack; 38: keepSize
    property string scr: "home"
    property bool large: size === 1 || size === 2 // what is wanted
    property bool full: layoutState === 4
    property bool shown: layoutState === 3 || layoutState === 4      // not by way of `full`, which may be a moment behind
    property bool wants: scr === "cp"
    // On an IHU 3.2 the iPhone has the screen as long as this app is on it, on every page, as in CarPlay Full. Were it the car's meanwhile, an iPhone that takes it by itself, or a call's end, would have the unit
    // switch to its own CarPlay page, and that ends this app. On the other pages the picture is only covered, so CarPlay is there at once when it is opened
    property bool holds: under === 0
    property bool cover: shown && !wants && holds
    onCoverChanged: command(18, cover ? 1 : 0)
    property int again: 0                         // so often it was taken again after the iPhone had given it back
    property bool showing: shown && wants && live === 2 && (full || !under)
    property bool away: under === 1 && !full && !opening      // on the home screen of an IHU 3.0, where there is no picture

    // ---- by itself: full view when the app is opened with an iPhone, or an iPhone is connected ----
    // Never around the reversing camera or a call. The camera leaves an app in full view where it is (both times in the car on 30 December 2026), so an app that is in its tile then
    // has been put there by the home button. Asked for full view about a second after that, another app froze the unit and had it restart (Lysview, issue 14; what caused it is not proven)
    property bool homeSeen: false                 // 0.8.0: the home page has been in view, so it is loaded; the tile likewise
    property bool tileSeen: false
    property bool later: false                    // three seconds after the start: the one that has not been seen is loaded too, bit by bit
    Timer { objectName: "later"; interval: 3000; running: plane.safeWidth > 0 && !plane.later; onTriggered: plane.later = true }
    property bool fresh: true                     // not in full view since the app was opened
    property bool opening: false                  // just opened: goes to full view as soon as an iPhone is there
    function begin() { scr = autoCarPlay === 1 ? "cp" : "home" }
    // 0.8.3: the app is opened and an iPhone is connected already. "CarPlay when an iPhone connects" means that one too: who has turned that on and not "CarPlay when the app opens"
    // got the home page then, and took the switch for broken (reported from one car). Asked when the app comes to its tile afresh, and when the iPhone that was there before the app is found: not after the driver has gone to the home page himself
    property bool leftByHand: false               // 0.8.3: the driver has gone to the home page himself, with this iPhone. Until it is gone or he opens CarPlay, nothing opens it for him: not a tile that the unit hides and shows again for a camera either
    function there() { if (autoConnect === 1 && car === 2 && !wants && !leftByHand) openCarPlay() }
    onAutoCarPlayChanged: if (layoutState === 0) begin()      // told once before the page has its place. After that it is for the next opening
    onLayoutStateChanged: {
        if (layoutState === 4) homeSeen = true; else if (layoutState > 0) tileSeen = true      // 2 and 3: the tile is what is seen
        if (layoutState !== 3) back.stop()
        if (layoutState === 2) { fresh = true; opening = false; backDue = false; begin() }
        else if (layoutState === 3) { if (fresh && !opening) { opening = true; patience.restart(); if (car === 2) { goFull.restart(); there() } } }
        else if (layoutState === 4) { fresh = false; opening = false }
    }
    onShownChanged: if (shown) { if (wants || holds) goLive.restart() } else { goLive.stop(); gaveBack.stop(); command(2, 0) }
    property int carBefore: 0
    onCarChanged: {
        var plugged = car === 2 && carBefore === 1      // not one that was there when the app came up
        var found = car === 2 && carBefore === 0        // 0.8.3: that one
        carBefore = car
        if (car !== 2) { gaveBack.stop(); join.stop(); again = 0; leftByHand = false; return }
        if (plugged && shown && (autoConnect === 1 || holds && !opening)) { opening = false; join.n = 0; join.restart() }      // without CarPlay only where the page holds the screen, as the core knows of the camera then
        if (opening) goFull.restart()
        if (found && shown) there()
        if ((wants || holds) && !large) command(1, 1)        // as in openCarPlay(), for an iPhone that comes later
        if (shown && (wants || holds)) goLive.restart()
    }
    Timer { id: patience; interval: 120000; onTriggered: plane.opening = false }      // an iPhone that comes much later does not take the screen
    Timer { id: goFull; interval: 400; onTriggered: { if (plane.lent !== 0) plane.opening = false; if (plane.opening && plane.layoutState === 3 && plane.car === 2) plane.toFull() } }      // the unit is still moving the tile
    // 0.6.1, only if chosen (Lab.qml). The home button during the camera leaves the app in its tile; the driver would rather have it back. Full view asked for about a second after the home button
    // froze another app's unit (Lysview, issue 14), so this waits until the core has seen no camera for three seconds (lent 0) and a second and a half more, asks once, and only if the app was in
    // full view when the camera came and nothing else has happened since. In this car a tap asked for full view 2 and 9 seconds after such a camera, and it came (the log of 31 December 2026)
    property bool backDue: false
    property int lentBefore: 0
    onLentChanged: {
        if (lent !== 0) opening = false
        if (lent === 1 && lentBefore === 0) backDue = full
        if (lent !== 0) back.stop()
        else if (backDue) { backDue = false; if (cameraBack === 1 && layoutState === 3) back.restart() }
        lentBefore = lent
    }
    Timer { id: back; objectName: "back"; interval: 1500; onTriggered: if (plane.cameraBack === 1 && plane.lent === 0 && plane.layoutState === 3) plane.toFull() }
    Timer { id: goLive; interval: 500; onTriggered: if (plane.shown && (plane.wants || plane.holds && plane.car === 2) && plane.live < 1) plane.show() }
    Timer { id: asked; interval: 1000 }           // until the answer is here, there is no button to press
    // An iPhone has just been connected while the app is open: CarPlay, in full view. First CarPlay is asked for, as the core then knows whether the camera or a call has the screen:
    // then full view is left to the driver. The unit puts an app into its tile when an iPhone comes (seen in the car), and may lose a request while it is busy, so for six seconds it is asked three times at most
    Timer {
        id: join
        property int n: 0
        interval: 300; repeat: true
        onTriggered: {
            if (plane.car !== 2 || !plane.shown) { stop(); return }
            if (++n === 1) { if (!plane.wants && plane.autoConnect === 1) plane.openCarPlay(); return }
            if (plane.lent !== 0) { stop(); return }
            var first = plane.autoConnect === 1 ? 2 : 4      // without CarPlay later: the page asks for the screen half a second after the iPhone came (goLive), and only then the core says whether the camera has it
            if (n >= first && plane.layoutState === 3 && (n - first) % 7 === 0) plane.toFull()
            if (n >= 20) stop()
        }
    }
    function toFull() { opening = false; back.stop(); backDue = false; fullScreenAsked() }
    function show() { asked.restart(); command(2, 1) }

    // ---- from page to page ----
    function openCarPlay() { leftByHand = false; scr = "cp"; if (car === 2) { if (!large) command(1, 1); if (!holds || live < 1) { goLive.stop(); show() } } }
    function goHome() {
        join.stop()
        leftByHand = true
        if (wants && !holds) { goLive.stop(); asked.stop(); gaveBack.stop(); command(2, 0) }
        scr = "home"
    }
    // The iPhone gives the screen back by itself when the car's own icon is tapped in CarPlay: that leads here too. The picture also ends when it is unplugged,
    // but then `car` is another in a moment, and CarPlay goes on by itself once it is there again
    property int liveBefore: 0
    onLiveChanged: { if (liveBefore === 2 && live === 0) gaveBack.restart(); else gaveBack.stop(); liveBefore = live }
    Timer { id: gaveBack; interval: 900; onTriggered: {
        if (!plane.shown || plane.car !== 2 || plane.live !== 0 || plane.lent !== 0 || goLive.running || asked.running) return
        if (plane.wants && plane.full) { plane.goHome(); if (plane.holds) plane.show() }      // the driver's own choice: held again, however often
        else if (plane.holds && !plane.wants && plane.again < 3) { plane.again++; plane.show() }      // given back while covered: three times in a row at most, then see slowly
    } }
    Timer { objectName: "lasts"; interval: 10000; running: plane.live === 2; onTriggered: plane.again = 0 }      // it lasts: that was no quarrel about the screen
    // Whatever was the reason that a page does not hold the screen: once a minute it is tried again, as the parking camera would end the app else
    Timer { objectName: "slowly"; interval: 60000; repeat: true; running: plane.shown && plane.holds && !plane.wants && plane.car === 2 && plane.live < 1 && plane.lent === 0; onTriggered: plane.show() }

    // the car is asked only while something of it is to be seen
    property bool seesCar: shown && !wants
    onSeesCarChanged: command(13, seesCar ? 1 : 0)

    // The iPhone is asked to open an app: the three round buttons of the home page (0.6.1; a page of its own in 0.5.0, and the car's iPhone did as asked). That goes only while it sends the map (carplay_open in carplay_core.h). CarPlay comes up at once, so that is seen what became of it
    // 0.6.1: the third way of "more around the car", by millimetres alone, is not offered any more: nobody could tell what it did. One that has it chosen is set back to none
    onDimFarChanged: if (dimFar === 2) command(35, 0)
    property bool canAsk: car === 2 && dim === 5
    function openApp(which) { if (!canAsk) return; command(21, which !== 1 ? which : navApp === 1 ? 4 : navApp === 2 ? 5 : 1); openCarPlay() }

    // ---- words ----
    property bool trouble: car < 0 || wants && live < 0
    property string says: {
        if (car === -3) return w("Už běží jiná aplikace pro CarPlay, třeba CarPlay Full. Běžet může jen jedna. Tu druhou odinstaluj, zamkni auto a nech ho asi půl hodiny stát.")
        if (car === -2) return w("Verzi CarPlay v tomhle autě aplikace zatím nezná. V autě nic nezměnila. Číslo verze: ") + (sum >>> 0).toString(16).toUpperCase() + "."
        if (car === -1) return w("Nedaří se spojit s CarPlay v autě. Nic se nezměnilo.")
        if (car === 0) return w("Hledám CarPlay v autě.")
        if (live === 3) return w("iPhone se ještě jednou připojí, aby byl CarPlay přes celou obrazovku. Trvá to asi 10 sekund.")
        if (live === -5) return w("iPhone se znovu nepřipojil. Odpoj ho a znovu připoj.")
        if (car === 1) return w("Připoj iPhone kabelem.")
        if (live === -1) return w("CarPlay se nepodařilo zobrazit.")
        if (live === -2) return w("CarPlay v autě neodpovídá.")
        if (live === -3) return w("iPhone neposlal obraz.")
        if (live === -4) return w("Auto teď nedokáže CarPlay zobrazit.")
        if (away) return w("CarPlay se ukáže, až aplikaci zvětšíš na celou obrazovku.")
        if (live === 1 || goLive.running || asked.running) return w("Otevírám CarPlay.")
        return w("iPhone je připojený.")
    }
    property string shortly: car < 0 ? w("Teď nejde spustit") : car === 0 ? w("Hledám CarPlay v autě") : car === 1 ? w("Připoj iPhone kabelem") : wants && live < 0 ? w("Zkusit znovu") : wants && live !== 2 ? w("Otevírám") : ""

    function two(n) { return n < 10 ? "0" + n : "" + n }
    property string clockText: clock < 0 ? "" : two(Math.floor(clock / 60)) + ":" + two(clock % 60)
    property string dateText: clock < 0 || day < 1 || month < 1 ? "" : w(["neděle", "pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota"][weekday]) + " " + day + (lang === 1 ? " " : ". ")
        + w(["ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince"][month - 1])

    function isLow(millibar) { return millibar >= 0 && millibar < 1900 }
    function tenths(n) { return Math.floor(n / 10) + (lang === 1 ? "." : ",") + n % 10 }
    function bars(millibar) { return millibar < 0 ? "–" : tenths(Math.round(millibar / 100)) }
    property bool lowTyre: isLow(tyre0) || isLow(tyre1) || isLow(tyre2) || isLow(tyre3)
    property var places: [w("vlevo vpředu"), w("vpravo vpředu"), w("vlevo vzadu"), w("vpravo vzadu")]
    property string lowText: {                    // which one, or that it is more than one
        var t = [tyre0, tyre1, tyre2, tyre3], n = 0, which = 0, i
        for (i = 0; i < 4; i++) if (isLow(t[i])) { n++; which = i }
        return !n ? "" : n === 1 ? w("Nízký tlak ") + places[which] : w("Nízký tlak ve ") + n + w(" pneumatikách")
    }
    property bool noTyre: tyre0 < 0 && tyre1 < 0 && tyre2 < 0 && tyre3 < 0

    property bool logWaits: false                 // for so long that the stick may be stuck
    onLogSaidChanged: logWaits = false
    Timer { interval: 20000; running: plane.logSaid === 1; onTriggered: plane.logWaits = true }
    property string logSays: logSaid === 1 ? logWaits ? w("Flashka zatím neodpovídá") : w("Ukládám na flashku") : logSaid === 2 ? w("Uloženo na flashku") : logSaid === 3 ? w("Flashka není zasunutá") : logSaid === 4 ? w("Na flashku nejde zapsat") : w("Záznam chyb")

    // ---- the map on the driver display: 60 a second, decoded by the processor, as the video chip is CarPlay's. If the processor's decoder ends the app, the core
    // takes the video chip by itself ----
    property bool dimOn: dim > 0 || dim === -4 || dim === -5      // 0.8.0: -6 je vypnuté po pádu
    property bool dimClock: dialIdle !== 3         // 0.7.0: something of ours is between the dials while nobody guides
    function dimSet(clock) { if (dimClock !== clock) command(20, clock ? 1 : 0); if (!dimOn) dimBest() }
    // 0.7.2: styl hodin. Jedno číslo: písmo v bitech 0 až 2, tloušťka 3 až 5, velikost 6 a 7, barva 8 až 10 (shell.cpp styled()). 80 je dosavadní vzhled, který kreslí obrázky
    property int clockMid: 80                     // on the home page and the tile
    property int clockDim: 80                     // between the dials
    property int clockPlace: 0                    // what the sheet changes: 0 both, 1 the page's clock, 2 the one between the dials
    property bool clockSheet: false               // the sheet with the choices is open over the lower part of the home page
    property var clockInks: ["#ffffff", "#a6ccf7", "#f0d3a0", "#b2dcc3", "#8fdde0", "#cdbdf5", "#f5bfd0", "#efe58f"]      // bílá, ledová, písková, šalvějová, tyrkysová, levandulová, růžová, citronová
    property var clockPale: ["#c5ccd4", "#85a3c6", "#c0a980", "#8eb09c", "#72b1b3", "#a497c4", "#c499a6", "#bfb772"]      // datum: táž barva na 80 %, u bílé jako dosud
    property string dimWhat: !dimOn ? w("Vypnuto") : dialGuided === 2 ? w("Hodiny") : w("Mapa")      // 0.8.0: co je mezi budíky, jedním slovem pro dlaždici a řádek motivů
    function dimTap() { if (!dimOn) scr = "dials"; else dimSwap() }      // vypnuté se zapíná až na stránce, kde stojí varování před bezdrátovým adaptérem      // totéž co ikona Budíky na původní úvodní stránce
    property string themeSays: Sk.label(Sk.themes[skin.theme], lang) + (ownCar === 1 ? "" : ", " + w(Mo.models[Mo.known(model)].name))
    property color dateInk: ((clockMid >> 8) & 7) > 0 ? clockPale[(clockMid >> 8) & 7] : skin.pale      // 0.8.0: zvolená barva hodin má přednost před barvou motivu
    function clockWith(v, k, x) { var sh = [0, 3, 6, 8][k], m = [7, 7, 3, 7][k]; return (v & ~(m << sh)) | (x << sh) }
    function clockChoose(k, x) { if (clockPlace !== 2) command(53, clockWith(clockMid, k, x)); if (clockPlace !== 1) command(54, clockWith(clockDim, k, x)) }
    function clockWhere(p) { var q = clockPlace === 2 ? clockDim : clockMid; command(55, p); if (p === 0) { command(53, q); command(54, q) } }      // „Všude“: oboje hodiny dostanou to, co bylo právě vidět v nabídce
    function clockReset() { command(55, 0); command(53, 80); command(54, 80) }
    onScrChanged: { if (scr !== "home") clockSheet = false; if (scr !== "set") devPad = false; settle.restart() }
    onFullChanged: { if (!full) { clockSheet = false; devPad = false } settle.restart() }
    // 0.8.1: po změně stránky se 300 ms nebere nový dotyk (Tap.qml). V autě jedno ťuknutí na ikonu Nastavení stisklo i tlačítko jazyka, které se pod prstem objevilo na nové stránce
    property bool settling: settle.running
    property int tapLift: 0                       // 0.8.3: o kolik bodů výš hlásí jednotka dotyk, než kde je prst (Tap.qml). 0, dokud není změřeno v autě
    property bool tapping: tapGap.running          // 250 ms po platném ťuknutí (Tap.qml). Timer, ne Date.now(): hodiny jednotky se mohou posunout zpět
    property real tapX: -100
    property real tapY: -100
    function tapNow(x, y) { tapX = x; tapY = y; tapGap.restart() }
    Timer { id: tapGap; interval: 250 }
    Timer { id: settle; interval: 300 }
    // do záznamu jen místo a čas: 61 prst dopadl, 62 zvedl se a platí, 63 zvedl se mimo, 64 dotyk si vzalo auto, 65 dopadl hned po změně stránky a nebere se. Hodnota je x * 1000 + y
    function touched(what, x, y) { command(what, Math.max(0, Math.min(999, Math.round(x))) * 1000 + Math.max(0, Math.min(999, Math.round(y)))) }
    property int dimLow: 0                        // 0.7.2
    function dimSwap() { if (dialGuided === 2) command(41, 3); else { command(41, 2); if (dialIdle === 3) command(40, 0) } }      // 0.7.2, ikona Budíky: s trasou mapa <-> vždy hodiny (kdyby bez trasy bylo okno auta, i tam hodiny a datum)
    function dimBest() { command(4, 60) }           // 0.7.0: what decodes the map is a trial's switch now (command 5), no longer set back with each turning on
    function dimOff() { command(4, 0) }
    // 0.7.0, druhé sestavení: věta platí i pro „okno auta“ a pro hodiny při trase; dřív tam stálo „Mapa je zapnutá.“, i když se mapa neukáže
    property string dimChoices: dialGuided === 2 && dialIdle === 1 ? w("Mezi budíky uvidíš vždy hodiny.") : w("S navigací v iPhonu uvidíš ") + [w("mapu"), w("mapu a skladbu"), w("hodiny")][dialGuided] + w(", bez ní ") + [w("hodiny a datum"), w("hodiny"), w("skladbu"), w("původní displej")][dialIdle] + "."
    property string dimSays: {
        if (dim === -6) return w("Minule po připojení iPhonu došlo k pádu, proto je mapa vypnutá. S bezdrátovým adaptérem ji nezapínej.")
        if (dim === -5) return w("Mapa se vypnula, aby se CarPlay nesekal. Znovu se zapne při dalším připojení iPhonu.")
        if (dim === -4) return w("Auto teď nedokáže mapu zobrazit.")
        if (dim === -3) return w("S verzí CarPlay v tomhle autě mapa zatím nefunguje.")
        if (dim === -2) return w("Nedaří se spojit s CarPlay v autě.")
        if (dim === -1) return w("Se zapnutou mapou se iPhone nepřipojil, proto se mapa vypnula.")
        if (dim > 0 && dimClock && route !== 1 && (dim === 1 || dim === 5)) return route === 2 ? w("Jedeš podle navigace v autě, proto je mezi budíky její mapa.") : dimChoices
        if (dim > 0 && route === 2) return w("Jedeš podle navigace v autě. Mapa z iPhonu se ukáže, až v ní trasu zrušíš.")
        if (dim === 0) return w("Zatím pokus: zapínej jen ve stojícím autě. S bezdrátovým adaptérem nezapínej, systém auta se může restartovat.")
        if (dim === 1) return w("V nastavení auta zapni mapu na displeji řidiče a v jeho navigaci nezadávej trasu. Pak připoj iPhone.")
        if (dim === 3) return w("Čekám na mapu z iPhonu.")
        if (dim === 4) return w("Tenhle iPhone mapu neposílá.")
        if (dim === 5) return dimChoices
        return w("Odpoj iPhone a znovu ho připoj.")
    }
    property string mapHint: dim === 2 ? w("Kvůli mapě znovu připoj iPhone") : car === 2 && dim === 3 ? w("Čekám na mapu z iPhonu") : car === 2 && (dim === 0 || dim === 1) ? w("Zkratky fungují jen s mapou mezi budíky") : dim === 4 ? w("iPhone mapu neposílá") : dim === -5 || dim === -6 ? w("Mapa se vypnula") : dim < 0 ? w("Mapa teď nejde") : ""
    property string pinchSays: {
        if (pinch === -3) return w("Po připojení iPhonu došlo k pádu, proto je to vypnuté.")
        if (pinch === -2) return w("S tímhle iPhonem to nejde. Jedním prstem ano.")
        if (pinch === -1) return w("S verzí CarPlay v tomhle autě to nefunguje.")
        if (pinch === 0) return w("Když CarPlay přestane reagovat na dotyk, vypni to.")
        if (pinch === 2) return w("Odpoj iPhone a znovu ho připoj.")
        return w("Funguje po připojení iPhonu. Mapy Apple od iOS 26.")
    }

    // Until a typeface is there, and where it cannot be read, the unit's own is used
    FontLoader { id: face4; source: "pismo400.ttf" }
    FontLoader { id: face5; source: "pismo500.ttf" }
    FontLoader { id: face6; source: "pismo600.ttf" }
    Text { id: own; visible: false }
    function face(weight) { var f = weight === 6 ? face6 : weight === 5 ? face5 : face4; return f.status === FontLoader.Ready ? f.name : own.font.family }

    Rectangle {
        id: box
        objectName: "box"
        visible: plane.safeWidth > 0
        x: plane.safeX; y: plane.safeY
        width: plane.safeWidth; height: plane.safeHeight
        clip: true
        color: plane.showing && plane.under ? "transparent" : skin.wall
        Rectangle {                                // under every page but the home screen, which has its picture
            anchors.fill: parent; visible: plane.full && !plane.showing && plane.scr !== "home"
            gradient: Gradient { GradientStop { position: 0; color: skin.top } GradientStop { position: 1; color: skin.bottom } }
        }

        // 0.8.0: dlaždice, úvodní stránka a nastavení podle motivu (Skins.js). Dnešní vzhled má soubory bez přípony, motiv Dlaždice 2, Skandinávský klid 3, Krajina 6
        // Z dlaždice a úvodní stránky je vidět vždy jen jedna. Ta druhá se i se svými velkými obrázky načte až 3 vteřiny po startu a po částech, aby na ni první obraz nečekal
        // (rychlejší start); když ji řidič otevře dřív, načte se hned. Načítají se jen soubory a obrázky zvoleného motivu
        Loader { objectName: "tile"; anchors.fill: parent; visible: !plane.full && !plane.showing; active: plane.tileSeen || plane.later; asynchronous: !plane.tileSeen; source: skin.theme === 0 ? "Tile.qml" : "TileM.qml" }
        Loader { objectName: "home"; anchors.fill: parent; visible: plane.full && plane.scr === "home"; active: plane.homeSeen || plane.later; asynchronous: !plane.homeSeen; source: "Home" + skin.file + ".qml" }
        Loader { objectName: "car"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "car"; source: "Car.qml" }
        Loader { objectName: "set"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "set"; source: skin.theme === 1 ? "Settings2.qml" : "Settings.qml" }
        Loader { objectName: "theme"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "theme"; source: "Themes.qml" }
        Loader { objectName: "lab"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "lab"; source: "Lab.qml" }
        Loader { objectName: "dials"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "dials"; source: "Dials.qml" }
        Loader { objectName: "look"; anchors.fill: parent; onLoaded: settle.restart(); active: plane.full && plane.scr === "look"; source: "Look.qml" }

        Column {                                   // CarPlay, while there is no picture
            objectName: "wait"
            visible: plane.full && plane.wants && !plane.showing
            anchors.centerIn: parent
            width: parent.width - 96
            spacing: 36
            Say { objectName: "says"; width: parent.width; horizontalAlignment: Text.AlignHCenter; text: plane.says; weight: 5; font.pixelSize: 34; wrapMode: Text.WordWrap }
            Press {                                // only where it does not go on by itself
                objectName: "again"
                visible: !asked.running && !goLive.running && (plane.car === 2 ? plane.live < 1 : plane.car === 1 && !plane.large)
                width: parent.width; height: 110
                kind: 2; normal: skin.go; pressed: skin.goDown
                onTapped: { if (!plane.large) plane.command(1, 1); if (plane.car === 2) plane.show() }
                Say { objectName: "againText"; anchors.centerIn: parent; text: plane.car === 1 ? w("Zvětšit na celou obrazovku") : plane.live < 0 ? w("Zkusit znovu") : "CarPlay"; weight: 6; font.pixelSize: 36; color: skin.theme === 0 ? skin.text : skin.dark }      // 0.8.0: na barvě motivu je text tmavý
            }
        }
        Say {
            objectName: "small"
            x: 140; width: parent.width - 180
            anchors.bottom: parent.bottom; anchors.bottomMargin: 36
            visible: plane.full && plane.showing && plane.pictureHeight > 0 && plane.pictureHeight < 600
            color: skin.sub; font.pixelSize: 24; wrapMode: Text.WordWrap
            text: w("CarPlay zvětšíš tak, že iPhone odpojíš a znovu připojíš. Když to nepomůže, zamkni auto a nech ho asi půl hodiny stát.")
        }
        MouseArea {
            objectName: "touch"
            anchors.fill: parent; enabled: plane.showing
            property bool inFull: false               // a finger that came down in full view and lets go on the home screen is no tap there
            onPressed: { inFull = plane.full; if (inFull) plane.command(3, 1) }
            onClicked: if (!inFull && !plane.full) plane.toFull()
        }
        Press {                                    // where nothing goes on by itself
            objectName: "cpBack"
            visible: plane.full && plane.wants && !plane.showing && (plane.car !== 2 || plane.slow)
            x: 20; y: 20; width: 76; height: 76; radius: 38
            onTapped: plane.goHome()
            Image { anchors.centerIn: parent; source: "img/zpet.png" }
        }
    }
    // The way home from CarPlay: a car as one more icon in the iPhone's Dock, behind its four. The core draws it over the picture (screen_icon in carplay_core.h) and finds out whether the Dock is there;
    // here is only the place for the finger. Where the Dock is not, or there is no picture yet, it is a small tab at the top. That hangs 28 rows into the picture, which is drawn around it: its place is in
    // shell.cpp too. Once a touch from the unit's strip above the picture has come, it moves up there and hides nothing of CarPlay
    property bool homeWanted: full && wants && homeButton === 1
    MouseArea {
        id: dockArea
        objectName: "dockArea"
        enabled: plane.homeWanted && plane.showing && plane.dock === 1
        x: plane.safeX + 524; y: plane.safeY + 762; width: 74; height: 90
        property bool down: enabled && pressed && containsMouse
        onDownChanged: plane.command(19, down ? 1 : 0)
        onClicked: plane.goHome()
    }
    Rectangle {
        objectName: "toHome"
        visible: homeArea.enabled
        x: 226; width: 92; radius: 16
        y: plane.strip === 1 ? 4 : plane.safeY - 12; height: plane.strip === 1 ? 48 : 40
        color: homeArea.pressed ? "#39414b" : "#000000"
        Image { objectName: "homeCar"; anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom; anchors.bottomMargin: plane.strip === 1 ? 11 : 1; source: "img/auto-domu.png" }
    }
    MouseArea {                                    // takes touches a little beside the tab too: TAB_MORE and TAB_BELOW in carplay_core.h
        id: homeArea
        objectName: "homeArea"
        enabled: plane.homeWanted && (plane.dock === -1 || !plane.showing)
        x: 196; y: 0; width: 152; height: plane.strip === 1 ? plane.safeY : plane.safeY + 36
        onPressed: if (plane.strip !== 1 && mouse.y < plane.safeY) plane.command(16, 1)
        onClicked: plane.goHome()
    }
}
