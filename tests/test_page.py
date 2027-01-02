#!/usr/bin/env python3
"""Drives the packaged page on a PC the way carplay-core/example/shell.cpp does on the unit.

  python carplay-core/build.py --app . && python tests/test_page.py [folder for screenshots]

Needs PySide6. A PC has Qt 6, the unit Qt 5.1. carplay-core/tests/test_unit.py runs the program itself."""
import os
import sys
import time
import traceback

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QObject, QPoint, QPointF, Qt, QUrl, qInstallMessageHandler  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQml import QQmlExpression  # noqa: E402
from PySide6.QtQuick import QQuickItem, QQuickView  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "pkg")
SHOTS = sys.argv[1] if len(sys.argv) > 1 else None
warnings, failed, commands, full = [], [], [], []


def broken(*what):                                             # else Qt keeps the program alive after an error
    traceback.print_exception(*what); sys.stdout.flush(); os._exit(1)


sys.excepthook = broken


def check(what, ok, seen=""):
    print(("ok    " if ok else "FAILED") + " " + what + ("" if ok else "   " + str(seen)))
    if not ok:
        failed.append(what)


app = QGuiApplication(sys.argv[:1])
qInstallMessageHandler(lambda kind, where, text: warnings.append(text))
view = QQuickView()
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.resize(768, 1024)
view.setSource(QUrl.fromLocalFile(os.path.join(PKG, "qml", "main.qml")))
if view.errors(): print("FAILED", *[e.toString() for e in view.errors()], sep="\n"); sys.stdout.flush(); os._exit(1)
view.show()
root = view.rootObject()


def part(name, among=None):
    """by its name, also inside a Repeater, which findChild does not see"""
    for item in [root] if among is None else among.childItems():
        found = item if item.objectName() == name else part(name, item)
        if found: return found


VERSION_NAME = __import__("re").search(r"VersionName\s*=\s*(\S+)", open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "app.conf"), encoding="utf-8").read()).group(1)      # never written out here: a test with last version's number fails for no fault of the program
VERSION_WORD = (int(VERSION_NAME.split(".")[1]) << 8) | int(VERSION_NAME.split(".")[2])
touches = []                                                            # 0.8.1: what the page says of every finger (commands 61 to 65) is kept apart
root.command.connect(lambda what, value: (touches if 61 <= what <= 65 else commands).append((what, value)))
root.fullScreenAsked.connect(lambda: full.append(1))


def tell(**values):
    for k, v in values.items():
        root.setProperty(k, v)
    QTest.qWait(60)


def place(state):
    """what the test car's unit said for the home screen and for full view"""
    x, y, w, h, free = (8, 320, 748, 576, 499) if state == 3 else (10, 56, 748, 856, 56)
    tell(safeX=x, safeY=y, safeWidth=w, safeHeight=h, freeY=free, layoutState=state)


def look(name):
    """a screenshot, and whether every visible text and button is inside the app's place and clear of the others"""
    box, areas = part("box"), []
    inside = box.mapRectToScene(box.boundingRect())

    def walk(item):
        if not item.isVisible() or item.objectName() == "themeLive":      # the small home page on the theme's page is a picture of it: its texts are looked at on the home page itself
            return
        text = item.property("text")
        if text and item.property("contentWidth") is not None:
            r = item.mapRectToScene(item.boundingRect()); w = item.property("contentWidth"); how = QQmlExpression(view.rootContext(), item, "1 * horizontalAlignment").evaluate(); how = how[0] if isinstance(how, tuple) else how
            r.setX(r.x() + (r.width() - w) * {2: 1, 4: 0.5}.get(int(how), 0)); r.setWidth(w)
            up = item.parentItem().mapRectToScene(item.parentItem().boundingRect())
            check("%s: inside: %s" % (name, text), inside.contains(r) and not item.property("truncated") and item.property("contentHeight") <= item.height() + 1, r)
            check("%s: inside what holds it: %s" % (name, text), not up.width() or not up.height() or up.adjusted(-1, -4, 1, 4).contains(r), (r, up))
            areas.append((r.adjusted(0, 4, 0, -4), text))      # a line is higher than its letters
        for c in item.childItems():
            walk(c)
    walk(box)
    for i, (a, s) in enumerate(areas):
        for b, t in areas[i + 1:]:
            if a.intersects(b):
                check("%s: '%s' and '%s' are apart" % (name, s, t), False, (a, b))
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        view.grabWindow().save(os.path.join(SHOTS, name + ".png"))


def tap(name):
    QTest.qWait(330 if root.property("settling") else 270 if root.property("tapping") else 0)                      # 0.8.1: the page takes no finger for 300 ms after it has changed
    item = part(name)
    if name == "toSet" and scr() != "home": print("WRONG PAGE for toSet:", scr()); return      # 0.8.1: up to 0.8.0 such a tap fell on the language button, which lay at the same place, and nobody saw
    if item is None: print('NO PART', name, scr(), touches[-8:], commands[-4:])
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint() - QPoint(0, root.property("tapLift") or 0))      # 0.8.3: where the unit says the finger is
    QTest.qWait(30)


def over(name, change):
    """a finger comes down, the page changes, and the finger lets go at the same place"""
    item = part(name); at = item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at); QTest.qWait(30); change()
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at); QTest.qWait(30)


def did(what, *expected):
    """the commands since the last time"""
    check(what, commands == list(expected), commands); commands.clear()


def asked(what, times):
    """how often full view was asked for since the last time"""
    check(what, len(full) == times, full); full.clear()


wait = QTest.qWait
def status(image): v = QQmlExpression(view.rootContext(), image, "1 * status").evaluate(); return int(v[0] if isinstance(v, tuple) else v)      # of an Image: 1 is ready, 0 none, 3 an error
shown = lambda name: bool(part(name)) and part(name).isVisible()
text = lambda name: part(name).property("text") if shown(name) else ""
among = lambda name, inner: (lambda i: i.property("text") if i and i.isVisible() else "")(part(inner, part(name)))
digits = lambda: [i.property("source").toString().split("/")[-1][:-4] for i in part("clock").childItems() if "source" in [i.metaObject().property(k).name() for k in range(i.metaObject().propertyCount())]]
says = lambda: text("says")
button = lambda: text("againText") if shown("again") else ""
scr = lambda: root.property("scr")
clear = lambda: part("box").property("color").alpha() == 0
quiet = lambda *what: [commands.remove(c) for c in list(commands) if c[0] == 13]

# ---- opened without an iPhone, and without the car's values ----
place(3); wait(700); did("the tile: the car is asked for its values, CarPlay is not asked for", (18, 1), (13, 1)); asked("nor full view", 0)
check("it is the home screen's tile", shown("tile") and scr() == "home" and among("tile", "cpText") == "Hledám CarPlay v autě", among("tile", "cpText")); look("tile, looking")
check("the time is not known: no date, and no wrong one", not shown("tileDate"))
tell(car=1, size=1); wait(600); look("tile, no iPhone"); check("no iPhone: said", among("tile", "cpText") == "Připoj iPhone kabelem"); did("nothing by itself"); asked("no full view either", 0)
tell(clock=8 * 60 + 5, day=30, month=12, weekday=3); look("tile, date"); check("the date", text("tileDate") == "středa 30. prosince", text("tileDate")); check("0.6.1: and the clock, under it, left of the car", shown("tileClock") and part("tileDate").y() == 36 and part("tileClock").y() >= part("tileDate").y() + 40 and part("tileClock").y() + 68 <= 179 and part("tileClock").x() + part("tileClock").width() <= 210, (part("tileClock").y(), part("tileClock").width(), part("tileDate").y()))
high = part("tileDate").property("contentHeight"); tell(day=28, month=11, weekday=4); wait(60); check("0.7.2: the longest Czech date keeps its size", text("tileDate") == "čtvrtek 28. listopadu" and part("tileDate").property("contentHeight") == high, (text("tileDate"), part("tileDate").property("contentWidth"))); tell(lang=1, day=30, month=9, weekday=3); wait(60); check("a long English one is smaller and a fifth shorter than it would be", text("tileDate") == "Wednesday 30 September" and part("tileDate").property("contentHeight") < high and part("tileDate").x() + part("tileDate").property("contentWidth") <= 345, (text("tileDate"), part("tileDate").property("contentWidth")))
for m in range(7): tell(model=m); wait(120); look("tile, long English date, model %d" % m)
tell(day=31, month=12, weekday=4, model=6); wait(120); check("a middle one", text("tileDate") == "Thursday 31 December" and part("tileDate").x() + part("tileDate").property("contentWidth") <= 345, part("tileDate").property("contentWidth")); look("tile, middle English date, model 6"); tell(lang=0, model=0, day=30, month=12, weekday=3); wait(120)
tap("tileArea"); asked("a tap leads to full view", 1); check("with the home screen", scr() == "home"); place(4); did("without CarPlay")
tell(clock=-1, day=0, month=0); look("home, no time"); check("the time is not known: neither clock nor date", not shown("clock") and not text("date"), text("date"))
tell(clock=8 * 60 + 5, day=30, month=12, weekday=3); look("home, time"); check("the clock, with its nought", root.property("clockText") == "08:05" and shown("clock") and digits() == ["h0", "h8", "hx", "h0", "h5"], digits()); check("and the date", text("date") == "středa 30. prosince")
for m in (0, 599, 600, 659, 1200, 1439): tell(clock=m); check("the time at %d" % m, digits() == ["h" + c if c != ":" else "hx" for c in "%02d:%02d" % divmod(m, 60)], digits())
for w, name in enumerate(("neděle", "pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota")): tell(weekday=w); check(name, text("date").startswith(name + " "), text("date"))
for m, name in enumerate(("ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince")): tell(month=m + 1, day=28, weekday=1); look("home, month %d" % (m + 1)); check(name, text("date") == "pondělí 28. " + name, text("date"))
place(3); look("tile, long date"); place(4); commands.clear(); asked("nothing of it asks for anything", 0)
check("nothing that the driver display has too: no fuel use, no state of the tyres, and the range only if the driver turns it on (0.8.0)", not any(part(n) for n in ("average", "status", "tileRange")) and not shown("range") and not shown("low"))
tell(carState=-1); look("home, silent car"); check("a car that says nothing: no word of it here", not shown("low")); tell(carState=1); tap("toCar"); check("the car sends no tyres: there is no page of them", scr() == "home")
tell(tyre0=2400, tyre1=2400, tyre2=2350, tyre3=2400); look("home, all well"); check("tyres are well: not a word", not shown("low"))

# ---- the tyres ----
tap("toCar"); check("a tap on the car: the tyres", scr() == "car" and not shown("carHint") and not any(shown("kolo%d" % i) for i in range(4))); look("car, all well"); did("nothing is asked for anew")
for i, where in enumerate(("vlevo vpředu", "vpravo vpředu", "vlevo vzadu", "vpravo vzadu")):
    tell(**{"tyre%d" % i: 1875}); look("car, low %d" % i); check("%s: marked, and no other" % where, [k for k in range(4) if shown("kolo%d" % k)] == [i])
    tap("back"); check("said on the home screen", text("lowText") == "Nízký tlak " + where, text("lowText")); look("home, low %d" % i); tap("toCar"); tell(**{"tyre%d" % i: 2400})
tell(tyre0=1500, tyre1=0); check("two", root.property("lowText") == "Nízký tlak ve 2 pneumatikách"); tell(tyre2=1000, tyre3=1899); look("car, all low"); check("four", root.property("lowText") == "Nízký tlak ve 4 pneumatikách"); tap("back"); look("home, all low"); tap("low"); check("a tap on the warning: the tyres", scr() == "car")
tell(tyre0=1900, tyre1=2400, tyre2=2400, tyre3=4000); check("1.9 bar is not low", not shown("kolo0") and not root.property("lowTyre")); check("rounded", root.bars(2350) == "2,4" and root.bars(2349) == "2,3" and root.bars(-1) == "–" and root.bars(0) == "0,0", (root.bars(2350), root.bars(2349)))
tell(tyre1=-1); look("car, one unknown"); check("one that is not known: a dash, no warning", not shown("kolo1") and not shown("carHint")); tell(tyre0=-1, tyre2=-1, tyre3=-1); check("none is known: not low", not any(shown("kolo%d" % i) for i in range(4)))
for state, why in ((0, "Zjišťuju"), (-1, "neposílá"), (1, "neposílá"), (-2, "minule při zjišťování tlaku spadla")): tell(carState=state); look("car, state %d" % state); check("%d: %s" % (state, why), why in text("carSays"), text("carSays"))
tap("carHint"); did("left out: a tap asks once more", (14, 0)); tell(carState=-1); tap("carHint"); did("nothing to press where the car says nothing"); check("and it stays", scr() == "car")
tell(carState=-2, tyre0=2400, tyre1=2400, tyre2=2400, tyre3=1800); look("car, left out and low"); tell(carState=1, tyre3=2400); tap("back"); check("back leads home", scr() == "home"); tell(carState=-2, tyre0=-1, tyre1=-1, tyre2=-1, tyre3=-1); tap("toCar"); check("left out: its page can be reached, to ask once more", scr() == "car"); tap("back"); tell(carState=1); tap("toSet"); look("set")

