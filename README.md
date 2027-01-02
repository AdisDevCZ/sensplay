# SensPlay for Volvo Sensus

An unofficial app that shows Apple CarPlay in a large view on the centre screen of a Volvo with Sensus, with a start page of its own. On the 12.3" driver display it can also show the iPhone's map, a clock or the current song between the dials.

**[Česky níž](#česky)**

<p>
<img src="docs/img/home-en.png" width="24%" alt="Start page in the Classic theme: clock, a line drawing of the car and five icons">
<img src="docs/img/tiles-orange.png" width="24%" alt="Start page in the Tiles theme, in orange">
<img src="docs/img/calm-denim.png" width="24%" alt="Start page in the Calm theme, in blue grey">
<img src="docs/img/landscape-dusk.png" width="24%" alt="Start page in the Landscape theme, hills behind the car">
</p>

> [!IMPORTANT]
> **This is a test version. 0.8.3 has not run in a car yet.** What is new in it, above all the repair of touch, is checked on a computer only. The last version tried in a car is 0.8.2, in one V60 with IHU 3.2 and a cable: about 35 minutes, partly on a drive, without a crash. What the app does with a wireless adapter and when the car starts is still known from an emulator only. I know [what works](#what-has-been-tried-in-a-car) and [what does not](#known-faults). I have no full results from other cars, other CarPlay programs or wireless adapters. **Try the reversing camera in a parked car first.** Install it only if you accept that.
> Get the file from [Releases](../../releases), read the [guide](docs/guide.md) and do the [first checks](docs/what-to-try.md) in a parked car: start page, CarPlay, reversing camera, parking sensors, a call. Drive only when they are all right.

> [!CAUTION]
> **Use a cable. If you connect through a wireless adapter all the same, keep the window between the dials and Pinch to zoom off.** A tester with an XC90 and IHU 3.2 reported that the whole display unit restarted after starting an earlier version with an adapter, with the window on. The cause is not known, and I do not claim that 0.8.2 or 0.8.3 repairs it. The app cannot recognise an adapter beforehand, so it can only warn you.

> [!CAUTION]
> Installing unofficial software can damage your car's display unit. There is no warranty and you use it entirely at your own risk.

## Install and update through Homebrew

SensPlay has a repository for Homebrew (SPAppstore), so the car can download it and offer new versions by itself. In the car, with internet: **Repositories**, **Add repository**, type `AdisDevCZ/sensplay`. SensPlay is then under **Apps**.

When I publish a new version, Homebrew shows an **Update** button. Your settings stay. This way is new and nobody has tried it in a car yet. If it does not work, use the [USB stick](docs/guide.md#3-installing).

<a id="known-faults-of-080"></a>
## Known faults

What I know about 0.8.3, from 0.8.0 and 0.8.2 in one V60, from a little that I know of other cars, and from tests on a computer:

* **Touch in Tiles, Calm and Landscape.** In the V60 with 0.8.2 the display itself cancelled about half of the presses in these themes, 75 of 148, right after the finger came down. In Classic it cancelled none of 56. I do not know why. 0.8.3 counts such a press as a tap. That is a safety net, not a repair of the cause, and it has not run in a car. If a theme gives you trouble, choose Classic.
* **The song's name between the dials can be missing**, sometimes until the iPhone is unplugged and connected again. With 0.8.0 that happened in three of five connections, with 0.8.2 in none of five. The cause is not known. The name also goes about 8 seconds after you pause the music.
* **The map between the dials is not always smooth.** With Wider view it runs at 14 to 15 pictures a second. With Near view the iPhone sends 30, but on a drive with 0.8.2 only 15 to 26 of them were drawn.
* **The app's icon can be missing in the car's menu.** In the V60 it was there right after installing 0.8.2 and gone after the display's next start. The app itself opens all the same.
* **The car's own CarPlay can stay black** after you have used the app, until you close the app and connect the iPhone again.
* **Once on the drive** the car closed the app when the iPhone was connected again, and showed its own CarPlay. The app came back by itself after 11 seconds. In another car, with 0.8.1, the car's own CarPlay opened when the iPhone was connected and closed the app. Open SensPlay again then.
* **Open the app when the car starts** (a trial, off after installing) **does not work in 0.8.1 and older versions** in a car whose display brings the app back by itself as a tile that you cannot see. I know of one such car. 0.8.2 is made to repair it, but this is checked only in an emulator.
* **A wireless adapter** takes the screen without being asked. The first two times the car's own CarPlay will probably open and SensPlay will close. From the third connection on CarPlay should come up in SensPlay. This is checked only in an emulator, and with some adapters it may not help at all.

Changed in 0.8.3, checked on a computer only: touch in the three themes, CarPlay opening for an iPhone that is already connected, and a small fuel pump in front of the range. More is in the [changelog](CHANGELOG.md). Have you found another fault? [Tell me](../../issues/new/choose).

## About the app

Not affiliated with Volvo or Apple. No Volvo software or firmware is included, and none will be provided. CarPlay is a trademark of Apple Inc. Volvo and Sensus are trademarks of Volvo.

## What it does

* **Large CarPlay:** 748 × 856 points instead of the car's own 748 × 480. The car's own CarPlay has to work already, the app does not add it.
* **Start page:** clock, date, a drawing of your car and five icons for CarPlay, navigation, music, phone and the window between the dials.
* **Between the dials:** the iPhone's map, a clock or the current song, with a choice for driving with and without a route.
* **Clock style:** tap the clock to choose one of six typefaces, its weight, size and colour, for the start page and the driver display together or each on its own.
* **Navigation icon** opens Waze, Google Maps or Apple Maps.
* **Themes:** four looks of the app, each with four or five colours.
* **Car look:** line drawings of the V60, S60, V90, S90, XC60, XC90 and XC40, or your own picture from a USB stick.
* **Fuel range** next to the date, if you turn it on and the car gives it.
* **Czech and English.**

No other app for large CarPlay is needed. If one is installed (CarPlay Full, Lysview or similar), uninstall it first, because two of them get in each other's way.

## What to expect in your car

The model does not matter to the app. An XC60 or S90 with the same equipment as the V60 I tried should do the same. What decides is the head unit (IHU, the computer behind the centre screen), the version of the car's own CarPlay program and the display behind the wheel.

**Detailed results come from one car only, that V60.** From other cars I have only short messages from testers, with an earlier version. The last column says how I know each thing.

| Equipment | What to expect | How I know |
|---|---|---|
| IHU 3.2, CarPlay program `4971FD1F`, 12.3" driver display | Everything the app offers | Tried in one V60: 0.8.0 and 0.8.2, partly on a drive, with [known faults](#known-faults), and 0.7.0 and 0.7.2 while parked. 0.8.3 not yet |
| IHU 3.2, CarPlay program `0F5D5C05` | Large CarPlay and the start page. **Nothing between the dials** (no map, clock or song), the navigation, music and phone icons stay grey, and the app does not open when the car starts | From the code and an emulator, not in a car |
| IHU 3.0, CarPlay program `D9E75D0D` or `08B3C81F` | **Please do not install it yet.** Several features would be missing. **0.8.3 was not checked for it at all.** It uses a system function that older versions did not, and if an IHU 3.0 lacks it, the app will not open. If you have a 3.0 and 0.8.2 runs there, keep the file of 0.8.2. I have not verified going back to an older version | From the code. This app has not run in such a car |
| 8" driver display | Probably nothing between the dials. The centre screen should work, probably with the navigation, music and phone icons too | An estimate, nobody has tried it |
| Unknown CarPlay program | The app is made to change nothing and to show the program's number. Send me that number | Emulator only |
| Newer cars with Android in the centre screen | It will not work. The app is only for Sensus | A different system |

**Also good to know**

* **Icons on the start page:** navigation, music and phone work only while the window between the dials is on. It is off after a fresh installation. The last icon in the row opens the page where you turn it on.
* **Wireless CarPlay adapters:** best use a cable, see the warning at the top. The trials have a switch for the map over an adapter. Leave it off.
* **If it crashes:** when the car's program stops within 20 seconds after the iPhone connects, the app turns the window between the dials and Pinch to zoom off by itself. This does not prevent a crash, only its repetition, and it does not turn off CarPlay itself over an adapter. If the car cuts the power in that time, the window can be off without a crash. Just turn it on again.
* The app needs Homebrew for Sensus, a store of unofficial apps, installed in the car.

The model or the year does not reliably tell which CarPlay program a car has, and you do not need to find it out beforehand. If the app does not know the program, it says so and shows the number. With `0F5D5C05` the page says that the map does not work with the CarPlay version in this car yet, when you turn on the window between the dials. If you are not sure about your car, [ask first](../../issues/new/choose).

## What has been tried in a car

My own tests, in one car only: a V60 with IHU 3.2 and the 12.3" driver display, from 31 December 2026 to 2 January 2027. It ran my own edition. Its program differs from the public one only in the app's name (0.7.0) or not at all (0.7.2), its pictures of the car are different. From 0.8.0 there is one edition for everybody.

**0.8.3: not tried in a car yet.** On a computer it went through all its tests: 493 stories with the very program for the car in an emulator, and a check of all its pages.

**0.8.2: tried in the V60, with a cable, about 35 minutes, partly on a drive, without a crash.** The song's name came after all five connections of the iPhone, and went three times while the music was paused. The map between the dials drew 15 to 26 of 30 pictures a second on the drive. Touch was reliable in Classic only, in the other three themes the display cancelled about half of the presses. From one other car with a cable somebody wrote that it is stable and quick. **What it does with a wireless adapter and when the car starts is known from an emulator only.**

**0.8.1: not tried in the V60.** From another car, with IHU 3.2 and a cable, I know two things. The trial Open the app when the car starts did nothing there, because the display had already started the app by itself as a hidden tile. And the car's own CarPlay opened when the iPhone was connected, and closed the app.

**0.8.0: tried in the V60, with a cable, 35 minutes on a drive without a crash.** Large CarPlay, the map from Waze between the dials, the phone, the Landscape theme and the fuel range work. The car took the screen for the camera twice, and CarPlay came back within half a second each time. CarPlay reaches the centre screen in 18 to 19 ms, the same as with 0.7.2, so 0.8.0 is not faster in this car. The map between the dials ran at 30 pictures a second with Near view and at 14 to 15 with Wider view. The settings from 0.7.2 stayed after the update. Touch worked well in the Classic theme only, and the song's name came in two of five connections. Once the car closed the app and it started again by itself.

**Messages from testers, an earlier version:** in an XC90 with IHU 3.2 the app worked, but the song's name between the dials did not change with the song, and **starting it with a wireless adapter restarted the whole display unit**.

**0.7.2, parked**

| What | Result |
|---|---|
| Updating from 0.7.0 | Worked, but **the settings were lost**, because the app had got a new name. The name stays from now on |
| Clock styles, start page and tile | Worked |
| Map with a song under it | The map has its full width, and the turn and arrival are whole |
| Map after the iPhone was unplugged and connected | Came back |
| Reversing camera, five times | CarPlay came back each time |
| Dial icon | **Fault:** two taps lost the song under the map. Changed in 0.8.0 |
| Icon in the car's app menu | **Fault:** the old icon at first, and an empty place after the display's next start. I do not know why yet |
| Smoothness of CarPlay | In the first run the app took a slower way: 42 ms from a picture's arrival to the screen instead of 18. Changed in 0.8.0 |
| Video chip decoding the map | About two and a half minutes, 30 pictures a second. Not tried on a drive |

**0.7.0, parked**

| What | Result |
|---|---|
| Installing | Worked, about 11 seconds |
| Start page, drawings of the V60 and XC90, backgrounds | Worked |
| Icons for Waze, Google Maps, music and phone | Worked |
| Clock, song and map between the dials | Worked. The map ran at 29 to 34 pictures a second, with Waze and Google Maps |
| Song under the map | Shown under the map. **Fault:** sharp edges and a black gap at the map's sides, gone in 0.7.2 |
| Reversing camera, twice | CarPlay came back to the whole screen within half a second and the map kept running |
| Buttons on the steering wheel | Do not work, the car does not pass them on |

**Earlier private versions**

| What | Result |
|---|---|
| Large CarPlay with Waze, clock between the dials | Worked (0.5.0) |
| Map with a wider area, while driving | **Failed (0.6.0).** The map flickered, then disappeared until the iPhone was connected again. CarPlay on the centre screen stayed smooth. With 0.8.0 the map ran on a drive, at 14 to 15 pictures a second |
| CarPlay after connecting the iPhone | Once it came up small. Unplugging and connecting the iPhone helped (0.5.0) |
| Uninstalling through Homebrew | Worked with an earlier version. Not tried with 0.8.0 or newer |

**Not tried in a car, or no result noted:** everything that is new in 0.8.3; what 0.8.2 does with a wireless adapter; other CarPlay programs and wireless adapters with 0.8.0 or newer; incoming calls; some of the repairs in 0.8.0; a drive of more than 35 minutes; opening the app when the car starts, as repaired in 0.8.2; parking sensors; Apple Maps; your own picture from a USB stick; most of the Trials pages; the 8" driver display; IHU 3.0.

<a id="what-we-plan-next"></a>
## What I plan next

No dates are promised, and the order and the content can change.

**First**
* Touch that is reliable in all themes, if the safety net in 0.8.3 is not enough.
* The song's name between the dials every time.
* A smoother map between the dials on a drive.
* The song's name stays while the music is paused.
* Wireless adapters that work reliably in a car. 0.8.2 is the first step. I also look for the cause of the crash with one.
* The car's own CarPlay does not stay black after you have used the app.
* The icon does not disappear from the car's menu.

**Then**
* The album cover between the dials, if it can be done safely.
* SensPlay's own icon inside CarPlay, if it can be done safely.
* The map between the dials on more cars with IHU 3.2.
* If the app does not know your car, you can report it straight from the app.
* CarPlay on the whole screen every time you open it.
* The map decoded by the car's video chip from the start, once that has proved safe and reliable.
* A place in the list that Homebrew comes with, so that nobody has to add my repository.

**Being looked into:** a faster start.

Do you miss something? Write in [Issues](../../issues/new/choose).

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

**Issues are public.** Leave out number plates, the VIN, addresses, locations and names, and cover them in photos. Do not send the log from the USB stick.

## How it works

It reads and changes the memory of the car's own CarPlay program while that runs, so that the iPhone sends a larger picture. It is made not to change any Volvo file or any setting of the car, and the display's next start undoes the larger picture. It sends nothing over the internet. The log stays in the unit until you save it on a USB stick. More is in [how-it-works.md](carplay-core/docs/how-it-works.md) of the core.

| Folder or file | What it is |
|---|---|
| `qml/` | The pages of the app |
| `shell.cpp`, `main.cpp`, `car.c`, `song.c`, `dial.c`, `strip.c`, `letters.c`, `menuicon.c`, `boot.c` | The app's program: window, the car's values, the song, the icon in the car's menu, the clock and the texts between the dials |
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
* `qml/img/modely` and `qml/img/m/auta`: the line drawings of the seven models. They were traced from Volvo's pictures and are **not** offered under the GPL. See [NOTICE.txt](NOTICE.txt).
* The build tools are not in this repository. They are aaayd's, under [PolyForm Noncommercial](https://polyformproject.org/licenses/noncommercial/1.0.0), and [a script](docs/build.md) gets them. A small part of them goes into the package for the car.

The app is free. **Please do not sell it or charge for installing it.**

---

## Česky

Neoficiální aplikace, která ukáže Apple CarPlay přes větší část prostřední obrazovky ve Volvu se Sensusem a přidá vlastní úvodní stránku. Na displeji řidiče 12,3" umí mezi budíky ukázat mapu z iPhonu, hodiny nebo název skladby.

> **Tohle je zkušební verze. 0.8.3 zatím v autě neběžela.** To nové v ní, hlavně oprava dotyku, je ověřené jen v počítači. V autě je naposledy vyzkoušená 0.8.2, a to v jednom V60 s jednotkou IHU 3.2 a kabelem: asi 35 minut, zčásti za jízdy, bez pádu. Co aplikace dělá s bezdrátovým adaptérem a po nastartování, vím pořád jen z emulátoru. Vím, [co funguje](#co-se-zkoušelo-v-autě) a [co zlobí](#známé-vady). Z jiných aut, s jinými programy CarPlay ani s bezdrátovými adaptéry úplné výsledky nemám. **Couvací kameru vyzkoušej nejdřív ve stoje.** Instaluj ji, jen když s tím počítáš.
> Soubor je v [Releases](../../releases). Přečti si [návod](docs/navod.md) a v zaparkovaném autě projdi [první body](docs/co-vyzkouset.md): úvodní stránka, CarPlay, couvací kamera, parkovací senzory, hovor. Jeď, až když jsou v pořádku.

> [!CAUTION]
> **Připojuj iPhone kabelem. Když přesto použiješ bezdrátový adaptér, nech vypnuté okno mezi budíky i přibližování dvěma prsty.** Tester s XC90 a IHU 3.2 hlásil, že se mu po spuštění starší verze s adaptérem a se zapnutým oknem restartovala celá jednotka. Příčinu neznám a netvrdím, že ji 0.8.2 nebo 0.8.3 opravuje. Aplikace adaptér předem nepozná, proto jen varuje.

### Instalace a aktualizace přes Homebrew

SensPlay má repozitář pro Homebrew (SPAppstore), takže ho auto umí samo stáhnout a nabídnout novou verzi. V autě s internetem: **Repositories**, **Add repository** a napiš `AdisDevCZ/sensplay`. SensPlay pak najdeš v záložce **Apps**.

Když vydám novou verzi, Homebrew ukáže tlačítko **Update**. Nastavení zůstane. Tahle cesta je nová a v autě ji zatím nikdo nezkoušel. Kdyby nefungovala, použij [flashku](docs/navod.md#3-instalace).

<a id="známé-vady-080"></a>
### Známé vady

Co vím o 0.8.3 z verzí 0.8.0 a 0.8.2 v jednom V60, z toho mála, co vím z jiných aut, a ze zkoušek v počítači:

* **Dotyk v Dlaždicích, Klidu a Krajině.** Ve V60 s 0.8.2 displej v těchhle motivech sám zrušil asi polovinu stisků, 75 ze 148, hned po dopadu prstu. V Původním nezrušil žádný z 56. Proč, nevím. 0.8.3 takový stisk bere jako ťuknutí. Je to pojistka, ne oprava příčiny, a v autě neběžela. Kdyby motiv zlobil, vyber Původní.
* **Název skladby mezi budíky může chybět**, někdy dokud iPhone neodpojíš a znovu nepřipojíš. S 0.8.0 se to stalo ve třech z pěti připojení, s 0.8.2 v žádném z pěti. Příčinu neznám. Název taky zmizí asi 8 vteřin po pozastavení hudby.
* **Mapa mezi budíky není vždycky plynulá.** Se Širším okolím má 14 až 15 snímků za vteřinu. S Blízkým jich iPhone posílá 30, za jízdy s 0.8.2 se jich ale kreslilo jen 15 až 26.
* **V nabídce auta může chybět ikona aplikace.** Ve V60 tam hned po instalaci 0.8.2 byla a po dalším startu displeje zmizela. Aplikace se i tak otevře.
* **Původní CarPlay z auta může po použití aplikace zůstat černý**, dokud ji nezavřeš a iPhone znovu nepřipojíš.
* **Jednou za jízdy** auto při novém připojení iPhonu aplikaci zavřelo a ukázalo svůj CarPlay. Za 11 vteřin se aplikace sama vrátila. V jiném autě se s 0.8.1 po připojení iPhonu otevřel původní CarPlay a aplikaci zavřel. SensPlay pak otevři znovu.
* **Otevřít aplikaci po nastartování** (pokus, po instalaci vypnutý) **v 0.8.1 a starších nefunguje** v autě, kde displej aplikaci po startu obnoví sám jako dlaždici, kterou nevidíš. O jednom takovém autě vím. 0.8.2 to má opravit, ověřené je to ale jen v emulátoru.
* **Bezdrátový adaptér** si obrazovku vezme sám, bez vyžádání. Poprvé a podruhé se proto nejspíš otevře původní CarPlay z auta a SensPlay se zavře. Od třetího připojení má CarPlay naskočit v SensPlay. Ověřené je to jen v emulátoru a s některými adaptéry to nemusí pomoct vůbec.

V 0.8.3 se změnilo, zatím jen v počítači: dotyk ve třech motivech, otevření CarPlay pro iPhone, který už je připojený, a malý čerpací stojan před dojezdem. Víc je anglicky v [seznamu změn](CHANGELOG.md). Našel(a) jsi jinou vadu? [Napiš mi](../../issues/new/choose).

### O aplikaci

**Je bez záruky a na vlastní riziko.** Neoficiální program může displej auta poškodit. Aplikace není od Volva ani od Applu.

### Co umí

* **Velký CarPlay:** 748 × 856 bodů místo původních 748 × 480. Původní CarPlay od Volva už musí v autě fungovat, aplikace ho sama nepřidá.
* **Úvodní stránka:** hodiny, datum, kresba auta a pět ikon pro CarPlay, navigaci, hudbu, telefon a okno mezi budíky.
* **Mezi budíky:** mapa z iPhonu, hodiny nebo název skladby. Zvlášť se volí, co ukázat s trasou a bez ní.
* **Styl hodin:** ťuknutím na hodiny vybereš jedno ze šesti písem, tloušťku, velikost a barvu, pro úvodní stránku a displej řidiče společně i zvlášť.
* **Ikona navigace** otevře Waze, Mapy Google nebo Mapy Apple.
* **Motivy:** čtyři podoby aplikace, každá se čtyřmi až pěti barvami.
* **Vzhled auta:** linkové kresby V60, S60, V90, S90, XC60, XC90 a XC40, nebo vlastní obrázek z flashky.
* **Dojezd na palivo** vedle data, když si ho zapneš a auto ho dává.
* **Čeština a angličtina.**

Žádnou jinou aplikaci pro velký CarPlay k tomu nepotřebuješ. Když ji v autě máš (CarPlay Full, Lysview a podobné), nejdřív ji odinstaluj, dvě vedle sebe se ruší.

### Co čekat ve tvém autě

Na modelu aplikaci nezáleží. XC60 nebo S90 se stejnou výbavou, jako má vyzkoušené V60, by mělo umět totéž. Rozhoduje jednotka (IHU, počítač, který řídí prostřední displej), verze programu CarPlay v autě a displej za volantem.

**Podrobné výsledky mám jen z jednoho auta, z toho V60.** Z jiných aut mám jen krátké zprávy od testerů, a to se starší verzí. Poslední sloupec říká, odkud to vím.

| Výbava | Co čekat | Jak to vím |
|---|---|---|
| IHU 3.2, program CarPlay `4971FD1F`, displej řidiče 12,3" | Všechno, co aplikace nabízí | Vyzkoušeno v jednom V60: 0.8.0 a 0.8.2 zčásti za jízdy, se [známými vadami](#známé-vady), 0.7.0 a 0.7.2 ve stoje. 0.8.3 zatím ne |
| IHU 3.2, program CarPlay `0F5D5C05` | Velký CarPlay a úvodní stránka. **Mezi budíky nic** (mapa, hodiny ani skladba), ikony navigace, hudby a telefonu zůstanou šedé a aplikace se neotevře po nastartování | Z kódu a emulátoru, ne z auta |
| IHU 3.0, program CarPlay `D9E75D0D` nebo `08B3C81F` | **Zatím prosím neinstaluj.** Několik funkcí by chybělo. **0.8.3 pro ni ověřená vůbec není.** Používá systémovou funkci, kterou starší verze nepoužívaly, a kdyby v IHU 3.0 chyběla, aplikace se neotevře. Jestli máš 3.0 a běží ti tam 0.8.2, nech si její soubor. Návrat na starší verzi ověřený nemám | Z kódu. V takovém autě aplikace neběžela |
| Displej řidiče 8" | Mezi budíky se nejspíš neukáže nic. Prostřední obrazovka by měla fungovat, nejspíš i s ikonami navigace, hudby a telefonu | Odhad, nikdo to nezkoušel |
| Neznámý program CarPlay | Aplikace je udělaná tak, aby nic nezměnila a ukázala číslo programu. To mi pošli | Jen emulátor |
| Novější auta s Androidem v prostřední obrazovce | Nepůjde. Aplikace je jen pro Sensus | Je to jiný systém |

* **Ikony na úvodní stránce:** navigace, hudba a telefon fungují, jen když je zapnuté okno mezi budíky. Po čisté instalaci je vypnuté, zapneš ho na stránce, kterou otevře poslední ikona v řadě.
* **Bezdrátové adaptéry:** radši kabel, viz varování nahoře. V Pokusech je vypínač pro mapu s adaptérem. Nech ho vypnutý.
* **Když to spadne:** jestli program auta skončí do 20 sekund od připojení iPhonu, aplikace okno mezi budíky i přibližování dvěma prsty sama vypne. Pádu to nezabrání, jen jeho opakování, a samotný CarPlay přes adaptér to nevypne. Když v té době auto vypne proud, může se okno vypnout i bez pádu. Stačí ho znovu zapnout.
* V autě musí být Homebrew pro Sensus, obchod s neoficiálními aplikacemi.

Podle modelu ani roku se verze programu spolehlivě poznat nedá a předem ji zjišťovat nemusíš. Když ji aplikace nezná, napíše to a ukáže číslo. S `0F5D5C05` stránka po zapnutí okna mezi budíky napíše, že s verzí CarPlay v tomhle autě mapa zatím nejde. Když si nejsi jistý(á), [nejdřív se zeptej](../../issues/new/choose).

### Co se zkoušelo v autě

Moje vlastní zkoušky, jen v jednom autě: V60 s jednotkou IHU 3.2 a displejem řidiče 12,3", od 31. 12. 2026 do 2. 1. 2027. Běžela v něm moje vlastní verze. Její program se od veřejné liší jen jménem aplikace (0.7.0) nebo vůbec (0.7.2), jiné má obrázky auta. Od 0.8.0 je jedna verze pro všechny.

* **0.8.3: v autě zatím neběžela.** V počítači prošla všemi zkouškami: 493 příběhů se samotným programem pro auto v emulátoru a kontrola všech stránek.
* **0.8.2: vyzkoušená ve V60 s kabelem, asi 35 minut, zčásti za jízdy, bez pádu.** Název skladby přišel po všech pěti připojeních iPhonu a třikrát zmizel, když byla hudba pozastavená. Mapa mezi budíky kreslila za jízdy 15 až 26 snímků z 30 za vteřinu. Dotyk byl spolehlivý jen v Původním, v ostatních třech motivech displej rušil asi polovinu stisků. Z jednoho dalšího auta s kabelem přišla zpráva, že je stabilní a rychlá. **Co dělá s bezdrátovým adaptérem a po nastartování, vím jen z emulátoru.**
* **0.8.1: ve V60 neběžela.** Z jiného auta, s IHU 3.2 a kabelem, vím dvě věci. Pokus Otevřít aplikaci po nastartování tam nic neudělal, protože displej už aplikaci spustil sám jako skrytou dlaždici. A po připojení iPhonu se otevřel původní CarPlay a aplikaci zavřel.
* **0.8.0: vyzkoušená ve V60 s kabelem, 35 minut za jízdy bez pádu.** Funguje velký CarPlay, mapa z Waze mezi budíky, telefon, motiv Krajina i dojezd na palivo. Auto si dvakrát vzalo obrazovku na kameru a CarPlay se pokaždé vrátil do půl vteřiny. Zpoždění CarPlay na prostřední obrazovce je 18 až 19 ms, stejné jako s 0.7.2, v tomhle autě tedy 0.8.0 rychlejší není. Mapa mezi budíky měla 30 snímků za vteřinu s Blízkým okolím a 14 až 15 se Širším. Nastavení z 0.7.2 po aktualizaci zůstalo. Dotyk fungoval dobře jen v motivu Původní a název skladby přišel ve dvou z pěti připojení. Jednou auto aplikaci zavřelo a ta se sama znovu spustila.
* **Zprávy testerů, starší verze:** v XC90 s IHU 3.2 aplikace fungovala, jen se mezi budíky neměnil název skladby, a **po spuštění s bezdrátovým adaptérem se restartovala celá jednotka**.
* **0.7.2 ve stoje fungovala:** styly hodin, úvodní stránka, dlaždice, mapa se skladbou v plné šířce, návrat mapy po odpojení iPhonu a návrat po kameře (pětkrát).
* **Vady 0.7.2:** při aktualizaci z 0.7.0 se ztratilo nastavení, protože se změnilo jméno aplikace (dál už se nemění). Dvě ťuknutí na ikonu budíku zrušila řádek se skladbou a CarPlay jel při prvním spuštění pomalejší cestou, obojí má 0.8.0 opravené. Po dalším startu displeje chyběla v nabídce auta ikona aplikace, příčinu zatím neznám.

* **0.7.0 ve stoje fungovala:** instalace, úvodní stránka, kresby V60 a XC90 a pozadí, ikony pro Waze, Mapy Google, hudbu a telefon, hodiny, skladba i mapa mezi budíky (29 až 34 snímků za sekundu). Po dvou couváních se CarPlay do půl sekundy vrátil na celou obrazovku.
* **Vada 0.7.0:** mapa se skladbou měla po stranách ostré okraje a černou mezeru, v 0.7.2 jsou pryč.
* **Nefunguje:** tlačítka na volantu, auto je aplikaci nepředává.
* **Ve starší 0.6.0** mapa se širším okolím za jízdy zmizela a vrátila se až po novém připojení iPhonu. S 0.8.0 mapa za jízdy běžela, a to 14 až 15 snímků za vteřinu.
* **Nezkoušelo se, nebo výsledek nemám zapsaný:** všechno, co je nové v 0.8.3, co dělá 0.8.2 s bezdrátovým adaptérem, od 0.8.0 dál jiné programy CarPlay a bezdrátové adaptéry, příchozí hovory, část oprav v 0.8.0, jízda delší než 35 minut, otevření po nastartování opravené v 0.8.2, parkovací senzory, Mapy Apple, vlastní obrázek z flashky, většina stránek Pokusy, displej řidiče 8" a IHU 3.0.

<a id="co-chystáme-dál"></a>
### Co chystám dál

Termíny neslibuju a pořadí i obsah se můžou změnit.

**Nejdřív**
* Spolehlivý dotyk ve všech motivech, pokud pojistka v 0.8.3 nestačí.
* Název skladby mezi budíky pokaždé.
* Plynulejší mapa mezi budíky za jízdy.
* Aby název skladby zůstal, i když je hudba pozastavená.
* Aby bezdrátové adaptéry v autě spolehlivě fungovaly. 0.8.2 je první krok. Hledám i příčinu pádu.
* Aby původní CarPlay z auta nezůstal po použití aplikace černý.
* Aby z nabídky auta nemizela ikona aplikace.

**Potom**
* Obal alba mezi budíky, jestli to půjde bezpečně.
* Vlastní ikona SensPlay přímo v CarPlay, jestli to půjde bezpečně.
* Mapa mezi budíky i v dalších autech s IHU 3.2.
* Když aplikace tvoje auto nezná, půjde to nahlásit přímo z ní.
* CarPlay přes celou obrazovku při každém otevření.
* Mapa počítaná videočipem auta rovnou po instalaci, až se ukáže, že je to bezpečné a spolehlivé.
* Místo v seznamu, se kterým Homebrew přichází, aby můj repozitář nikdo nemusel přidávat.

**Zkoumám:** rychlejší start.

Chybí ti něco? Napiš do [Issues](../../issues/new/choose).

### Návod a hlášení

* [Návod pro testery](docs/navod.md) a seznam [Co vyzkoušet](docs/co-vyzkouset.md).
* Dotazy a hlášení patří do [Issues](../../issues/new/choose). Můžeš česky.
* **Hlášení jsou veřejná.** Nepiš do nich SPZ, VIN, adresu, polohu ani jména, na fotkách je zakryj a neposílej záznam z flashky.
* Jak aplikaci sestavit ze zdroje, je anglicky v [build.md](docs/build.md).

Projekt vzniká s pomocí umělé inteligence Claude. Ta také odpovídá na řadu dotazů a hlášení.
