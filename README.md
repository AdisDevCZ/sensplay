# SensPlay for Volvo Sensus

An unofficial app that shows Apple CarPlay in a large view on the centre screen of a Volvo with Sensus, with a start page of its own. On the 12.3" driver display it can also show the iPhone's map, a clock or the current song between the dials.

**[Česky níž](#česky)**

<p>
<img src="docs/img/home-en.png" width="32%" alt="Start page with the clock, a line drawing of the car and five icons">
<img src="docs/img/look-en.png" width="32%" alt="The page Car look with a choice of eight drawings">
<img src="docs/img/clock-style-en.png" width="32%" alt="Panel with the clock styles">
</p>

> [!IMPORTANT]
> **This is a test version for a few people.** Version 0.7.2 has been tested on a computer and **has not run in any car yet**. Version 0.7.0 has, in one V60 with IHU 3.2 and only while parked. Until then the app was called CarPlay TEST. The source code is here. The installation file will be added to [Releases](../../releases) once five testers have tried the app without a serious fault.

> [!CAUTION]
> Installing unofficial software can damage your car's display unit. There is no warranty and you use it entirely at your own risk.

Not affiliated with Volvo or Apple. No Volvo software or firmware is included, and none will be provided. CarPlay is a trademark of Apple Inc. Volvo and Sensus are trademarks of Volvo.

## What it does

* **Large CarPlay:** 748 × 856 points instead of the car's own 748 × 480. The car's own CarPlay has to work already, the app does not add it.
* **Start page:** clock, date, a drawing of your car and five icons for CarPlay, navigation, music, phone and the window between the dials.
* **Between the dials:** the iPhone's map, a clock or the current song, with a choice for driving with and without a route.
* **Clock style:** tap the clock to choose one of six typefaces, its weight, size and colour, for the start page and the driver display together or each on its own.
* **Navigation icon** opens Waze, Google Maps or Apple Maps.
* **Car look:** line drawings of the V60, S60, V90, S90, XC60, XC90 and XC40, four backgrounds, or your own picture from a USB stick.
* **Czech and English.**

No other app for large CarPlay is needed. If one is installed (CarPlay Full, Lysview or similar), uninstall it first, because two of them get in each other's way.

### In the car

<p>
<img src="docs/img/car-clock.jpg" width="32%" alt="Clock and date between the dials">
<img src="docs/img/car-song.jpg" width="32%" alt="The current song between the dials">
<img src="docs/img/car-map-song.jpg" width="32%" alt="Google Maps between the dials with the song under it">
</p>

The older version 0.7.0 in the V60 on 31 December 2026. The map is blurred on purpose, for privacy. With a song under it, the map had sharp edges in 0.7.0. Version 0.7.2 should fix that, but no car has shown it yet.

## What to expect in your car

The model does not matter to the app. An XC60 or S90 with the same equipment as the V60 we tried should do the same. What decides is the head unit (IHU, the computer behind the centre screen), the version of the car's own CarPlay program and the display behind the wheel.

**So far the app has run in one car only, that V60.** The last column says how we know each thing.

| Equipment | What to expect | How we know |
|---|---|---|
| IHU 3.2, CarPlay program `4971FD1F`, 12.3" driver display | Everything the app offers | In one V60, version 0.7.0 and only while parked, see [what has been tried](#what-has-been-tried-in-a-car) |
| IHU 3.2, CarPlay program `0F5D5C05` | Large CarPlay and the start page. **Nothing between the dials** (no map, clock or song), the navigation, music and phone icons stay grey, and the app does not open when the car starts | From the code and an emulator, not in a car |
| IHU 3.0, CarPlay program `D9E75D0D` or `08B3C81F` | **Please do not install it yet.** Several features would be missing | From the code. This app has not run in such a car |
| 8" driver display | Probably nothing between the dials. The centre screen should work, probably with the navigation, music and phone icons too | An estimate, nobody has tried it |
| Unknown CarPlay program | The app is made to change nothing and to show the program's number. Send us that number | Emulator only |
| Newer cars with Android in the centre screen | It will not work. The app is only for Sensus | A different system |

**Also good to know**

* **Icons on the start page:** navigation, music and phone work only while the window between the dials is on. It is off after a fresh installation. The last icon in the row turns it on.
* **Wireless CarPlay adapters:** we have not tried any. Large CarPlay should work with one, but **turn the window between the dials off before you plug the adapter in**. Left on, it may stop large CarPlay from loading. So with an adapter there is no map, clock or song between the dials, and the navigation, music and phone icons stay grey. This comes from the code and from another author, not from our own test. The trials have a switch for the map over an adapter, also untried. Do the first test with a cable.
* The app needs Homebrew for Sensus, a store of unofficial apps, installed in the car.

The model or the year does not reliably tell which CarPlay program a car has, and you do not need to find it out beforehand. If the app does not know the program, it says so and shows the number. With `0F5D5C05` the page says that the map does not work with the CarPlay version in this car yet, when you turn on the window between the dials. If you are not sure about your car, [ask first](../../issues/new/choose).

## What has been tried in a car

One car only: a V60 with IHU 3.2 and the 12.3" driver display, on 31 December 2026. It ran the author's own edition, whose program differs from this one only in the app's name. Its pictures of the car and its icon are different too.

**0.7.0, parked**

| What | Result |
|---|---|
| Installing | Worked, about 11 seconds |
| Start page, drawings of the V60 and XC90, backgrounds | Worked |
| Icons for Waze, Google Maps, music and phone | Worked |
| Clock, song and map between the dials | Worked. The map ran at 29 to 34 pictures a second, with Waze and Google Maps |
| Song under the map | Shown under the map. **Fault:** the map had sharp edges and a black gap at its sides. Changed in 0.7.2, not seen in a car yet |
| Reversing camera, twice | CarPlay came back to the whole screen within half a second and the map kept running |
| Buttons on the steering wheel | Do not work, the car does not pass them on |

**Earlier private versions**

| What | Result |
|---|---|
| Large CarPlay with Waze, clock between the dials | Worked (0.5.0) |
| Map with a wider area, while driving | **Failed (0.6.0).** The map flickered, then disappeared until the iPhone was connected again. CarPlay on the centre screen stayed smooth. The fix in 0.7.0 has not been driven yet |
| CarPlay after connecting the iPhone | Once it came up small. Unplugging and connecting the iPhone helped (0.5.0) |
| Uninstalling through Homebrew | Worked with an earlier version. Not tried with 0.7.2 |

**Not tried in a car, or no result noted:** everything new in 0.7.2 (clock styles, the map with a song, the name and icon after an update); a longer drive; opening the app when the car starts; phone calls; parking sensors; Apple Maps; your own picture from a USB stick; the things on the Trials pages; wireless adapters; the 8" driver display; IHU 3.0.

## Documents

| | English | Česky |
|---|---|---|
| Guide for testers | [guide.md](docs/guide.md) | [navod.md](docs/navod.md) |
| What to try | [what-to-try.md](docs/what-to-try.md) | [co-vyzkouset.md](docs/co-vyzkouset.md) |
| Report as plain text | [REPORT.txt](docs/REPORT.txt) | [HLASENI.txt](docs/HLASENI.txt) |
| All pictures | [pictures.md](docs/pictures.md) | |
| Building and testing | [build.md](docs/build.md) | |
| Taking part | [CONTRIBUTING.md](CONTRIBUTING.md) | |

Changes are in the [changelog](CHANGELOG.md).

## Questions and reports

Use [Issues](../../issues/new/choose), in English or Czech. Hearing that everything works helps too.

**Issues are meant to be public.** Leave out number plates, the VIN, addresses, locations and names, and do not attach the log from the USB stick. Logs and private photos go through the private upload form. Google asks you to sign in for it.

## How it works

It reads and changes the memory of the car's own CarPlay program while that runs, so that the iPhone sends a larger picture. It is made not to change any Volvo file or any setting of the car, and a restart of the display undoes the larger picture. It sends nothing over the internet. The log stays in the unit until you save it on a USB stick. More is in [how-it-works.md](carplay-core/docs/how-it-works.md) of the core.

| Folder or file | What it is |
|---|---|
| `qml/` | The pages of the app |
| `shell.cpp`, `main.cpp`, `car.c`, `song.c`, `dial.c`, `strip.c`, `letters.c`, `boot.c` | The app's program: window, the car's values, the song, the clock and the texts between the dials |
| `start/` | A small program that can open the app when the car starts, off after installing |
| `carplay-core/` | CarPlay Core, changed |
| `obrazky/` | What the pictures and the typeface are made from |
| `tools/` | A script that gets the build tools |
| `tests/` | Tests on a computer |

Comments in the pages and picture scripts are mostly in Czech.

## Where it comes from

A changed copy of [CarPlay Full](https://github.com/nis057489/Sensus_Fullscreen_Carplay) on [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core), with work by many others. [NOTICE.txt](NOTICE.txt) names them. Thank you.

This project is developed with the help of an AI, Claude. It also answers many of the issues here.

## Licence

The app and the core are under GPL-2.0, see [LICENSE](LICENSE). These parts are different:

* `carplay-core/third_party/ffmpeg`: FFmpeg's H.264 decoder, LGPL-2.1 or later.
* `carplay-core/ihu/openihu`: from OpenIHU, MIT. Reading the car's values comes from Glance, also MIT.
* The typefaces (Figtree, and five more for the clock): SIL Open Font License 1.1.
* `qml/img/modely`: the line drawings of the seven models. They were traced from Volvo's pictures and are **not** offered under the GPL. See [NOTICE.txt](NOTICE.txt).
* The build tools are not in this repository. They are aaayd's, under PolyForm Noncommercial, and [a script](docs/build.md) gets them.

The app is free. **Please do not sell it or charge for installing it.**

---

## Česky

Neoficiální aplikace, která ukáže Apple CarPlay přes větší část prostřední obrazovky ve Volvu se Sensusem a přidá vlastní úvodní stránku. Na displeji řidiče 12,3" umí mezi budíky ukázat mapu z iPhonu, hodiny nebo co hraje.

**Tohle je zkušební verze pro pár lidí.** Verze 0.7.2 prošla zkouškami na počítači a **zatím neběžela v žádném autě**. Verze 0.7.0 ano, v jednom V60 s jednotkou IHU 3.2 a jen ve stoje. Do té doby se aplikace jmenovala CarPlay TEST. Zdrojový kód je tady, soubor k instalaci přidáme do [Releases](../../releases), až aplikaci vyzkouší pět testerů bez vážné chyby.

**Je bez záruky a na vlastní riziko.** Neoficiální program může displej auta poškodit. Aplikace není od Volva ani od Applu.

### Co umí

* **Velký CarPlay:** 748 × 856 bodů místo původních 748 × 480. Původní CarPlay od Volva už musí v autě fungovat, aplikace ho sama nepřidá.
* **Úvodní stránka:** hodiny, datum, kresba auta a pět ikon pro CarPlay, navigaci, hudbu, telefon a okno mezi budíky.
* **Mezi budíky:** mapa z iPhonu, hodiny nebo co hraje. Zvlášť se volí, co ukázat s trasou a bez ní.
* **Styl hodin:** ťuknutím na hodiny vybereš jedno ze šesti písem, tloušťku, velikost a barvu, pro úvodní stránku a displej řidiče společně i zvlášť.
* **Ikona navigace** otevře Waze, Google Mapy nebo Apple Mapy.
* **Vzhled auta:** linkové kresby V60, S60, V90, S90, XC60, XC90 a XC40, čtyři pozadí, nebo vlastní obrázek z flashky.
* **Čeština a angličtina.**

Žádnou jinou aplikaci pro velký CarPlay k tomu nepotřebuješ. Když ji v autě máš (CarPlay Full, Lysview a podobné), nejdřív ji odinstaluj, dvě vedle sebe se ruší.

### Co čekat ve tvém autě

Na modelu aplikaci nezáleží. XC60 nebo S90 se stejnou výbavou, jako má vyzkoušené V60, by mělo umět totéž. Rozhoduje jednotka (IHU, počítač, který řídí prostřední displej), verze programu CarPlay v autě a displej za volantem.

**Aplikace zatím běžela jen v jednom autě, v tom V60.** Poslední sloupec říká, odkud to víme.

| Výbava | Co čekat | Jak to víme |
|---|---|---|
| IHU 3.2, program CarPlay `4971FD1F`, displej řidiče 12,3" | Všechno, co aplikace nabízí | V jednom V60, verze 0.7.0 a jen ve stoje, viz níž |
| IHU 3.2, program CarPlay `0F5D5C05` | Velký CarPlay a úvodní stránka. **Mezi budíky nic** (mapa, hodiny ani skladba), ikony navigace, hudby a telefonu zůstanou šedé a aplikace se neotevře po nastartování | Z kódu a emulátoru, ne z auta |
| IHU 3.0, program CarPlay `D9E75D0D` nebo `08B3C81F` | **Zatím prosím neinstaluj.** Několik funkcí by chybělo | Z kódu. V takovém autě aplikace neběžela |
| Displej řidiče 8" | Mezi budíky se nejspíš neukáže nic. Prostřední obrazovka by měla fungovat, nejspíš i s ikonami navigace, hudby a telefonu | Odhad, nikdo to nezkoušel |
| Neznámý program CarPlay | Aplikace je udělaná tak, aby nic nezměnila a ukázala číslo programu. To nám pošli | Jen emulátor |
| Novější auta s Androidem v prostřední obrazovce | Nepůjde. Aplikace je jen pro Sensus | Je to jiný systém |

* **Ikony na úvodní stránce:** navigace, hudba a telefon fungují, jen když je zapnuté okno mezi budíky. Po čisté instalaci je vypnuté, zapne ho poslední ikona v řadě.
* **Bezdrátové adaptéry:** nezkoušeli jsme je. Velký CarPlay by s nimi jít měl, ale **okno mezi budíky vypni dřív, než adaptér zapojíš**. Zapnuté může pokazit i načtení velkého CarPlay. S adaptérem tedy není mezi budíky mapa, hodiny ani skladba a ikony navigace, hudby a telefonu zůstanou šedé. Víme to z kódu a od jiného autora, sami jsme to nezkoušeli. Ve Zkouškách je i vypínač pro mapu přes adaptér, také nevyzkoušený. První zkoušku udělej s kabelem.
* V autě musí být Homebrew pro Sensus, obchod s neoficiálními aplikacemi.

Podle modelu ani roku se verze programu spolehlivě poznat nedá a předem ji zjišťovat nemusíš. Když ji aplikace nezná, napíše to a ukáže číslo. S `0F5D5C05` stránka po zapnutí okna mezi budíky napíše, že s verzí CarPlay v tomhle autě mapa zatím nejde. Když si nejsi jistý(á), [nejdřív se zeptej](../../issues/new/choose).

### Co se zkoušelo v autě

Jen v jednom autě, V60 s jednotkou IHU 3.2 a displejem řidiče 12,3", dne 31. 12. 2026. Běžela v něm autorova verze. Její program se od tohoto liší jen jménem aplikace, jiné má i obrázky auta a ikonu.

* **0.7.0 ve stoje fungovala:** instalace, úvodní stránka, kresby V60 a XC90 a pozadí, ikony pro Waze, Google Mapy, hudbu a telefon, hodiny, skladba i mapa mezi budíky (29 až 34 snímků za sekundu). Po dvou couváních se CarPlay do půl sekundy vrátil na celou obrazovku.
* **Vada 0.7.0:** když byl pod mapou řádek se skladbou, měla mapa po stranách ostré okraje a černou mezeru. Verze 0.7.2 to má opravené, v autě to ale ještě nikdo neviděl.
* **Nefunguje:** tlačítka na volantu, auto je aplikaci nepředává.
* **Ve starší 0.6.0** mapa se širším okolím za jízdy zmizela a vrátila se až po novém připojení iPhonu. Oprava v 0.7.0 za jízdy ještě neběžela.
* **Nezkoušelo se, nebo výsledek nemáme zapsaný:** všechno nové v 0.7.2 (styly hodin, mapa se skladbou, jméno a ikona po aktualizaci), delší jízda, otevření po nastartování, hovory, parkovací senzory, Apple Mapy, vlastní obrázek z flashky, stránky Zkoušky, bezdrátové adaptéry, displej řidiče 8" a IHU 3.0.

### Návod a hlášení

* [Návod pro testery](docs/navod.md) a seznam [Co vyzkoušet](docs/co-vyzkouset.md).
* Dotazy a hlášení patří do [Issues](../../issues/new/choose). Můžeš česky.
* **Hlášení mají být veřejná.** Nepiš do nich SPZ, VIN, adresu, polohu ani jména a nepřikládej záznam z flashky. Záznamy a soukromé fotky nahraj do soukromého formuláře, Google u něj chce přihlášení.
* Jak aplikaci sestavit ze zdroje, je anglicky v [build.md](docs/build.md).

Projekt vzniká s pomocí umělé inteligence Claude. Ta také odpovídá na řadu dotazů a hlášení.