# ---- settings ----
commands.clear(); tap("swAuto"); did("CarPlay first: on", (10, 1)); tell(autoCarPlay=1); check("and stays where it is", scr() == "set" and part("swAuto").property("on")); tap("swAuto"); did("off", (10, 0)); tell(autoCarPlay=0)
tap("swConnect"); did("CarPlay when an iPhone comes: on", (17, 1)); tell(autoConnect=1); check("shown", part("swConnect").property("on")); look("set, connect"); tap("swConnect"); did("off", (17, 0)); tell(autoConnect=0)
for said, words in ((1, "Ukládám"), (2, "Uloženo"), (3, "není"), (4, "nejde zapsat"), (0, "Záznam")): tell(logSaid=said); look("set, log %d" % said); check("the log, %d: said" % said, words in text("logSays"), text("logSays")); tap("saveLog"); did("to be saved", *([(15, 0)] if said != 1 else []))
check("what to do for it: said", "zasuň flashku" in text("logMore"), text("logMore")); tell(logSaid=1); root.setProperty("logWaits", True); look("set, log stuck"); check("a stick that does not answer is said", "neodpov" in text("logSays")); tell(logSaid=2); check("until it does", "Uloženo" in text("logSays")); check("0.7.0: and where it is then", "CarPlayV60-zaznam" in text("logMore"), text("logMore")); tell(logSaid=1); check("and anew", "Ukládám" in text("logSays")); tell(logSaid=0)
check("the tab is on after installing", root.property("homeButton") == 1 and part("swButton").property("on")); tap("swButton"); did("the button: off", (11, 0)); tell(homeButton=0); check("shown", not part("swButton").property("on")); tap("swButton"); did("on", (11, 1)); tell(homeButton=1)
# 0.7.0: which navigation the arrow of the home page opens
check("Waze as installed", part("nav0").property("on") and not part("nav1").property("on") and not part("nav2").property("on")); tap("nav0"); did("what is chosen is not chosen again")
tap("nav1"); did("Google Maps", (39, 1)); tell(navApp=1); check("shown", part("nav1").property("on") and not part("nav0").property("on")); tap("nav2"); did("Apple's", (39, 2)); tell(navApp=2); look("set, navigation"); tap("nav0"); did("and Waze again", (39, 0)); tell(navApp=0)
# 0.7.0: the language: one button that goes round, with the language's own name on it
check("Czech as installed", text("languageSays") == "Čeština", text("languageSays")); tap("language"); did("English", (46, 2)); tell(langSet=2, lang=1); check("its name in English", text("languageSays") == "English"); look("set, English")
check("and the page is English", among("set", "ownSays").startswith("Car's own CarPlay") and part("swAuto").property("label") == "Open CarPlay when the app opens", among("set", "ownSays"))
tap("language"); did("as the unit has it", (46, 0)); tell(langSet=0, lang=1); check("which may be English", text("languageSays") == "Auto: English"); tell(lang=0); check("or Czech", text("languageSays") == "Auto: čeština"); look("set, as the unit"); tap("language"); did("and Czech again", (46, 1)); tell(langSet=1, lang=0)
# 0.7.0: what is between the dials has a page of its own
check("the map is off: said beside its row", text("dialsSays") == "vypnuto", text("dialsSays")); tap("toDials"); check("its page", scr() == "dials" and part("dials0").property("on") and not part("dials1").property("on")); did("nothing by going there"); look("dials, off")
tap("dials0"); did("off is off"); tap("dials1"); did("on: 60 a second, and what decodes it is left as it was chosen", (4, 60)); tell(dimRate=60, dim=1); check("shown", part("dials1").property("on") and not part("dials0").property("on")); tap("dials1"); did("not twice")
for route in (0, 1, 2):
    for dim in (-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5): tell(dim=dim, route=route); look("dials, map %d %d" % (dim, route)); check("map %d" % dim, part("dials1").property("on") == (dim > 0 or dim in (-4, -5)) and part("dials0").property("on") != part("dials1").property("on"))
tell(route=2, dim=5); check("a route in the car's own navigation: said", "navigace v autě" in text("dimSays"), text("dimSays")); tell(route=0)
check("as installed: nothing of ours without a route, the map with one", part("idle3").property("on") and part("guided0").property("on") and part("far0").property("on") and part("plain0").property("on") and shown("previewOwn") and not shown("previewClock") and not shown("hills"))
tap("idle3"); did("what is chosen is not chosen again")
for i, (clock, date) in enumerate(((1, 1), (1, 0), (1, 1))):
    tap("idle%d" % i); did("without a route, %d" % i, (40, i)); tell(dialIdle=i, dialClock=1); look("dials, idle %d" % i)
    check("%d: shown, and the preview is like it" % i, [k for k in range(4) if part("idle%d" % k).property("on")] == [i] and (shown("previewClock"), shown("previewDate"), shown("previewSong"), shown("previewOwn"), shown("hills")) == (bool(clock), bool(date), False, False, True), (shown("previewClock"), shown("previewDate")))
check("the preview has the time and the date of the page", text("previewClock") == root.property("clockText") and text("previewDate") == root.property("dateText"), (text("previewClock"), text("previewDate")))
tell(songOn=1, songIs=1, songTitle="Želva", songArtist="Olympic", songState=3); look("dials, song"); check("the song that plays: in the preview instead of the clock", text("previewSong") == "Želva" and not shown("previewClock") and not shown("previewDate")); tell(songTitle="", songArtist="Olympic"); check("an artist alone", text("previewSong") == "Olympic")
tell(songTitle="A very long title of a song that never ends at all, never", songArtist="And a band with a long name"); wait(50); check("a long one is cut", part("previewSong").property("truncated")); tell(songIs=0, songTitle="", songArtist="")
for state, word in ((-1, "nejde"), (-2, "nenašel"), (2, "hledám"), (3, ""), (1, "")): tell(songState=state); look("dials, song state %d" % state); check("the song, %d: what stands in its way is said, else nothing" % state, word in text("songNote") and bool(word) == bool(text("songNote")), text("songNote"))
tell(songOn=0, songState=-1); check("not wanted: not a word of it", text("songNote") == ""); tell(songState=0)
tell(dim=5, route=0, dialIdle=0, dialGuided=0); check("what is between the dials when: said", text("dimSays") == "S navigací v iPhonu uvidíš mapu, bez ní hodiny a datum.", text("dimSays")); tell(dialIdle=2, dialGuided=1); check("and so", text("dimSays") == "S navigací v iPhonu uvidíš mapu a skladbu, bez ní skladbu.", text("dimSays"))
tell(dialIdle=3, dialGuided=2); check("second build: the car's own window, and the clock with a route: no word of a map that is not shown", text("dimSays") == "S navigací v iPhonu uvidíš hodiny, bez ní původní displej.", text("dimSays")); tell(route=1); check("nor while the iPhone guides", text("dimSays") == "S navigací v iPhonu uvidíš hodiny, bez ní původní displej.", text("dimSays")); tell(route=0)
tell(dialIdle=1); check("the clock either way: said in one piece", text("dimSays") == "Mezi budíky uvidíš vždy hodiny.", text("dimSays")); tell(dialIdle=0, dialGuided=0)
tap("guided1"); did("with a route: the map and the song", (41, 1)); tell(dialGuided=1); tap("guided2"); did("or the clock", (41, 2)); tell(dialGuided=2); look("dials, guided clock"); check("shown", part("guided2").property("on") and not part("guided0").property("on")); tap("guided0"); did("or the map", (41, 0)); tell(dialGuided=0)
check("the view: said when it takes effect", "novém připojení" in text("farNote"), text("farNote")); tap("far1"); did("wider", (35, 1)); tell(dimFar=1); check("shown", part("far1").property("on")); tap("far1"); did("not twice")
tell(dimFarSlow=1); look("dials, far gave way"); check("it was too much for the unit: said", "nezvládlo" in text("farNote"), text("farNote")); tap("far1"); did("and it can be chosen once more, to try again", (35, 1)); tell(dimFarSlow=0); tap("far0"); did("near", (35, 0)); tell(dimFar=0)
tell(dimFar=2); check("what 0.6.0 called the millimetres is no choice any more: shown as near", part("far0").property("on") and not part("far1").property("on")); did("and taken back by the page itself", (35, 0)); tell(dimFar=0)
tap("plain1"); did("black behind it", (42, 1)); tell(dialPlain=1); check("the preview has no hills", not shown("hills") and part("plain1").property("on")); tap("plain0"); did("the hills", (42, 0)); tell(dialPlain=0); check("there they are", shown("hills"))
for i in (1, 2, 3, 0):
    tap("tint%d" % i); did("colour %d" % i, (43, i)); tell(dialTint=i); look("dials, colour %d" % i); check("the preview's clock has it", part("previewClock").property("color").name() == ("#ffffff", "#a6ccf7", "#f0d3a0", "#b2dcc3")[i], part("previewClock").property("color").name())
tap("tint0"); did("what is chosen is not chosen again"); tell(dialTint=7); check("a number that is none: white", part("previewClock").property("color").name() == "#ffffff"); tell(dialTint=0)
tap("dials0"); did("off", (4, 0)); tell(dim=0, dimRate=0, dialIdle=3, dialClock=0); tap("back"); check("back leads to the settings", scr() == "set"); tell(dim=5); check("on: said there", text("dialsSays") == "zapnuto"); tell(dim=0)
# 0.7.0: the car's paint and wheels
tap("toLook"); tap("toCarLook")
src = lambda item: str(item.property("source").toString()).split("/")[-1]; layers = lambda among_: (src(part("paint", part(among_))), src(part("wheel", part(among_))))



# ---- 0.8: the owner's own picture of the car, which the program has copied from a stick to data/auto.png ----
from PIL import Image as Picture, ImageDraw
DATA = os.path.join(os.path.dirname(PKG), "data"); os.makedirs(DATA, exist_ok=True); OWN = os.path.join(DATA, "auto.png")
def own_picture(wide, high):
    p = Picture.new("RGBA", (wide, high), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, high // 3, wide - 1, high - high // 6), high // 5, (190, 60, 40, 255)); d.ellipse((wide // 8, high - high // 3, wide // 8 + high // 3, high - 1), (20, 20, 20, 255)); d.ellipse((wide - wide // 8 - high // 3, high - high // 3, wide - wide // 8, high - 1), (20, 20, 20, 255)); p.save(OWN)
own = lambda among_: part("own", part(among_)); came = lambda among_: src(part("car", part(among_))); place_of = lambda item: item.mapRectToScene(item.boundingRect())
if os.path.exists(OWN): os.remove(OWN)
tell(paint=11); check("the page begins with the paints, and offers the other part", shown("lookMore") and not shown("ownTake") and text("ownSays") == "")
tap("lookMore"); check("the own picture: what the file has to be is said, and that the car is the one it came with", shown("ownTake") and not shown("ownDrop") and "auto.png" in text("ownHelp") and "660" in text("ownHelp") and text("ownSays") == "Ukazuje se původní auto.", text("ownSays")); look("look, own, none")
tap("ownTake"); did("asked of the program", (49, 1))
for said, words in ((-1, "není zasunutá"), (-2, "není soubor auto.png"), (-3, "větší než 1 MB"), (-4, "není ve formátu PNG"), (-5, "1320 × 580"), (-6, "nepodařilo uložit")): tell(ownSaid=said); check("refused %d: %s" % (said, words), words in text("ownSays") and not shown("ownDrop") and layers("look") == ("", "") and came("look") == "uvod.png", text("ownSays")); look("look, own %d" % said)
own_picture(660, 278); tell(ownCar=1, ownSaid=1); wait(300)
check("taken: it is read and shown instead of the car, its paint and its wheels", status(own("look")) == 1 and own("look").isVisible() and came("look") == "" and not part("paint", part("look")).isVisible() and not part("wheel", part("look")).isVisible(), status(own("look")))
check("said, with the way back", text("ownSays") == "Obrázek je načtený." and shown("ownDrop"), text("ownSays")); look("look, own")
r = place_of(own("look")); painted = (own("look").property("paintedWidth"), own("look").property("paintedHeight")); check("as wide as its frame", (r.width(), r.height()) == (660, 290) and abs(painted[0] - 660) < 1 and abs(painted[1] - 278) < 1, (r, painted))
tap("back"); check("0.8.0: said on the page of the theme and the car", text("carSays") == "vlastní obrázek", text("carSays")); tap("back"); check("and the settings name the theme alone", text("lookSays") == "Původní", text("lookSays")); tap("back"); wait(200)
check("the home page has it, on the ground without a car", status(own("home")) == 1 and own("home").isVisible() and came("home") == "" and src(part("scene")) == "prazdno.png" and (place_of(own("home")).x(), place_of(own("home")).width()) == (place_of(part("scene")).x() + 44, 660), place_of(own("home"))); look("home, own")
place(3); wait(200); check("and the tile, smaller", status(own("tile")) == 1 and own("tile").isVisible() and came("tile") == "" and src(part("tileScene")) == "prazdno-dlazdice.png" and place_of(own("tile")).width() == 517, place_of(own("tile"))); look("tile, own"); place(4); wait(100); tell(scene=1); wait(60); check("another ground under it", src(part("scene")) == "" and own("home").isVisible()); look("home, own on black"); tell(scene=0)
tell(ownCar=0); own_picture(500, 700); tell(ownCar=1); wait(300); check("a tall one is fitted in and stands on the lower edge", status(own("home")) == 1 and abs(own("home").property("paintedHeight") - 290) < 1 and own("home").property("paintedWidth") < 220, own("home").property("paintedWidth")); look("home, own tall")
tell(ownCar=0); open(OWN, "wb").write(open(OWN, "rb").read()[:60]); tell(ownCar=1, ownSaid=1); wait(300)
check("a file that Qt cannot read: the car it came with stays, with its paint", status(own("home")) == 3 and not own("home").isVisible() and came("home") == "uvod.png" and layers("home") == ("", "") and part("paint", part("home")).isVisible(), status(own("home"))); look("home, own bad")
tap("toSet"); tap("toLook"); tap("toCarLook"); check("its page opens on the own picture and says so", shown("ownTake") and "nejde zobrazit" in text("ownSays"), text("ownSays")); look("look, own bad")
tell(ownSaid=0); wait(60); check("0.7.2: the same file after a new start, when nothing was said yet: it does not say that the own picture is shown", text("ownSays") == "Uložený obrázek nejde zobrazit, proto vidíš původní auto.", text("ownSays")); look("look, own bad after a start"); tell(ownSaid=1)
tap("ownDrop"); did("the car it came with is asked for", (49, 0)); tell(ownCar=0, ownSaid=0); os.remove(OWN); check("and shown, on the same part of the page", text("ownSays") == "Ukazuje se původní auto." and not shown("ownDrop") and layers("look") == ("", "") and status(own("look")) == 0, (text("ownSays"), layers("look"), status(own("look"))))
check("nothing is kept to try again", not shown("ownAgain")); tell(ownKept=1); check("one that a start turned off is offered once more, with why", shown("ownAgain") and not shown("ownDrop") and "vypnutý" in text("ownSays"), text("ownSays")); look("look, own off"); commands.clear(); tap("ownAgain"); did("and asked for", (49, 2)); tell(ownKept=0)
tap("lookMore"); check("the paints again", not shown("ownTake"))
tap("back"); tap("back")

# the car's model: a sketch over the picture without a car
tap("toLook"); tap("toCarLook"); tell(paint=0, wheel=0); commands.clear(); check("the basic picture is chosen, with its paints", shown("model7") and src(part("sketch", part("look"))) == ""); tap("model0"); did("what is chosen is not chosen again")
for i, name in enumerate(["v60", "s60", "v90", "s90", "xc60", "xc90", "xc40"], 1): tap("model%d" % i); did("the car %s" % name, (50, i)); tell(model=i, paint=11, wheel=1); wait(60); check(name + " is drawn, without paint and wheels", src(part("sketch", part("look"))) == name + ".png" and status(part("sketch", part("look"))) == 1 and layers("look") == ("", "") and not shown("wheel1"), layers("look")); look("look, " + name)
tap("back"); check("0.8.0: said on the page of the theme and the car, by its name", text("carSays") == "XC40, Hory", text("carSays")); tap("back"); check("and in the settings after the theme", text("lookSays") == "Původní, XC40", text("lookSays")); tap("back"); check("the home page has it, over the picture without a car", src(part("sketch", part("home"))) == "xc40.png" and came("home") == "" and status(part("scene")) == 1); look("home, xc40")
place(3); wait(100); check("and the tile too", src(part("sketch", part("tile"))) == "xc40.png" and status(part("sketch", part("tile"))) == 1); look("tile, xc40"); place(4); wait(100)
# what lies behind the car
check("the hills, unless another is chosen", src(part("scene")) == "prazdno.png"); tap("toSet"); tap("toLook"); tap("toCarLook"); commands.clear()
for i, (file, name) in enumerate([("prazdno.png", "Hory"), ("", "Černá"), ("studio.png", "Studio"), ("zare.png", "Polární záře")]):
    tell(scene=i); wait(60); check("behind the car: " + name, text("sceneName") == name, text("sceneName")); tap("sceneNext"); did("the next one", (51, (i + 1) % 4)); look("look, scene %d" % i); tell(model=0); wait(40); look("look, scene %d, basic" % i); place(3); wait(80); check("the tile has it", src(part("tileScene")) == file.replace(".png", "-dlazdice.png") and status(part("tileScene")) == (1 if file else 0), src(part("tileScene"))); look("tile, scene %d" % i); place(4); root.setProperty("scr", "home"); wait(60); check("the home page has it", src(part("scene")) == file and status(part("scene")) == (1 if file else 0)); look("home, scene %d" % i); root.setProperty("scr", "look"); tell(model=6)
tell(scene=77); check("a number that is none: the hills", text("sceneName") == "Hory"); tell(scene=0); commands.clear(); root.setProperty("scr", "home")
tell(model=40); wait(50); check("a model that is none: the basic picture", came("home") == "uvod.png" and layers("home") == ("", "")); tell(model=0)
tell(paint=40, wheel=9); wait(50); check("numbers that are none: the car as it came", layers("home") == ("", "")); tell(paint=0, wheel=0); tap("toSet"); commands.clear()
tap("back"); check("home", scr() == "home"); row = ["carplay", "app1", "app2", "app3", "map"]; src = lambda item: str(item.property("source").toString()).split("/")[-1]; img = lambda name: src(part("icon%d" % row.index(name)))
check("five of one size in one row at the bottom, evenly", [(part(n).property("x"), part(n).property("y"), part(n).property("width"), part(n).property("height")) for n in row] == [(20 + 145 * i, 708, 128, 128) for i in range(5)], [(part(n).property("x"), part(n).property("width")) for n in row])
def grey(): return [img("app%d" % k) for k in (1, 2, 3)] == ["rada-navigace-ne.png", "rada-hudba-ne.png", "rada-telefon-ne.png"]
tell(dim=0, car=1); wait(50); commands.clear(); check("no map and no iPhone: the shortcuts keep their place, grey", grey() and all(shown("app%d" % k) for k in (1, 2, 3)), [img("app%d" % k) for k in (1, 2, 3)]); [tap("app%d" % k) for k in (1, 2, 3)]; did("and do nothing"); check("nor leave the page", scr() == "home"); look("home, shortcuts grey")
tell(dim=5); wait(50); check("grey with the map but no iPhone", grey()); tell(dim=1, car=2); wait(50); check("and with an iPhone whose map has not come", grey()); check("CarPlay has its green sign when an iPhone is there", img("carplay") == "rada-carplay.png", img("carplay")); tell(car=1); wait(50); check("and the grey one without", img("carplay") == "rada-carplay-ne.png", img("carplay")); commands.clear(); tap("carplay"); check("but a tap still leads to its page, which says what to do", scr() == "cp"); root.setProperty("scr", "home"); wait(50); commands.clear()
check("every picture of the row is there", all(status(part("icon%d" % i)) == 1 for i in range(5)))
tell(car=1, dim=4, live=0); wait(50); a, b = part("cpText", part("home")), part("mapText", part("home")); check("what CarPlay waits for is said at the left above the row, what the map needs at the right, and they do not meet", a.property("visible") and b.property("visible") and a.property("x") + a.property("width") + 20 <= b.property("x") and a.property("y") + 30 < 708, (a.property("x"), a.property("width"), b.property("x")))
tell(car=2, dim=5, live=2, pictureHeight=856); wait(50); check("the iPhone sends the map: the three are white", [img("app%d" % k) for k in (1, 2, 3)] == ["rada-navigace.png", "rada-hudba.png", "rada-telefon.png"]); look("home, shortcuts")
for nav, sent in ((1, 4), (2, 5), (0, 1)): tell(navApp=nav); root.setProperty("scr", "home"); wait(50); commands.clear(); tap("app1"); did("the arrow opens what was chosen, %d" % nav, (21, sent), (18, 0), (13, 0))
for k, name in ((1, "Waze"), (2, "music"), (3, "the phone")): root.setProperty("scr", "home"); wait(50); commands.clear(); tap("app%d" % k); did(name + ": asked for, and CarPlay comes up", (21, k), (18, 0), (13, 0)); check("at once", scr() == "cp" and root.property("showing"))
root.setProperty("scr", "set"); wait(50)
tell(live=0, pictureHeight=0, car=1, dim=0); wait(1000); check("still in the settings", scr() == "set", scr()); commands.clear()
tap("swPinch"); did("two fingers: on", (6, 2))
for pinch in (-2, -1, 0, 1, 2, 3): tell(pinch=pinch); look("set, fingers %d" % pinch); check("fingers %d" % pinch, part("swPinch").property("on") == (pinch in (-2, 1, 2, 3)))
tap("swPinch"); did("off", (6, 1)); tell(pinch=0); tap("back"); commands.clear(); tap("map"); did("the map's button while it is off: nothing is turned on yet"); check("but the page with the warning about adapters opens", scr() == "dials" and "adaptérem" in text("dimSays"), (scr(), text("dimSays"))); root.setProperty("scr", "home"); wait(50)
tell(dim=5, dialGuided=0, dialIdle=3); commands.clear(); tap("map"); did("0.7.2: on already: a tap asks for the clock at all times, also where the car's own window was chosen, and does not turn the map off", (41, 2), (40, 0)); tell(dialGuided=2, dialIdle=0); check("shown by a dot in place of the bar", shown("mapOn") and part("mapOn").width() == 6); look("home, dials show the clock"); tap("map"); did("once more: the map again while a route is guided, as it was chosen (0.8.0: with the song's line if that was chosen; the program keeps which), and what is shown without one stays", (41, 3)); tell(dialGuided=0); check("the bar again", part("mapOn").width() == 40); tell(dialIdle=1, dialGuided=1); tap("map"); did("a clock chosen for the time without a route is left as it is", (41, 2)); tell(dim=0, dialGuided=0, dialIdle=3); commands.clear()
for route, dim, words in ((0, 0, ""), (0, 1, ""), (0, 2, "připoj"), (0, 3, ""), (0, 4, "neposílá"), (1, 5, ""), (2, 5, ""), (0, -1, "nejde"), (0, -3, "nejde"), (0, -4, "nejde"), (0, -5, "vypnula")):
    for low in (2400, 1500): tell(dim=dim, route=route, tyre0=low); look("home, map %d %d %d" % (dim, route, low)); check("map %d: a word only where there is something to do" % dim, words in text("mapText") and bool(words) == shown("mapText"), text("mapText"))
    check("map %d: the button shows it, by its bar" % dim, shown("mapOn") == (dim > 0 or dim in (-4, -5)))
was = root.property("car"); tell(car=2, route=0, tyre0=2400)
for dim, words in ((0, "Zkratky fungují jen s mapou mezi budíky"), (1, "Zkratky fungují jen s mapou mezi budíky"), (3, "Čekám na mapu z iPhonu"), (5, ""), (2, "Kvůli mapě znovu připoj iPhone")):
    tell(dim=dim); wait(60); look("home, iPhone, map %d" % dim); check("second build: with an iPhone, map %d: why the shortcuts are grey, or nothing when they are not" % dim, text("mapText") == words and part("icon1", part("home")).property("source").toString().endswith("-ne.png") == (dim != 5), text("mapText"))
tell(car=was, dim=-5, tyre0=1500)            # as the loop above left it
tell(dim=0, route=0); commands.clear()

# ---- CarPlay from the home screen and back ----
tap("carplay"); check("no iPhone: CarPlay's page", scr() == "cp" and says() == "Připoj iPhone kabelem." and not button() and shown("toHome"), (says(), button())); did("the car is left alone, and CarPlay is not asked for yet", (18, 0), (13, 0)); look("cp, no iPhone")
check("there is a way back, large", shown("cpBack")); tap("cpBack"); check("which leads home", scr() == "home"); tap("carplay"); commands.clear()
tell(car=2); check("not while CarPlay opens", not shown("cpBack")); wait(700); did("it comes: by itself", (2, 1)); tell(live=1); wait(1100); look("cp, opening"); check("said", says() == "Otevírám CarPlay." and not button()); did("not twice")
tell(live=2, pictureHeight=856, dock=-1); look("cp, live"); check("the page makes room", not says() and not button() and not shown("small") and shown("toHome")); tap("touch"); did("a finger on the picture is told", (3, 1)); asked("and is nothing else", 0)
r = part("toHome"); check("the tab lies where shell.cpp has it", (r.x(), r.width(), r.y() + r.height()) == (226, 92, 56 + 28), (r.x(), r.y())); a = part("homeArea"); check("and takes touches beside it, as the core leaves them", (a.x(), a.width(), a.y() + a.height()) == (226 - 30, 92 + 60, 56 + 28 + 8), (a.x(), a.y(), a.width()))
h = part("homeCar"); check("its car lies in the picture's part, should the unit hide the other", h.mapToItem(root, QPointF(0, 0)).y() >= 54 and h.mapToItem(root, QPointF(0, h.height())).y() <= 86, h.mapToItem(root, QPointF(0, 0)).y())
# the icon in the iPhone's Dock, drawn by the core: here is only the place for the finger
tell(dock=0); spot = QPoint(571, 860); check("not known yet: no tab, and no place for a finger", not shown("toHome") and not part("dockArea").property("enabled") and not part("homeArea").property("enabled")); commands.clear(); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, spot); wait(30); did("a tap there is the iPhone's", (3, 1))
tell(dock=1); d = part("dockArea"); check("the Dock is there: the place lies where the core has it", (d.x(), d.y(), d.width(), d.height()) == (10 + 524, 56 + 762, 74, 90) and d.property("enabled") and not shown("toHome"), (d.x(), d.y())); look("cp, dock")
QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, spot); wait(30); did("a finger on it: shown", (19, 1)); QTest.mouseMove(view, QPoint(400, 600)); wait(30); did("it slips off", (19, 0)); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, QPoint(400, 600)); wait(30); check("and nothing comes of it", scr() == "cp"); did("nor is it told")
for x, y in ((532, 860), (610, 860), (571, 816)): QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, QPoint(x, y)); wait(30); did("beside it, at %d,%d: the iPhone's" % (x, y), (3, 1))
QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, spot); wait(30); check("a tap leads home", scr() == "home"); did("as the tab does", (19, 1), (19, 0), (18, 1), (13, 1)); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, spot); wait(30); check("on the home screen that place is the page's", (19, 1) not in commands, commands); tell(dock=-1)
if scr() == "home": tap("carplay")
commands.clear()
tell(homeButton=0); check("off: not there", not shown("toHome")); at = QPoint(270, 72); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at); wait(30); did("and its place is the picture's", (3, 1)); tell(homeButton=1)
QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at); wait(30); check("the button leads home", scr() == "home"); did("which covers CarPlay but does not end it, and asks the car", (18, 1), (13, 1)); check("nothing of the picture there", not root.property("showing") and shown("home")); wait(1500); did("nothing comes back by itself"); look("home, iPhone")
check("the iPhone is there: the button has no word but its own", not among("home", "cpText")); tap("carplay"); check("again: it is there at once", scr() == "cp" and root.property("showing")); did("without asking", (18, 0), (13, 0)); wait(700); did("nor later")
QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, QPoint(270, 30)); wait(30); did("a touch above the picture is told", (16, 1)); tell(strip=1); check("the tab goes up there", part("toHome").y() + part("toHome").height() <= 56 and part("homeArea").height() == 56); look("cp, live, tab above"); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, QPoint(270, 30)); wait(30); check("and leads home by the same touch", scr() == "home"); tell(live=0); tap("carplay"); tell(live=1); tell(live=2, pictureHeight=856); commands.clear()
QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, QPoint(270, 30)); QTest.mouseMove(view, QPoint(270, 200)); wait(30); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, QPoint(270, 300)); wait(30); check("the unit's menu pulled down from there does not", scr() == "cp"); did("nor is it told again"); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at); wait(30); did("below it all is the picture's now", (3, 1)); tell(strip=0)
place(3); wait(1000); look("tile, live"); did("the car's home key: CarPlay goes on in the tile"); asked("and stays there", 0); check("nothing of the page over it", not shown("tile") and not shown("toHome"))
tap("touch"); asked("a tap leads to full view", 1); did("and is not passed on"); place(4); over("touch", lambda: place(3)); did("a finger down as full view is left was down there", (3, 1)); asked("and is no tap on the tile", 0); place(4)
tell(live=0, pictureHeight=0); wait(500); check("given back by the iPhone: a moment's patience", scr() == "cp"); wait(700); check("then home", scr() == "home"); commands.clear()
tap("carplay"); tell(live=1); tell(live=2); commands.clear(); tell(live=0); tell(car=1); wait(1500); check("unplugged: it stays, and says so", scr() == "cp" and "Připoj" in says()); tell(car=2); wait(700); did("and goes on by itself", (2, 1)); tell(live=1); tell(live=2, pictureHeight=856)
tell(live=0); wait(300); tell(live=1); tell(live=2); wait(1200); check("a moment without a picture leads nowhere", scr() == "cp")
tell(lent=1, live=0); wait(1500); check("the camera or a call: it stays CarPlay", scr() == "cp"); tell(lent=0, live=2); commands.clear()

# ---- the screen is held on the home screen, however often CarPlay has been left by its own icon of the car: found by the review of 0.3.2 ----
for i in range(8):
    tell(live=0, pictureHeight=0); wait(1000); check("left by the car's icon, time %d: home" % (i + 1), scr() == "home"); did("and the screen is held again, covered", (18, 1), (13, 1), (2, 1)); tell(live=1); tell(live=2, pictureHeight=856); wait(200); did("once"); tap("carplay"); did("CarPlay is there at once", (18, 0), (13, 0))
tap("homeArea"); commands.clear()
for i in range(3): tell(live=0); wait(1000); did("given back while it is covered, time %d: held again" % (i + 1), (2, 1)); tell(live=1); tell(live=2)
timer = lambda name: root.findChild(QObject, name)
tell(live=0); wait(1500); did("a quarrel about it is not gone on with at once"); check("but once a minute", timer("slowly").property("running") and timer("slowly").property("interval") == 60000); timer("slowly").setProperty("interval", 500); wait(700); did("then it is asked for", (2, 1)); tell(live=1); timer("slowly").setProperty("interval", 60000); check("and that has its end", not timer("slowly").property("running")); tell(live=2)
timer("lasts").setProperty("interval", 300); wait(500); tell(live=0); wait(1000); did("once it has lasted, it is held again at once as ever", (2, 1)); timer("lasts").setProperty("interval", 10000); tell(live=0, lent=1); wait(200); check("not during the camera", not timer("slowly").property("running")); tell(lent=0, live=1); tell(live=2); tell(live=-3); check("also after an error", timer("slowly").property("running")); tell(live=1); tell(live=2); tap("carplay"); commands.clear()

# ---- the camera, a call, and the home button around them: full view is never asked for then (Lysview, issue 14) ----
full.clear(); tell(lent=1); wait(300); place(3); wait(200); tell(lent=2); wait(600); asked("in the tile after the camera: the home button was it, and there it stays", 0); wait(3000); tell(lent=0); wait(1500); asked("later on, too", 0); tap("touch" if root.property("showing") else "tileArea"); asked("a tap leads back", 1)
place(4); full.clear(); tell(lent=1); tell(lent=2); place(3); wait(600); asked("the same if the home button comes just after it", 0); tell(lent=0); wait(1500); asked("nor later", 0)
for n in range(6): place(4); tell(lent=1); wait(50); tell(lent=2); wait(30); place(3); tell(lent=1); wait(40); tell(lent=2)
wait(1500); tell(lent=0); wait(700); asked("the parking sensors bring the camera again and again: nothing is asked for", 0)
place(3); full.clear(); tell(lent=1); wait(100); tell(lent=2); wait(700); asked("on the home screen before the camera: it stays there", 0); tell(lent=0)
place(4); full.clear(); tell(lent=1); place(3); wait(1700); tell(lent=2); wait(700); asked("home was pressed during a call: it stays there", 0); tell(lent=0); commands.clear()

# ---- closed and opened again ----
place(2); quiet(); did("closed: it ends", (18, 1), (2, 0), (18, 0)); check("the next opening begins on the home screen", scr() == "home"); tell(live=0, pictureHeight=0); full.clear()
place(3); wait(150); asked("the unit is left to finish its move first", 0); wait(500); asked("opened with an iPhone: full view by itself", 1); quiet(); did("on the home screen: CarPlay is held, and covered", (18, 1), (2, 1)); place(4); check("home", scr() == "home" and not root.property("showing"))
tell(autoCarPlay=1); place(2); commands.clear(); full.clear(); check("CarPlay first", scr() == "cp"); place(3); wait(700); asked("full view", 1); quiet(); did("and CarPlay already starts", (2, 1)); place(4); wait(1200); commands.clear(); tell(live=1); tell(live=2, pictureHeight=856); check("and is there", root.property("showing"))
place(2); full.clear(); place(3); tell(lent=1); wait(700); tell(lent=2); wait(500); tell(lent=0); wait(700); asked("opened as the camera comes: not to full view", 0); place(4); commands.clear(); tell(live=2, pictureHeight=856)
place(2); commands.clear(); full.clear(); place(3); place(2); wait(700); asked("closed at once: no full view", 0); quiet(); did("and no CarPlay", (2, 0)); tell(live=0, pictureHeight=0)
tell(car=1); commands.clear(); place(3); wait(700); check("CarPlay first, without an iPhone: the tile says so", among("tile", "cpText") == "Připoj iPhone kabelem"); asked("and stays", 0); commands.clear(); tell(car=2); wait(700); asked("until the iPhone is there", 1); did("with CarPlay", (2, 1)); place(4)
tell(autoCarPlay=0, car=2); place(2); wait(100); commands.clear(); full.clear()

# ---- from the tile, and what can go wrong ----
place(3); wait(700); full.clear(); commands.clear(); look("tile, iPhone"); tap("tileCarPlay"); check("CarPlay from the tile", scr() == "cp"); asked("in full view", 1); did("asked for", (18, 0), (13, 0), (2, 1)); place(4)
for live, why in ((-1, "nepodařilo zobrazit"), (-2, "neodpovídá"), (-3, "neposlal"), (-4, "nedokáže CarPlay zobrazit"), (-5, "znovu nepřipojil"), (3, "ještě jednou")):
    tell(live=live); wait(1000); look("cp, ended %d" % live); check(why, why in says() and button() == ("Zkusit znovu" if live < 0 else ""), (says(), button()))
tell(live=-3); place(3); look("tile, ended"); check("the tile says it too", "neposlal" in text("tileSays")); full.clear(); commands.clear(); tap("tileCarPlay"); did("and tries again", (2, 1)); asked("in full view", 1); place(4)
tap("homeArea"); check("home from an error", scr() == "home" and not root.property("trouble")); tell(live=0); commands.clear()
tell(size=0); tap("carplay"); did("the size is set too, if it is not", (18, 0), (13, 0), (1, 1), (2, 1)); tell(car=1); wait(1100); look("cp, size left alone"); check("without an iPhone there is a button for it", button() == "Zvětšit na celou obrazovku", button()); commands.clear(); tap("again"); did("which sets it", (1, 1)); tell(size=1); check("and goes", not button()); tell(size=0); commands.clear(); tell(car=2); wait(700); did("one that comes later sets it as well", (1, 1), (2, 1)); tell(car=1, size=1); commands.clear()
tell(car=2, live=2, pictureHeight=480); look("cp, small"); check("a small picture says how it gets large", shown("small")); place(3); check("not in the tile", not shown("small")); place(4); tell(size=2, live=0, pictureHeight=0); place(3)
for car, why in ((-1, "Nedaří se spojit"), (-2, "D9E75D0D"), (-3, "jen jedna"), (0, "Hledám")):
    tell(car=car, sum=0xD9E75D0D - (1 << 32)); place(3); look("tile, car %d" % car); place(4); check("%d: said" % car, why in says() and not button(), (says(), button())); look("cp, car %d" % car); tap("homeArea"); look("home, car %d" % car); check("the clock does not need CarPlay", shown("clock")); tap("carplay")
    if car < 0: place(3); check("the tile: said", why in text("tileSays")); place(4)
tap("homeArea"); tell(car=2); place(2)

# ---- an iPhone that is connected while the app is open ----
def plug(state, **more): tell(live=0, pictureHeight=0, lent=0, car=1); place(2); place(3); wait(100); place(state); wait(1000); commands.clear(); full.clear(); tell(car=2, **more)
tell(autoConnect=1, size=2)
plug(3); wait(450); did("in the tile: CarPlay is asked for", (18, 0), (13, 0), (2, 1)); wait(300); asked("then full view", 1); place(4); tell(live=1); tell(live=2, pictureHeight=856); wait(6000); asked("and no more", 0); did("nor anything else"); check("it is CarPlay", scr() == "cp" and root.property("showing"))
tap("homeArea"); wait(1500); check("home: it stays there until the next connection", scr() == "home"); commands.clear()
plug(4); wait(450); did("in full view, on the home screen: CarPlay", (18, 0), (13, 0), (2, 1)); wait(600); asked("which is there already", 0); place(3); wait(2500); asked("the unit puts it into the tile meanwhile: full view again", 1); place(4)
plug(3); wait(6500); asked("the unit does not hear it: three times, then never again", 3)
plug(3); wait(400); full.clear(); tell(lent=1); wait(2500); asked("the camera or a call as it is connected: full view is left to the driver", 0); tell(lent=2); wait(700); tell(lent=0); wait(2500); asked("afterwards too", 0); check("a tap opens CarPlay itself", scr() == "cp"); place(4)
plug(3); wait(450); tap("tileCarPlay"); wait(100); full.clear(); place(4); wait(2500); asked("pressed by hand meanwhile: nothing twice", 0)
plug(3); wait(100); place(2); wait(1500); asked("closed meanwhile: no full view", 0); quiet(); check("and it is not held", commands[-1] in ((2, 0), (18, 0)) and commands.count((2, 1)) <= 1, commands)
tell(car=1); commands.clear(); full.clear(); tell(car=2); wait(1500); asked("not on the screen: nothing", 0); quiet(); did("at all")
plug(3); wait(100); tell(car=1); wait(1500); asked("unplugged at once: nothing", 0); check("nor CarPlay", (2, 1) not in commands, commands)
tell(car=0); place(4); wait(100); commands.clear(); full.clear(); tell(car=2); wait(1500); check("0.8.3: one that was there before the app is meant too", scr() == "cp" and (2, 1) in commands, (scr(), commands)); tap("homeArea"); wait(300)
tell(live=0, pictureHeight=0, lent=0, car=2); place(2); check("closed: the home page again", scr() == "home"); commands.clear(); place(3); wait(800); check("0.8.3: the tile comes back after the driver went home by hand: it stays the home page", scr() == "home" and root.property("leftByHand") and not root.property("wants"), (scr(), commands)); place(4); full.clear()
tell(live=0, pictureHeight=0, lent=0, car=0); check("the iPhone is gone: forgotten", not root.property("leftByHand")); place(2); tell(car=2); commands.clear(); place(3); wait(300); check("0.8.3: opened afresh with the iPhone there: CarPlay", scr() == "cp" and (2, 1) in commands, (scr(), commands)); wait(400); asked("and full view", 1); place(4); tap("homeArea"); wait(1500); check("the driver goes home: it stays there", scr() == "home")
tell(autoConnect=0); tell(live=0, pictureHeight=0, lent=0, car=2); place(2); commands.clear(); place(3); wait(800); check("not wanted: the home page, as ever", scr() == "home"); place(4); tell(autoConnect=1); commands.clear(); full.clear()
tell(autoConnect=0); plug(4); wait(1500); check("not wanted: only by hand", scr() == "home"); did("but it is held", (2, 1)); asked("in full view already", 0)
def later(**more): tell(live=0, pictureHeight=0, lent=0, car=1); place(2); place(3); place(4); place(3); wait(1000); commands.clear(); full.clear(); tell(car=2, **more)      # not just opened: it has been in full view, and is in its tile
later(); wait(1000); asked("0.6.1, not wanted and in the tile: nothing before the core can know of the camera", 0); wait(500); asked("then full view", 1); check("with the home screen", scr() == "home"); did("which holds the screen", (2, 1)); place(4); wait(6000); asked("once", 0)
later(); wait(6500); asked("the unit does not hear it: three times, then never again", 3); check("still the home screen", scr() == "home")
later(); wait(700); tell(lent=1); wait(2500); asked("the camera as it is connected: full view is left to the driver", 0); tell(lent=2); wait(700); tell(lent=0); wait(2500); asked("afterwards too", 0)
later(); wait(100); place(2); wait(2500); asked("closed meanwhile: no full view", 0)
tell(under=1); later(); wait(2500); asked("an IHU 3.0, where the page does not hold the screen: nothing", 0); tell(under=0)
# ---- 0.6.1: back to full view after the camera, only if chosen ----
place(3); place(4); tell(live=2, pictureHeight=856, cameraBack=1); wait(300); full.clear()
tell(lent=1); wait(500); place(3); wait(1500); tell(lent=2); wait(2900); asked("chosen: home during the camera, and nothing while the core still waits", 0); tell(lent=0); wait(1300); asked("nor at once", 0); wait(400); asked("a second and a half later: full view, once", 1); place(4); wait(3000); asked("and no more", 0)
tell(lent=1); wait(300); tell(lent=2); wait(300); place(3); wait(300); tell(lent=1); wait(300); tell(lent=2); tell(lent=0); wait(1000); tell(lent=1); asked("the camera comes again before it is asked: not during it", 0); wait(2500); asked("nor later in it", 0); tell(lent=2); tell(lent=0); wait(2500); asked("it is not kept for the next camera's end: the app was in its tile when that one came", 0)
place(4); tell(lent=1); place(3); tell(lent=2); tell(lent=0); wait(500); tap("touch" if root.property("showing") else "tileArea"); asked("a tap meanwhile", 1); place(4); wait(2500); asked("is all", 0)
tell(lent=1); place(3); tell(lent=2); tell(lent=0); wait(500); place(2); wait(2500); asked("closed meanwhile: nothing", 0); place(3); wait(2500); asked("opened again: full view as after every opening, once", 1); place(4)
place(3); wait(300); full.clear(); tell(lent=1); wait(300); tell(lent=2); tell(lent=0); wait(2500); asked("in its tile before the camera: it stays there", 0); place(4)
tell(lent=1); wait(300); tell(lent=2); tell(lent=0); wait(2500); asked("the camera leaves it in full view: nothing to ask", 0)
tell(cameraBack=0); tell(lent=1); place(3); tell(lent=2); tell(lent=0); wait(2500); asked("not chosen: as in 0.5.0, nothing", 0); place(4)
place(2); wait(100); tell(live=0, pictureHeight=0, car=2)

# ---- the iPhone's screen is held on every page, or the unit would open its own CarPlay page, which ends the app ----
place(2); tell(live=0, car=1, lent=0); place(3); place(4); wait(700); commands.clear(); tell(car=2); wait(700); did("an iPhone comes while the home screen is there", (2, 1)); tell(live=1); tell(live=2, pictureHeight=856); check("covered", scr() == "home" and shown("home") and not root.property("showing")); look("home, held")
tap("toSet"); check("in the settings too", root.property("cover")); tap("back"); did("without a word"); full.clear(); tell(lent=1, live=1); place(3); tell(lent=2); wait(700); asked("the camera on the home screen, and the home button: it stays in the tile", 0); place(4); tell(live=2, lent=0); check("with the home screen", scr() == "home"); commands.clear()
for i in range(5): tell(live=0); wait(1300); did("given back while covered, %d" % i, *([(2, 1)] if i < 3 else [])); tell(live=2)
tell(live=0, car=1); commands.clear(); tell(car=2); wait(700); did("anew with the next connection", (2, 1)); tell(live=-3); wait(1500); did("a failure is not tried for ever"); check("nor said here", not root.property("trouble")); tap("carplay"); did("but by hand", (18, 0), (13, 0), (2, 1)); tell(live=2); tap("homeArea"); place(2); commands.clear()

# ---- an IHU 3.0: the picture is under the page, and only in full view ----
tell(live=0, size=2, pictureHeight=0, under=1); wait(100); commands.clear(); full.clear()
place(3); wait(700); asked("3.0: opened with an iPhone: full view", 1); quiet(); did("nothing is held there"); place(4); check("the home screen is not see-through", not clear() and scr() == "home"); look("3.0, home"); tap("carplay"); tell(live=1); check("nor while it opens", not clear()); commands.clear()
tell(live=2, pictureHeight=856); look("3.0, live"); check("the page lets the picture through", clear() and not says() and not button() and not shown("small")); tap("touch"); did("a finger on it is told", (3, 1))
if SHOTS is None: view.setColor("#ff00ff"); wait(60); c = view.grabWindow().pixelColor(384, 500).name(); check("all the way, down to what is behind the window", c == "#ff00ff", c); view.setColor("#ffffff")
place(3); look("3.0, tile"); check("the tile: nothing shows through, though the core has not ended it yet", not clear() and shown("tile")); tell(live=0, pictureHeight=0); check("nor after that", not clear() and scr() == "cp", scr()); full.clear(); commands.clear(); tap("tileCarPlay"); asked("the button leads back", 1); did("with CarPlay", (2, 1)); place(4)
tell(live=2, pictureHeight=856); tap("homeArea"); check("home: at once not see-through", not clear() and scr() == "home"); tell(under=0, live=0)
place(2); wait(100)

# ---- 0.6: the page with what is being tried out. Each is off until it is turned on ----
tell(live=0, car=1, lent=0, size=2, pictureHeight=0); place(3); place(4); wait(300); check("0.6: the home screen", scr() == "home"); tap("toSet"); check("the settings lead on", shown("toLab")); look("settings 0.6"); tap("toLab"); wait(100); commands.clear()
switches = ("swKey", "swMore", "swTyped", "swBoot", "swBack", "swSize", "swChip")
check("to its own page, with all of it off", scr() == "lab" and shown("swKey") and shown("swMore") and shown("shows0") and not shown("swBoot") and not shown("saveDump") and not any(part(n).property("on") for n in switches), scr()); look("lab, all off")
tap("labMore"); check("the second half of it", shown("swBoot") and shown("swBack") and shown("swSize") and shown("swChip") and not shown("swKey") and not shown("swMore")); look("lab, second half")
tap("swBack"); did("back after the camera: asked for", (37, 1)); tell(cameraBack=1); check("and shown", part("swBack").property("on")); tap("swBack"); did("and off", (37, 0)); tell(cameraBack=0)
tap("swSize"); did("the large size kept: asked for", (38, 1)); tell(keepSize=1); check("and shown", part("swSize").property("on")); tap("swSize"); did("and off", (38, 0)); tell(keepSize=0)
tap("swChip"); did("0.7.0: the video chip for the map: asked for", (5, 1)); tell(dimChip=1); check("and shown", part("swChip").property("on") and "vypni to" in text("chipSays")); look("lab, second half on"); tap("swChip"); did("and off", (5, 0)); tell(dimChip=0)
tap("labMore"); check("the third page of it", shown("swTyped") and not shown("swKey") and not shown("swBoot")); tap("swTyped"); did("the map through an adapter without a cable: asked for", (48, 1)); tell(dimTyped=1); check("shown, with when it is for", part("swTyped").property("on") and "adaptérem" in text("typedSays") and "kabelem" in text("typedSays")); look("lab, adapter"); tap("swTyped"); did("and off", (48, 0)); tell(dimTyped=0); tap("labMore"); check("and round to the first", shown("swKey") and not shown("swTyped"))
# 0.8.0: one build for all. The part for developers is hidden until seven taps on the title of the settings and the code; the page only asks, the program decides (command 56)
tap("labMore"); tap("labMore"); check("0.8.0: the copy of the car's CarPlay programs is not offered while the part for developers is hidden", not shown("saveLib") and not shown("devHide")); tap("labMore"); tap("labBack"); commands.clear(); tell(appVer=VERSION_WORD)
for i in range(6): tap("toDev")
check("six taps on the title open nothing", not shown("devPad")); wait(3300); tap("toDev"); check("nor does a seventh after a while", not shown("devPad"))
for i in range(6): tap("toDev")
check("seven in a row open the keys, with the version", shown("devPad") and text("devVersion") == "SensPlay " + VERSION_NAME and text("devSays") == "Zadej kód.", text("devVersion")); look("set, dev keys")
tap("devKey1"); tap("devKey2"); tap("devBack"); tap("devKey9"); tap("devKey9"); did("nothing is asked before four digits"); tap("devKey0"); did("the fourth sends them", (56, 11990)); tap("devKey5"); did("and no fifth")
tell(devSaid=2); check("a wrong code: said, and the keys are empty again", shown("devPad") and text("devSays") == "Kód nesedí." and str(part("devPad").property("typed")) == ""); look("set, dev wrong")
tap("devKey0"); check("the next digit takes the words away", text("devSays") == "Zadej kód."); tap("devKey0"); tap("devKey0"); tap("devKey7"); did("a code that begins with noughts", (56, 10007)); tell(devSaid=2)
tap("devClose"); check("closed without a code: the settings, nothing opened", not shown("devPad") and scr() == "set" and root.property("dev") == 0)
for i in range(7): tap("toDev")
for d in "2027": tap("devKey" + d)
did("the code", (56, 12027)); tell(dev=1, devSaid=1); wait(100); check("right: the keys close and the trials open", not shown("devPad") and scr() == "lab", scr())
tap("labMore"); tap("labMore"); check("the part for developers is open: the copy of the car's CarPlay programs for the icon is on the third page, and says that it only reads and is not to be published", shown("saveLib") and "nic v nich nemění" in text("libSays") and "nezveřejňuj" in text("libSays"), text("libSays")); tap("saveLib"); did("asked for", (31, 0)); tell(dumpSaid=1); tap("saveLib"); did("not twice while it runs"); check("and said", text("libDumpSays") == "Načítám soubor"); tell(dumpSaid=3); check("and when it is there", text("libDumpSays") == "Uloženo na flashku"); look("lab, data for the icon"); tell(dumpSaid=7); wait(60); check("0.8.3: kept in the unit: said, and the button is for the stick now", text("libDumpSays") == "Staženo do auta" and part("saveLib").width() == 190, text("libDumpSays")); look("lab, data kept in the unit"); commands.clear(); tap("saveLib"); did("0.8.3: and asks for the copy", (31, 0)); tell(dumpSaid=11); tap("saveLib"); did("0.8.3: not while it copies"); tell(dumpSaid=0); check("0.8.0: a missing icon in the car's menu: a switch for everybody, off", shown("swIcon") and not part("swIcon").property("on") and "jen když chybí" in text("iconSays"), text("iconSays")); tap("swIcon"); did("asked for", (59, 1)); tell(iconFill=1, iconSaid=43); wait(60); check("on, and it says when one was put back", part("swIcon").property("on") and text("iconSays").startswith("Doplněno"), text("iconSays")); look("lab, icon put back"); tell(iconSaid=13); wait(60); check("and not when none was", "jen když chybí" in text("iconSays")); tap("swIcon"); did("off", (59, 0)); tell(iconFill=0, iconSaid=11)
tap("labMore"); check("it is not on the other pages", not shown("saveLib")); tap("labMore"); tap("labMore"); check("it can be hidden again", shown("devHide")); tap("devHide"); did("asked for", (56, 0)); tell(dev=0, devSaid=0); check("and then the copy is not offered; the switch of the icon stays", not shown("saveLib") and shown("swIcon"))
tap("labMore")
tap("labMore"); tap("labMore"); check("0.8.0: the range on fuel is not among the trials: its switch is on the page of the theme", not shown("swRange")); tap("labMore")
tap("labMore"); tap("labMore"); check("0.8.0: the lower map from the iPhone is no longer offered (the car, 1 January 2027: it left an empty strip under the map and cut the arrival off)", not shown("swLow")); tell(dimLow=1); wait(60); check("one who has it on from 0.7.2 can turn it off, and is told to", shown("swLow") and part("swLow").property("on") and "Vypni" in text("lowSays"), text("lowSays")); look("lab, lower map"); tap("swLow"); did("off", (52, 0)); tell(dimLow=0); wait(60); check("and then it is gone", not shown("swLow")); tap("labMore")
tap("swMore"); did("0.7.0: the car's own notes with the log: asked for", (47, 1)); tell(logFull=1); check("shown, and what they are is said", part("swMore").property("on") and "Zapisuje je auto" in text("moreSays")); look("lab, more in the log"); tap("swMore"); did("and off", (47, 0)); tell(logFull=0)
check("the copy of the car's program is not offered while the song's place is not missing", not shown("saveDump") and not shown("songSays")); tell(songOn=1, songState=-2); look("lab, song not found"); check("offered when it was not found, with what to do", shown("saveDump") and "nezveřejňuj" in text("songSays"), text("songSays"))
tap("saveDump"); did("the copy for a stick is asked for", (31, 0)); tell(dumpSaid=1); tap("saveDump"); did("not twice while it runs"); check("and said", text("dumpSays") == "Načítám soubor", text("dumpSays"))
for said, words in ((2, "Ukládám na flashku"), (3, "Uloženo na flashku"), (4, "Flashka není zasunutá"), (5, "Na flashku nejde zapsat"), (6, "Soubor se zatím nenašel")): tell(dumpSaid=said); check("the copy: " + words, text("dumpSays") == words, text("dumpSays")); look("lab, copy %d" % said)
tell(songOn=0, songState=0, dumpSaid=0)
check("the wheel: nothing has come yet", text("keySays") == "Zatím žádné stisknutí." and "Zatím není vybrané" in text("keyHas"), text("keyHas")); tap("learnKey"); did("a button is to be chosen", (33, 1)); tell(keyLearning=1); check("said", text("keySays") == "Stiskni tlačítko na volantu."); look("lab, key asks")
tap("learnKey"); did("or not", (33, 0)); tell(keyLearning=0, keyCode=0x01000083, keyCount=1, keyLearnt=0x01000083); check("the one that came is named", text("keySays") == "Naposled: další" and "další" in text("keyHas"), (text("keySays"), text("keyHas"))); look("lab, key chosen")
tell(keyCode=0x1234, keyCount=2); check("an unknown one by its number", text("keySays") == "Naposled: 0x1234, celkem 2", text("keySays")); look("lab, key number")
tell(keyTaps=1); wait(100); check("the switch is off: the button changes nothing", scr() == "lab"); tap("swKey"); did("turned on", (32, 1)); tell(keyOn=1)
tell(car=2); wait(800); commands.clear(); tell(keyTaps=2); wait(200); check("pressed: CarPlay", scr() == "cp", scr()); tell(live=2, pictureHeight=856); tell(keyTaps=3); wait(200); check("pressed again: home", scr() == "home", scr())
place(3); tell(keyTaps=4); wait(200); check("not in full view: nothing", scr() == "home"); place(4); tell(car=1, live=0, pictureHeight=0); tell(keyTaps=5); wait(200); check("no iPhone: it stays at home", scr() == "home")
tell(car=2, lent=1); wait(200); tell(keyTaps=6); wait(300); check("the camera has the screen: the button on the wheel opens nothing", scr() == "home", scr()); tell(lent=0); wait(200); tell(keyTaps=7); wait(300); check("after it: CarPlay", scr() == "cp", scr())
tell(live=2, pictureHeight=856, lent=1); wait(200); tell(keyTaps=8); wait(300); check("the camera over CarPlay: the button does not lead home", scr() == "cp", scr()); tell(lent=0); wait(200); tell(keyTaps=9); wait(300); check("after it: home", scr() == "home", scr())
tell(car=1, live=0, pictureHeight=0, keyOn=0)
tap("toSet"); tap("toLab"); tell(lateKeys=0); check("a unit without the keys' functions: said", text("keySays") == "Auto aplikaci tlačítka nehlásí.", text("keySays")); look("lab, no keys"); tell(lateKeys=1)
tap("labMore"); tell(boot=1); look("lab, boot on"); tell(boot=0); tap("labBack"); tap("back")
tap("toSet"); tap("toLab"); tap("labMore"); commands.clear(); tap("swBoot"); did("start with the car: asked for", (34, 1)); tell(boot=3); check("it is being tried", "Zkouším" in text("bootSays") and part("swBoot").property("on")); look("lab, boot asks")
for state, words in ((1, "zamkneš"), (-2, "nepodařilo spustit"), (-1, "nepodařilo uložit"), (2, "samo vypnulo"), (0, "zatím nevyzkoušeno")): tell(boot=state); check("start with the car: " + words, words in text("bootSays"), text("bootSays")); look("lab, boot %d" % state)
tell(boot=1); tap("swBoot"); did("and off", (34, 0)); tell(boot=0); tap("labMore"); tap("labMore")
check("0.7.0: how much of the map is seen is chosen on the page of the driver display, not here", part("far0") is None)
tap("shows0"); did("what the map shows: the turn is chosen already"); tap("shows2"); did("nothing but the map", (36, 2)); tell(dimShows=2); tap("shows1"); did("the time of arrival", (36, 1)); tell(dimShows=1); look("lab, map shows")
check("0.7.2: the words on those three keep eight points from the edges", all(part("shows%d" % i).width() - max(c.property("contentWidth") for c in part("shows%d" % i).children() if c.property("contentWidth")) >= 16 for i in range(3)), [part("shows%d" % i).width() for i in range(3)])
tap("shows0"); did("and the turn again", (36, 0)); tell(dimShows=0); tap("labBack"); check("back to the settings", scr() == "set"); tap("back"); check("and home", scr() == "home")
tell(car=2); wait(200); check("an iPhone is there and nothing is in the way: no word above the row", not among("home", "cpText"), among("home", "cpText")); tell(car=1); check("none: what to do", among("home", "cpText") == "Připoj iPhone kabelem", among("home", "cpText"))

# ---- 0.7.0: English. Every text of the pages has its counterpart, each page is looked at once more, and nothing Czech is left on it ----
import glob, json, re, shutil, tempfile
words = json.loads("{" + open(os.path.join(PKG, "qml", "Words.js"), encoding="utf-8").read().split("var en = {", 1)[1].rsplit("}", 1)[0] + "}")
sources = sorted(glob.glob(os.path.join(PKG, "qml", "*.qml"))) + [os.path.join(PKG, "qml", n) for n in ("Paint.js", "Models.js")]      # Skins.js has its English beside each name
literals = [(os.path.basename(f), json.loads('"' + m + '"'), bool(through)) for f in sources for line in open(f, encoding="utf-8") for through, m in re.findall(r'(\bw\()?"((?:[^"\\]|\\.)*)"', line.split(" //")[0] if not line.lstrip().startswith("//") else "")]
used = [m for f, m, through in literals if through or m in words]
check("the pages have texts", len(used) > 150, len(used)); check("each has its English", not [u for u in used if u not in words], [u for u in used if u not in words]); check("and no English is left over", not [k for k in words if k not in used], [k for k in words if k not in used])
bare = [(f, m) for f, m, through in literals if not through and m not in words and re.search("[áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]", m) and m not in ("Čeština", "Auto: čeština")]
check("no Czech text of a page goes around it", not bare, bare)
def czech():
    found = []
    def walk(item):
        if not item.isVisible(): return
        t = item.property("text")
        if isinstance(t, str) and re.search("[áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]", t) and item.objectName() != "languageSays": found.append(t)
        for c in item.childItems(): walk(c)
    walk(part("box")); return found
def english(name): wait(80); look("en, " + name); check("en, %s: nothing Czech on it" % name, not czech(), czech())
tell(lang=1, langSet=2, car=1, dim=0, live=0, clock=8 * 60 + 5, day=30, month=12, weekday=3); wait(100); check("the date in English", text("date") == "Wednesday 30 December", text("date")); english("home")
for m in range(12): tell(month=m + 1, day=28, weekday=m % 7); english("home, month %d" % (m + 1))
tell(tyre0=1500); english("home, low"); tell(tyre1=1500); english("home, two low"); tap("low"); english("car"); tell(tyre0=2400, tyre1=2400)
for state in (0, -1, -2): tell(carState=state); english("car, state %d" % state)
tell(carState=1); tap("back"); place(3); english("tile"); place(4)
for dim in (2, 4, -5, -1): tell(dim=dim); english("home, map %d" % dim)
tell(car=2)
for dim in (0, 3): tell(dim=dim); english("home, iPhone, map %d" % dim)
tell(car=1)
tell(dim=0); tap("toSet"); english("set")
for said in (1, 2, 3, 4): tell(logSaid=said); english("set, log %d" % said)
tell(logSaid=1); root.setProperty("logWaits", True); english("set, log stuck"); root.setProperty("logWaits", False); tell(logSaid=0)
for pinch in (-2, -1, 0, 1, 2): tell(pinch=pinch); english("set, fingers %d" % pinch)
tell(pinch=0, dim=5); english("set, map on"); tap("toDials")
for route in (0, 1, 2):
    for dim in (-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5): tell(dim=dim, route=route); english("dials, map %d %d" % (dim, route))
tell(route=0, dim=5)
for idle in range(4):
    for guided in range(3): tell(dialIdle=idle, dialGuided=guided); english("dials, %d %d" % (idle, guided))
for state in (-1, -2, 2): tell(songOn=1, songState=state); english("dials, song state %d" % state)
tell(songOn=0, songState=0, dimFar=1, dimFarSlow=1); english("dials, far gave way"); tell(dimFar=0, dimFarSlow=0, dialIdle=3, dialGuided=0, dim=0); tap("back")
tap("toLook"); tap("toCarLook"); english("look"); tap("lookMore"); english("look, own")
for said in (-1, -2, -3, -4, -5, -6, 1): tell(ownSaid=said); english("look, own %d" % said)
tell(ownSaid=0, ownKept=1); english("look, own off"); tell(ownKept=0)
own_picture(660, 278); tell(ownCar=1, ownSaid=1); wait(300); english("look, own taken"); tell(ownSaid=0); english("look, own there"); tap("back"); english("theme, own"); tap("back"); english("set, own"); tell(ownCar=0); os.remove(OWN); tap("toLab"); english("lab")
tell(songOn=1, songState=-2)
for said in range(7): tell(dumpSaid=said); english("lab, copy %d" % said)
tap("labMore"); tap("labMore"); tell(dimLow=1); wait(60); check("en: the lower map that is still on is there to be turned off", shown("swLow")); english("lab, lower map"); tell(dimLow=0); tell(dev=1, iconSaid=43); english("lab, icon put")
tell(dev=0, iconSaid=0); tap("labMore")
tell(songOn=0, songState=0, dumpSaid=0, keyLearning=1); english("lab, key asks"); tell(keyLearning=0, keyCode=0x01000083, keyCount=3, keyLearnt=0x01000080); english("lab, key"); tell(lateKeys=0); english("lab, no keys"); tell(lateKeys=1, keyCode=0, keyCount=0, keyLearnt=0); tap("labMore")
s_ = scr(); root.setProperty("scr", "set"); root.setProperty("devPad", True); tell(devSaid=2); english("set, dev wrong"); tell(devSaid=0); english("set, dev keys"); root.setProperty("devPad", False); root.setProperty("scr", s_); wait(100)      # 0.8.0
for state in (-2, -1, 0, 1, 2, 3): tell(boot=state); english("lab, boot %d" % state)
tell(boot=0); tap("labBack"); tap("back"); tap("carplay"); english("cp, no iPhone"); tell(car=2)
for live in (-1, -2, -3, -4, -5, 3, 1): tell(live=live); wait(1000); english("cp, live %d" % live)
tell(live=2, pictureHeight=480); english("cp, small"); tell(live=0, pictureHeight=0, size=0, car=1); wait(1100); english("cp, size"); tell(size=1)
for car in (-1, -2, -3, 0): tell(car=car); wait(100); english("cp, car %d" % car); place(3); english("tile, car %d" % car); place(4)
tap("homeArea") if shown("homeArea") else None; root.setProperty("scr", "home"); tell(car=1, live=0, lang=0, langSet=1, day=30, month=12, weekday=3); wait(100); check("and Czech again", text("date") == "středa 30. prosince", text("date"))

# ---- 0.7.2: the clock's look: a tap on the clock opens a sheet with six typefaces, five weights, three sizes and eight colours, for the page, the dials or both ----
FACES = ["dnesni", "oble", "patkove", "vysoke", "technicke", "siroke"]; WEIGHTS = [300, 400, 500, 700, 900]; OLD = 80
styled = lambda f, w, s, c=0: f | w << 3 | s << 6 | c << 8
def digits(where):                                             # the five signs of the clock that is drawn with a typeface: (left, top, right, bottom of what is seen, text, family, colour)
    out = []
    for i in range(5):
        d = part("digit%d" % i, part(where)); r = d.mapRectToScene(d.boundingRect()); w = d.property("contentWidth")
        out.append((r.x() + (r.width() - w) / 2, r.y(), r.x() + (r.width() + w) / 2, r.bottom(), d.property("text"), d.property("font").family(), d.property("color").name()))
    return out
tell(clock=20 * 60 + 8, clockMid=OLD, clockDim=OLD, clockPlace=0); wait(100); commands.clear()
check("as it comes, the clock is the pictures of old and no typeface is loaded", shown("clock") and not part("digit0", part("clockFace")) and not shown("clockFont0"))
tap("toClock"); wait(150); check("a tap on the clock opens the sheet, and asks the car for nothing", shown("clockFont0") and shown("clockReset") and shown("clock")); did("no command yet"); look("home, clock sheet")
check("the sheet says what is chosen: today's typeface, the middle weight and size, white", part("clockFont0").property("on") and part("clockKnob").x() == 1 + 111 * 2 and part("clockSize1").property("on") and part("clockPlace0").property("color").name() == "#f4f6f8")
tap("clockFont3"); did("a typeface goes to both clocks", (53, styled(3, 2, 1)), (54, styled(3, 2, 1))); tell(clockMid=styled(3, 2, 1), clockDim=styled(3, 2, 1)); wait(200)
check("then the clock is drawn with it, and the pictures are gone", not shown("clock") and part("digit0", part("clockFace")).isVisible() and "".join(d[4] for d in digits("clockFace")) == "20:08" and digits("clockFace")[0][5] == "V60 H vysoke 500", digits("clockFace")); look("home, clock sheet, tall")
knob = part("clockWeight"); at = knob.mapToScene(QPoint(26 + 111 * 4, 33)).toPoint(); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at); wait(30)
did("the weight by a tap on its line", (53, styled(3, 4, 1)), (54, styled(3, 4, 1))); tell(clockMid=styled(3, 4, 1), clockDim=styled(3, 4, 1)); wait(150); check("and the knob goes there", part("clockKnob").x() == 1 + 111 * 4)
QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at); wait(30); QTest.mouseMove(view, knob.mapToScene(QPoint(26 + 111, 33)).toPoint()); wait(30); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, knob.mapToScene(QPoint(26 + 111, 33)).toPoint()); wait(30)
did("or by a finger drawn along it, once for the step it comes to", (53, styled(3, 1, 1)), (54, styled(3, 1, 1))); tell(clockMid=styled(3, 1, 1), clockDim=styled(3, 1, 1))
tap("clockSize2"); did("the size", (53, styled(3, 1, 2)), (54, styled(3, 1, 2))); tell(clockMid=styled(3, 1, 2), clockDim=styled(3, 1, 2))
tap("clockInk5"); did("the colour", (53, styled(3, 1, 2, 5)), (54, styled(3, 1, 2, 5))); tell(clockMid=styled(3, 1, 2, 5), clockDim=styled(3, 1, 2, 5)); wait(150)
check("the digits have the colour and the date its darker one", digits("clockFace")[0][6] == "#cdbdf5" and part("date").property("color").name() == "#a497c4", (digits("clockFace")[0][6], part("date").property("color").name())); look("home, clock sheet, lavender")
tap("clockPlace1"); did("only here: the car is told so, the clocks stay", (55, 1)); tell(clockPlace=1); tap("clockFont4"); did("and a choice changes the page's clock alone", (53, styled(4, 1, 2, 5))); tell(clockMid=styled(4, 1, 2, 5)); wait(150)
tap("clockPlace2"); did("between the dials", (55, 2)); tell(clockPlace=2); wait(100); check("the sheet shows that clock's look now", part("clockFont3").property("on") and not part("clockFont4").property("on"))
tap("clockSize0"); did("and a choice changes that clock alone", (54, styled(3, 1, 0, 5))); tell(clockDim=styled(3, 1, 0, 5)); wait(100); check("the page's clock is as it was", digits("clockFace")[0][5] == "V60 H technicke 400")
tap("clockPlace0"); did("everywhere again: both get what the sheet showed", (55, 0), (53, styled(3, 1, 0, 5)), (54, styled(3, 1, 0, 5))); tell(clockPlace=0, clockMid=styled(3, 1, 0, 5)); wait(100)
tap("clockClose"); wait(100); check("the cross closes the sheet, the look stays", not shown("clockFont0") and part("digit0", part("clockFace")).isVisible() and shown("carplay")); look("home, clock tall small lavender")
tap("toClock"); wait(100); check("open again", shown("clockFont0")); tap("clockAway"); wait(100); check("a tap above the sheet closes it too", not shown("clockFont0"))
tap("toClock"); wait(100); tap("toSet"); wait(100); check("as does one on the settings' button, which is above it: the first tap only closes", scr() == "home" and not shown("clockFont0"))
tap("toClock"); wait(100); tell(layoutState=3); wait(100); tell(layoutState=4); wait(100); check("and so does the app going into its tile", scr() == "home" and not shown("clockFont0")); commands.clear()
tap("toClock"); wait(100); tell(lang=1); english("home, clock sheet"); tell(lang=0); wait(60)
tap("clockReset"); did("back to the look of old: for both", (55, 0), (53, OLD), (54, OLD)); tell(clockMid=OLD, clockDim=OLD); wait(150); check("the pictures are back", shown("clock") and not part("digit0", part("clockFace")) and part("date").property("color").name() == "#c5ccd4")
tap("clockClose"); wait(60)
# every look there is, at the widest times: the typeface is the chosen one, the digits are apart, as high as asked, and inside the room the page has for them (to 640 across, above row 318 of the page)
box = part("box"); top = box.mapRectToScene(box.boundingRect()).y(); left = box.mapRectToScene(box.boundingRect()).x(); worst = 0
for f in range(6):
    for w in range(5):
        for size in range(3):
            tell(clockMid=styled(f, w, size), clock=20 * 60 + 8); wait(40)
            if styled(f, w, size) == OLD: check("clock of old: the pictures", shown("clock") and not part("digit0", part("clockFace"))); continue
            d = digits("clockFace"); name = "clock %s %d size %d" % (FACES[f], WEIGHTS[w], size)
            check(name + ": its own typeface", all(x[5] == "V60 H %s %d" % (FACES[f], WEIGHTS[w]) for x in d), d[0][5])
            for when in (20 * 60 + 8, 0, 10 * 60 + 40, 11 * 60 + 11, 23 * 60 + 59):
                tell(clock=when); d = digits("clockFace")
                check(name + " at %d: the signs are apart and in their room" % when, all(a[2] <= b[0] + 1 for a, b in zip(d, d[1:])) and d[0][0] >= left + 20 and d[4][2] <= left + 640, [(round(x[0]), round(x[2])) for x in d])
                worst = max(worst, d[4][2] - left)
            face = part("clockFace"); r = face.mapRectToScene(face.childrenRect()); want = [92, 118, 146][size] * (1.3 if f == 3 else 1); high = part("clockFace").property("item").property("high")
            check(name + ": as high as asked, or as high as 600 across lets it be, and above the car", high <= round(want) and (high >= want - 3 or part("clockFace").property("item").width() >= 590) and top + 98 + high <= top + 318, (high, want))
            if w in (0, 2, 4) or f == 3: look("home, " + name)
print("the widest clock ends at", worst)
for f in range(6):                                             # the tile takes the page's look, in its own size
    tell(clockMid=styled(f, 4, 2, f + 1), clock=20 * 60 + 8, lang=1 if f % 2 else 0, month=9, weekday=3); place(3); wait(150); d = digits("tileFace")
    check("tile, %s: the look is the page's, the pictures are gone" % FACES[f], not shown("tileClock") and d[0][5] == "V60 H %s 900" % FACES[f] and d[0][6] == ["#ffffff", "#a6ccf7", "#f0d3a0", "#b2dcc3", "#8fdde0", "#cdbdf5", "#f5bfd0", "#efe58f"][f + 1] and d[4][2] - d[0][0] <= 232, d)
    look("tile, clock %s" % FACES[f]); place(4); wait(60)
tell(clockMid=OLD, lang=0, month=12, weekday=3); place(3); wait(100); check("tile: and of old the pictures", shown("tileClock") and not part("digit0", part("tileFace"))); place(4); wait(100)
tap("toSet"); wait(100); tap("toDials"); wait(100); tell(dialIdle=0, dialTint=1, clockDim=OLD); wait(60); check("dials: the preview's clock has the colour of that page", part("previewClock").property("color").name() == "#a6ccf7")
tell(clockDim=styled(0, 2, 1, 7)); wait(60); check("dials: unless the clock has its own", part("previewClock").property("color").name() == "#efe58f"); look("dials, clock colour of its own")
tell(clockDim=OLD, dialIdle=3, dialTint=0); tap("back"); wait(60); tap("back"); wait(100); check("home again", scr() == "home"); commands.clear()

# ---- a build with one paint and one set of wheels, as testers get it. 0.7.0: nothing to choose, so no way to that page. 0.8: the page is for the own picture alone ----
top = tempfile.mkdtemp(); one = os.path.join(top, "pkg"); shutil.copytree(os.path.join(PKG, "qml"), os.path.join(one, "qml"))
js = open(os.path.join(one, "qml", "Paint.js"), encoding="utf-8").read(); head, paints = js.split("var paints = [", 1); paints, rest = paints.split("]\nvar wheels = [", 1); wheels, tail = rest.split("\n]", 1)
open(os.path.join(one, "qml", "Paint.js"), "w", encoding="utf-8").write(head + "var paints = [" + paints.split("}")[0] + "}\n]\nvar wheels = [" + wheels.split("}")[0] + "}\n]" + tail)
# 0.8.0: the look of the pages (qml/Skins.js): four themes, each with four or five colours. The look of old unless another is chosen; every theme has the same things on its home page
THEMES = (("Původní", "Classic", ("Uhel", "Denim", "Soumrak", "Jehličí")), ("Dlaždice", "Tiles", ("Oranžová", "Denim", "Soumrak", "Jehličí", "Úsvit")), ("Klid", "Calm", ("Denim", "Soumrak", "Jehličí", "Úsvit", "Led")), ("Krajina", "Landscape", ("Soumrak", "Denim", "Jehličí", "Úsvit", "Led")))
TX = {"Denim": "#eef1f5", "Soumrak": "#ece7e0", "Jehličí": "#ebf1ed", "Úsvit": "#f2ebe9", "Led": "#f4f5f6"}
def at_home(name): item = part(name, part("home")); return item.property("text") if item and item.isVisible() else ""      # the tile and the theme's page have parts of the same names
page_of = lambda name: str(part(name).property("source").toString()).split("/")[-1]
def calm(): tell(lang=0, live=2, pictureHeight=856, lent=0, car=2, dim=5, route=1, dialGuided=0, dialIdle=0, clock=10 * 60 + 40, day=31, month=12, weekday=4, model=1, ownCar=0, paint=0, wheel=0, scene=0, clockMid=OLD, clockDim=OLD, tyre0=2400, tyre1=2400, tyre2=2400, tyre3=2400, carState=1, songOn=1, songIs=1, songTitle="Želva", songArtist="Olympic", navApp=0, logSaid=0, theme=0, tone=0); root.setProperty("scr", "home"); place(4); wait(200); commands.clear()
calm()
check("the look of old unless another is chosen: its pages", page_of("home") == "Home.qml" and page_of("tile") == "Tile.qml" and shown("clock"), (page_of("home"), page_of("tile")))
# 0.8.1, from the first drive with 0.8.0: one tap on the settings icon also pressed the language button that came up under the finger, taps were lost, and the icon lay right under the car's strip
def finger(at, up=None, pause=0): QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at); QTest.qWait(20); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, up or at); QTest.qWait(pause)
def middle(name, inside=None): item = part(name, part(inside)) if inside else part(name); return item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()
for n in range(4):
    tell(theme=n, tone=0); root.setProperty("scr", "home"); wait(700); commands.clear(); touches.clear(); was = root.property("langSet")
    spot = middle("toSet", "home"); gap = part("toSet", part("home")).mapToScene(QPoint(0, 0)).y() - root.property("safeY")
    check("theme %d: the settings icon begins below the car's strip, and is large enough" % n, gap >= 14 and part("toSet", part("home")).width() >= 76 and part("toSet", part("home")).height() >= 76, gap)
    finger(spot); finger(spot, pause=40); finger(spot, pause=40)
    check("theme %d: a tap on the settings icon opens the settings, and what comes at once after it at the same place presses nothing there" % n, scr() == "set" and not commands and root.property("langSet") == was and [t[0] for t in touches] == [61, 62, 65, 63, 65, 63], (scr(), commands, touches))
    under = [name for name in ("language", "toLab", "back", "toDev") if part(name, part("set")) and part(name, part("set")).isVisible() and part(name, part("set")).contains(part(name, part("set")).mapFromScene(QPointF(spot)))]
    check("theme %d: the language's button is not under that icon any more" % n, "language" not in under, under)
    wait(400); commands.clear(); touches.clear(); tap("language"); did("theme %d: the language is still a tap, once the page has settled" % n, (46, (was + 1) % 3)); tell(langSet=was)
    root.setProperty("scr", "home"); wait(700); commands.clear(); touches.clear()
    spot = middle("app2", "home"); finger(spot); finger(spot, pause=40)
    check("theme %d: a touch on a shortcut that the unit gives twice opens it once (the second falls on CarPlay, which is open by then, or is not taken)" % n, [c for c in commands if c[0] == 21] == [(21, 2)] and [t[0] for t in touches][:2] == [61, 62] and 62 not in [t[0] for t in touches][2:], (commands, touches)); root.setProperty("scr", "home"); wait(700); commands.clear(); touches.clear()
    item = part("app1", part("home")); spot = middle("app1", "home"); low = QPoint(spot.x(), spot.y() + int(item.height() / 2) + 30)
    finger(spot, low, pause=400); check("theme %d: a finger that comes down on a shortcut and slides 30 rows out of it as it lifts still counts" % n, [c for c in commands if c[0] == 21] == [(21, 1)], commands); root.setProperty("scr", "home"); wait(700); commands.clear(); touches.clear()
    finger(spot, QPoint(spot.x(), spot.y() + int(item.height() / 2) + 90), pause=400); check("theme %d: far out it does not, and the log is told" % n, not commands and [t[0] for t in touches] == [61, 63], (commands, touches))
    check("theme %d: the log gets the place only" % n, touches[0][1] == spot.x() * 1000 + spot.y(), (touches, spot)); touches.clear()
# Review of the candidate: the unit's clock may be set back while the app runs, so no time of day is used; and the gap after a tap is for the same place only (Qt 5.1.1: of seven quick taps at other places only four counted)
check("the page keeps no time of day for its fingers", root.property("tapAt") is None and "Date.now" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qml", "Tap.qml"), encoding="utf-8").read())
tell(theme=0, tone=0); root.setProperty("scr", "theme"); wait(700); commands.clear(); touches.clear()
finger(middle("tone1"), pause=10); check("after a tap a timer of the page runs for 250 ms", root.property("tapping") is True); finger(middle("tone1"), pause=10); finger(middle("tone2"), pause=10)
check("meanwhile the same place is not taken again, another place is", [c for c in commands if c[0] == 57] == [(57, 8), (57, 16)] and [t[0] for t in touches] == [61, 62, 65, 63, 61, 62], (commands, touches))
wait(300); check("and then the timer is over", root.property("tapping") is False); finger(middle("tone2"), pause=10); check("so the same place counts again", [t[0] for t in touches][-2:] == [61, 62], touches)
tell(theme=0, tone=0); root.setProperty("scr", "set"); wait(700); touches.clear()
for i in range(7): finger(middle("toDev", "set"), pause=30)
check("the seven quick taps on the heading are taken without that gap", shown("devPad") and [t[0] for t in touches] == [61, 62] * 7, touches); touches.clear()
for d in "11": finger(middle("devKey" + d), pause=30)
check("and so is a digit twice", str(part("devPad").property("typed")) == "11" and [t[0] for t in touches] == [61, 62] * 2, touches); tap("devClose"); wait(400); touches.clear()
tell(theme=0, tone=0); root.setProperty("scr", "home"); wait(700); commands.clear()
tap("toSet"); wait(100); check("the settings name the theme and the car", text("lookSays") == "Původní, V60", text("lookSays")); tap("toLook"); wait(150)
check("the page of the theme and the car: four themes, the first chosen, its four colours, and the way to the car", scr() == "theme" and all(text("themeName%d" % i) == THEMES[i][0] for i in range(4)) and part("theme0").property("on") and [text("toneName%d" % i) for i in range(4)] == list(THEMES[0][2]) and not part("tone4") and text("carSays") == "V60, Hory", [text("toneName%d" % i) for i in range(4)])
look("theme page, classic")
check("0.8.0: the range on fuel: a switch under the colours, off", shown("swRange") and not part("swRange").property("on")); tap("swRange"); did("asked for", (58, 1)); tell(rangeOn=1, range=640); check("shown", part("swRange").property("on")); look("theme page, range"); tell(lang=1); english("theme page, range"); tell(lang=0); tap("swRange"); did("and off", (58, 0)); tell(rangeOn=0)
tap("theme0"); tap("tone0"); did("what is chosen is not chosen again")
for n, (name, en, tones) in enumerate(THEMES):
    tell(theme=0, tone=0); root.setProperty("scr", "theme"); wait(100); commands.clear()
    if n: tap("theme%d" % n); did("theme %s: asked for with the colour it had last" % en, (57, n + 8 * 7))
    tell(theme=n); wait(250)
    check("%s: its pages" % en, page_of("home") == "Home%s.qml" % ("", "2", "3", "6")[n] and page_of("tile") == ("TileM.qml" if n else "Tile.qml") and part("theme%d" % n).property("on"), (page_of("home"), page_of("tile")))
    check("%s: its colours by name" % en, [text("toneName%d" % i) for i in range(len(tones))] == list(tones) and not part("tone%d" % len(tones)), [text("toneName%d" % i) for i in range(len(tones))])
    for t in range(len(tones)):
        if t: tap("tone%d" % t); did("%s, colour %d: asked for" % (en, t), (57, n + 8 * t))
        tell(tone=t); wait(200); look("theme page, %s %d" % (en, t))
        root.setProperty("scr", "home"); wait(200); look("theme %s %d, home" % (en, t))
        if n == 0: check("%s %d: the clock of old" % (en, t), shown("clock") and shown("date"))
        else: want = "#f3f3f1" if n == 1 else TX[tones[t]]; check("%s %d: the clock is drawn in the theme's text colour" % (en, t), shown("date") and len(digits("clockFace")) == 5 and digits("clockFace")[0][6] == want, (digits("clockFace")[0][6], want))
        root.setProperty("scr", "theme"); wait(100)
    tell(tone=0); root.setProperty("scr", "home"); wait(200)
    # the same things on every home page
    tap("carplay"); wait(100); check("%s: CarPlay opens" % en, scr() == "cp"); root.setProperty("scr", "home"); wait(100); commands.clear()
    for k in (1, 2, 3): tap("app%d" % k); wait(60); check("%s: shortcut %d asks the iPhone and CarPlay comes up" % (en, k), (21, k) in commands and scr() == "cp", commands); root.setProperty("scr", "home"); wait(100); commands.clear()
    if n == 1:
        tap("mapOff"); did("Tiles: the driver display is turned off", (4, 0)); tell(dim=0); wait(60); check("said, and why the shortcuts are grey", text("mapText") == "Zkratky fungují jen s mapou" and not part("map").property("on"), text("mapText")); look("theme Tiles, map off")
        tap("map"); did("on: not without the page that warns"); check("Tiles: that page", scr() == "dials"); tap("dials1"); did("there it is turned on", (4, 60)); root.setProperty("scr", "home"); tell(dim=5); wait(60); check("it says what is there", text("mapText") == "Mapa", text("mapText")); tap("mapSwap"); did("a tap on the tile changes the map for the clock", (41, 2)); tell(dialGuided=2); wait(60); check("said", text("mapText") == "Hodiny", text("mapText")); tell(dialGuided=0)
    else:
        tap("map"); did("%s: the driver display's icon changes the map for the clock" % en, (41, 2)); tell(dim=0); wait(60); tap("map"); did("%s: off, it turns nothing on" % en); check("%s: but opens the page that warns" % en, scr() == "dials"); root.setProperty("scr", "home"); tell(dim=5)
    tap("toSet"); wait(100); check("%s: the settings open and name the theme and the car" % en, scr() == "set" and text("lookSays") == name + ", V60", text("lookSays")); look("theme %s, set" % en)
    if n == 1:
        for what, sent in (("swAuto1", (10, 1)), ("swConnect1", (17, 1)), ("swButton0", (11, 0)), ("swPinch1", (6, 2)), ("nav1", (39, 1)), ("nav2", (39, 2)), ("saveLog", (15, 0)), ("language", (46, 2))): tap(what); did("Tiles, settings: " + what, sent)
        tap("nav0"); tap("swAuto0"); did("what is chosen is not chosen again")
        for said, words in ((1, "Ukládám"), (2, "Uloženo"), (3, "není"), (4, "nejde zapsat"), (0, "zasuň flashku")): tell(logSaid=said); look("theme Tiles, set, log %d" % said); check("Tiles, the log %d: said" % said, words in text("logSays"), text("logSays"))
        for pinch in (-2, -1, 0, 1, 2, 3): tell(pinch=pinch); look("theme Tiles, set, fingers %d" % pinch)
        tell(pinch=0); tap("toDials"); check("Tiles: the driver display's page", scr() == "dials"); tap("back"); tap("toLab"); check("Tiles: the trials", scr() == "lab"); tap("labBack")
        for i in range(7): tap("toDev")
        check("Tiles: seven taps on the title open the keys", shown("devPad")); look("theme Tiles, keys"); tap("devClose")
    for page in ("dials", "lab", "look", "car"): root.setProperty("scr", page); wait(150); look("theme %s, %s" % (en, page))
    root.setProperty("scr", "home"); wait(100)
    for m in range(8): tell(model=m); wait(150); look("theme %s, model %d" % (en, m))
    tell(model=1, car=1, dim=1); wait(100); look("theme %s, no iPhone" % en); check("%s: without an iPhone it says what to do" % en, "Připoj iPhone" in at_home("cpText").replace("\n", " "), at_home("cpText"))
    tell(car=0); wait(60); look("theme %s, looking" % en); tell(car=2, dim=2, tyre0=1500, tyre3=1700); wait(100); look("theme %s, low and a hint" % en); check("%s: low tyres and what the map needs are said" % en, at_home("lowText") == "Nízký tlak ve 2 pneumatikách" and at_home("mapText") == "Kvůli mapě znovu připoj iPhone", (at_home("lowText"), at_home("mapText")))
    tap("low"); check("%s: the warning leads to the tyres" % en, scr() == "car"); tap("back"); tell(dim=3); wait(60); look("theme %s, waits for the map" % en); tell(dim=5, tyre0=2400, tyre3=2400)
    tap("toClock"); wait(150); check("%s: a tap on the clock opens its sheet" % en, shown("clockFont0")); look("theme %s, sheet" % en); tap("clockAway"); wait(60)
    for f in range(6):
        for s in range(3): tell(clockMid=styled(f, 4, s, 7)); wait(120); look("theme %s, clock %d size %d" % (en, f, s)); d = digits("clockFace"); check("%s, clock %d size %d: the chosen colour comes before the theme's" % (en, f, s), n == 0 or d[0][6] == "#efe58f" and part("date").property("color").name() == "#bfb772", d[0][6])
    tell(clockMid=OLD, month=9, day=30, weekday=3); wait(100); look("theme %s, long date" % en)
    # 0.8.0: the range on fuel next to the date, only if the driver wants it and the car says it
    check("%s: no range unless it is wanted" % en, not at_home("range")); tell(rangeOn=1, range=640); wait(80); look("theme %s, range" % en); r = part("range", part("home")); edge = r.mapRectToScene(r.boundingRect()).right()
    check("%s: the range on fuel next to the longest date, clear of the settings' button" % en, at_home("range") == "640 km" and edge < 10 + 640, (at_home("range"), edge))
    pump = part("pump", part("home")); check("%s: 0.8.3: a pump stands before it, between the date and the words" % en, pump.isVisible() and pump.mapRectToScene(pump.boundingRect()).right() < r.mapRectToScene(r.boundingRect()).left()); tell(rangeOn=0); wait(60); check("%s: and goes with it" % en, not pump.isVisible()); tell(rangeOn=1); wait(60)
    for f in range(6): tell(clockMid=styled(f, 4, 2, 0)); wait(100); look("theme %s, range, clock %d" % (en, f))
    tell(clockMid=OLD, lang=1, songTitle="Help", songArtist="Beatles"); wait(120); english("theme %s, range" % en); r = part("range", part("home")); check("%s: in English too, and it fits" % en, at_home("range") == "640 km" and r.mapRectToScene(r.boundingRect()).right() < 650, at_home("range")); tell(lang=0, songTitle="Želva", songArtist="Olympic")
    tell(range=-1); wait(60); check("%s: the car does not say it: nothing" % en, not at_home("range")); tell(range=640, carState=-1); wait(60); check("%s: nor when the car says nothing at all" % en, not at_home("range")); tell(carState=1, rangeOn=0); wait(60); check("%s: and off again" % en, not at_home("range"))
    place(3); wait(200); look("theme %s, tile" % en); check("%s: the tile has the date and CarPlay" % en, shown("tileDate") and shown("tileCarPlay")); tell(car=1); wait(60); look("theme %s, tile, no iPhone" % en); tell(car=-1); wait(60); look("theme %s, tile, trouble" % en); tell(car=2)
    full.clear(); tap("tileArea"); asked("%s: a tap on the tile asks for full view" % en, 1); place(4); wait(150)
    tell(lang=1, songTitle="Help", songArtist="Beatles"); wait(150)
    for page in ("home", "set", "theme", "dials", "look"): root.setProperty("scr", page); wait(150); english("theme %s, %s" % (en, page))
    root.setProperty("scr", "theme"); wait(100); check("%s: English names of the themes" % en, [text("themeName%d" % i) for i in range(4)] == [x[1] for x in THEMES], [text("themeName%d" % i) for i in range(4)])
    tell(car=1, dim=2, tyre0=1500); root.setProperty("scr", "home"); wait(100); english("theme %s, home, no iPhone, low" % en); place(3); wait(150); english("theme %s, tile" % en); place(4); tell(lang=0, car=2, dim=5, tyre0=2400, month=12, day=31, weekday=4, songTitle="Želva", songArtist="Olympic")
tell(theme=9, tone=0); wait(150); check("a number that is no theme: the look of old", page_of("home") == "Home.qml" and shown("clock")); tell(theme=2, tone=6); wait(150); check("a number that is no colour of the theme: its first", digits("clockFace")[0][6] == "#eef1f5", digits("clockFace")[0][6])
tell(theme=0, tone=1); wait(150); look("theme Classic 1, home again"); check("the look of old in another colour: its own ring for CarPlay and the car in its tone", src(part("icon0")) == "carplay-pripojeno.png" and "chladna" in str(part("sketch", part("home")).property("source").toString()), src(part("icon0")))
tell(theme=0, tone=0); wait(150); check("and back: the pictures of old", src(part("icon0")) == "rada-carplay.png" and str(part("sketch", part("home")).property("source").toString()).endswith("img/modely/v60.png")); calm()

# 0.8.3: the unit says a finger is higher than the driver sees it. With a lift of 30 the whole drawn button takes it, and 30 rows below it nothing does
def taken_back(name, after):
    """the unit takes a press back: the area loses the mouse `after` ms after the finger came down"""
    item = part(name); finger = item.findChild(QQuickItem, "finger"); QTest.qWait(400)
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()); QTest.qWait(after); finger.ungrabMouse(); QTest.qWait(60)
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()); QTest.qWait(60)      # the finger goes up where it came down: nobody has the mouse then
def fingers(): return [c for c, v in touches], [c for c, v in commands]
def afresh(): root.setProperty("scr", "home"); wait(400); commands.clear(); touches.clear()
check("0.8.3: the fuse of the touch is on", root.property("tapFuse") == 1); afresh()
taken_back("toSet", 2); check("a press taken back at once is a tap", scr() == "set" and fingers() == ([61, 64], [66]), (scr(), touches, commands)); afresh()
taken_back("toSet", 150); check("one taken back later is none", scr() == "home" and fingers() == ([61, 64], []), (scr(), touches, commands)); afresh()
root.setProperty("tapFuse", 0); taken_back("toSet", 2); check("turned off: none either", scr() == "home" and fingers() == ([61, 64], []), (scr(), touches, commands)); root.setProperty("tapFuse", 1); afresh()
taken_back("toSet", 2); spot = QPoint(10 + 60, 56 + 50); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, spot); QTest.qWait(80)      # the back button of the settings, under a finger at once
check("one touch acts once: no release after it, and what comes under a finger on the next page at once is not pressed", scr() == "set" and fingers() == ([61, 64, 65, 63], [66]), (scr(), touches, commands)); afresh()
item = part("toSet"); at = item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()
QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at); QTest.mouseMove(view, at + QPoint(-90, 60)); QTest.mouseMove(view, at + QPoint(-200, 140)); item.findChild(QQuickItem, "finger").ungrabMouse(); QTest.qWait(60); QTest.mouseMove(view, at + QPoint(-300, 300)); QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at + QPoint(-300, 300)); QTest.qWait(400)
check("a finger that is drawn away and taken back at once: the button it came down on, once, and nothing where it went up", scr() == "set" and fingers() == ([61, 64], [66]), (scr(), touches, commands)); afresh()
def said(name, dy): item = part(name); QTest.qWait(400); QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, item.mapToScene(QPoint(int(item.width() / 2), 0)).toPoint() + QPoint(0, int(dy) - root.property("tapLift"))); QTest.qWait(60)
root.setProperty("scr", "home"); wait(100); h = part("toSet").height()
check("no lift: as ever", root.property("tapLift") == 0)
said("toSet", 4); check("no lift: the upper edge of the button takes the finger", scr() == "set", scr()); root.setProperty("scr", "home"); wait(100)
root.setProperty("tapLift", 30); wait(60)
said("toSet", 24); check("a lift of 30: the finger in the upper part of the button (a button at the top of the page cannot take it higher: the page ends there)", scr() == "set", scr()); root.setProperty("scr", "home"); wait(100)
said("toSet", h - 4); check("a lift of 30: the finger at its lower edge", scr() == "set", scr()); root.setProperty("scr", "home"); wait(100)
said("toSet", h + 45); check("a lift of 30: the finger well below it is no tap", scr() == "home", scr()); root.setProperty("scr", "home"); wait(100)
said("toSet", -45); check("a lift of 30: nor the finger well above it", scr() == "home", scr())
root.setProperty("tapLift", 0); root.setProperty("scr", "home"); wait(100)

first = (view, root); view = QQuickView(); view.setResizeMode(QQuickView.SizeRootObjectToView); view.resize(768, 1024); view.setSource(QUrl.fromLocalFile(os.path.join(one, "qml", "main.qml"))); check("it loads", not view.errors(), [e.toString() for e in view.errors()]); view.show(); root = view.rootObject()
place(4); tell(car=1, clock=8 * 60 + 5, day=30, month=12, weekday=3); wait(300); check("the home page is there, with no layer over the car", scr() == "home" and src(part("paint", part("home"))) == "" and src(part("wheel", part("home"))) == ""); look("one paint, home")
tap("toSet"); wait(100); check("the settings lead to the car's look, and name the basic picture, not a paint", shown("toLook") and text("lookSays") == "Původní, Základní" and shown("toDials") and shown("swPinch"), text("lookSays")); look("one paint, set")
tap("toLook"); tap("toCarLook"); wait(100); check("its page has the cars, and no paints or wheels", shown("model0") and shown("model7") and shown("lookMore") and not shown("ownTake") and not shown("paint0") and not shown("wheel0")); look("one paint, look")
tell(model=4); wait(60); check("a car is drawn", src(part("sketch", part("look"))) == "s90.png"); look("one paint, look s90"); tell(model=0)
tap("lookMore"); check("and the own picture is a tap away", shown("ownTake") and not shown("model0")); tap("back")
tell(paint=5, wheel=1); tap("back"); tap("back"); wait(100); check("a number kept from another build shows nothing", src(part("paint", part("home"))) == "" and src(part("wheel", part("home"))) == "")
view.hide(); view, root = first; shutil.rmtree(top)
place(2); wait(100)
warnings = [w for w in warnings if "Injection of parameters" not in w and not ("auto.png" in w and "Error decoding" in w)]      # the second: the picture that was made unreadable on purpose      # Qt 6 wants another way to write it, which Qt 5.1 does not know
check("no warnings from the page", not warnings, warnings)
sys.exit(1 if failed else 0)
