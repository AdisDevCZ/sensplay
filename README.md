# CarPlay TEST for Volvo Sensus

An unofficial app that shows Apple CarPlay in a large view on the centre screen of a Volvo with Sensus, with a start page of its own. On the 12.3" driver display it can also show the iPhone's map, a clock or the current song between the dials.

**[Česky níž](#česky)**

> [!IMPORTANT]
> **Nothing to install yet.** The first version for testers will be 0.7.0. It is still being made and has not run in any car. This repository holds only the descriptions for now. The source code and the installation file will come after 0.7.0 has been checked and tried in a car.

> [!CAUTION]
> Installing unofficial software can damage your car's display unit. There is no warranty and you use it entirely at your own risk.

Not affiliated with Volvo or Apple. No Volvo software, firmware or `.vbf` files are included, and none will be provided. CarPlay is a trademark of Apple Inc. Volvo and Sensus are trademarks of Volvo.

## Will it work in my car?

What decides is the version of the car's own CarPlay program, not the model.

| Head unit | CarPlay program | State |
|---|---|---|
| Sensus (IHU) 3.2 | `4971FD1F` | Earlier versions ran in one car, a V60 with the 12.3" driver display |
| Sensus (IHU) 3.2 | `0F5D5C05` | Tried in an emulator only. Nothing between the dials |
| Sensus (IHU) 3.0 | `D9E75D0D`, `08B3C81F` | This app has not run in such a car. Not for installing yet |
| Any other | | The app is made to change nothing and to show the program's number. Tried in an emulator only |

* The **8" driver display** is untested. Probably nothing will appear between the dials. The centre screen should not be affected.
* It will need Homebrew for Sensus, a store of unofficial apps, installed in the car, and an iPhone on a cable.
* No other app for large CarPlay may be installed beside it.

## What has been tried in a car

One car only: a V60 with Sensus 3.2 and the 12.3" driver display, with private versions 0.5.0 and 0.6.0, on 31 December 2026.

| What | Result |
|---|---|
| Start page and large CarPlay with Waze | Worked (0.5.0) |
| Shortcuts to Waze, music and phone | Worked (0.5.0) |
| Reversing camera | The screen came back to the app each time. After reversing twice in quick succession the app stayed a tile (0.5.0) |
| Clock between the dials | Worked (0.5.0) |
| iPhone's map between the dials, parked | Worked, also after the camera (0.5.0) |
| Map with a wider area, while driving | **Failed (0.6.0).** The map flickered, then disappeared until the iPhone was connected again. CarPlay on the centre screen stayed smooth |
| Current song under the map | Shown, but it covered part of the arrival line in Waze (0.6.0) |
| Buttons on the steering wheel | Did not work (0.6.0) |
| CarPlay after connecting the iPhone | Once it came up small. Unplugging and connecting the iPhone helped (0.5.0) |

**Not tried in a car, or no result noted:** everything new in 0.7.0, including the fixes for the problems above; opening the app when the car starts; phone calls; parking sensors; the 8" driver display; Sensus 3.0.

## What 0.7.0 is meant to bring

This is the plan. None of it is confirmed in a car yet.

* Fixes for the map while driving and for the song line under the map.
* Five icons at the bottom of the start page: CarPlay, navigation, music, phone and the window between the dials.
* A choice of what is shown between the dials, with and without a route.
* A choice of the navigation app: Waze, Google Maps or Apple Maps.
* Czech and English.

## Documents

All of them are drafts for 0.7.0.

| | English | Česky |
|---|---|---|
| Guide for testers | [guide.md](docs/guide.md) | [navod.md](docs/navod.md) |
| What to try | [what-to-try.md](docs/what-to-try.md) | [co-vyzkouset.md](docs/co-vyzkouset.md) |
| Report as plain text | [REPORT.txt](docs/REPORT.txt) | [HLASENI.txt](docs/HLASENI.txt) |

Changes are in the [changelog](CHANGELOG.md).

## Questions and reports

Use [Issues](../../issues/new/choose), in English or Czech. Once the test version is out, hearing that everything works helps too.

**Issues are meant to be public.** Leave out number plates, the VIN, addresses, locations and names, and do not attach the log from the USB stick.

## How it works

It reads and changes the memory of the car's own CarPlay program while that runs, so that the iPhone sends a larger picture. It is made not to change any Volvo file or any setting of the car, and a restart of the display undoes the larger picture. It sends nothing over the internet. The log stays in the unit until you save it on a USB stick.

## Where it comes from

A changed copy of [CarPlay Full](https://github.com/nis057489/Sensus_Fullscreen_Carplay) on [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core), with work by many others. [NOTICE.txt](NOTICE.txt) names them. Thank you.

This project is developed with the help of an AI, Claude. It also answers many of the issues here.

## Licence

GPL-2.0, see [LICENSE](LICENSE). Some parts of the coming source code have licences of their own: FFmpeg's decoder LGPL-2.1, the Figtree typeface OFL 1.1, and the build tools PolyForm Noncommercial. The app is free. **Please do not sell it or charge for installing it.**

---

## Česky

Neoficiální aplikace, která ukáže Apple CarPlay přes větší část prostřední obrazovky ve Volvu se Sensusem a přidá vlastní úvodní stránku. Na displeji řidiče 12,3" umí mezi budíky ukázat mapu z iPhonu, hodiny nebo co hraje.

**Zatím není co instalovat.** První verze pro testery bude 0.7.0. Ještě se na ní pracuje a v žádném autě neběžela. Zatím jsou tu jen popisy. Zdrojový kód a soubor k instalaci přibudou, až 0.7.0 projde kontrolou a zkouškou v autě.

**Bude to zkušební verze bez záruky a na vlastní riziko.** Neoficiální program může displej auta poškodit. Aplikace není od Volva ani od Applu.

### Co se zkoušelo v autě

Jen v jednom autě, V60 se Sensusem 3.2 a displejem řidiče 12,3", se soukromými verzemi 0.5.0 a 0.6.0 dne 31. 12. 2026.

* **Fungovalo:** úvodní stránka, velký CarPlay s Waze, zkratky na Waze, hudbu a telefon, hodiny mezi budíky, ve stoje i mapa mezi budíky. Po couvací kameře se obrazovka vždy vrátila aplikaci, po dvojím rychlém couvnutí ale zůstala jen v dlaždici.
* **Nefungovalo:** mapa se širším okolím za jízdy zmizela a vrátila se až po novém připojení iPhonu. Skladba pod mapou zakrývala část řádku s příjezdem ve Waze. Tlačítka na volantu nereagovala. Jednou se CarPlay po připojení ukázal malý, pomohlo iPhone odpojit a připojit.
* **Nezkoušelo se, nebo výsledek nemáme zapsaný:** všechno nové v 0.7.0 včetně oprav, otevření po nastartování, hovory, parkovací senzory, displej řidiče 8" a Sensus 3.0.

### Návod a hlášení

* [Návod pro testery](docs/navod.md) a seznam [Co vyzkoušet](docs/co-vyzkouset.md). Obojí je zatím návrh pro 0.7.0.
* Dotazy a hlášení patří do [Issues](../../issues/new/choose). Můžeš česky.
* **Hlášení mají být veřejná.** Nepiš do nich SPZ, VIN, adresu, polohu ani jména a nepřikládej záznam z flashky.

Projekt vzniká s pomocí umělé inteligence Claude. Ta také odpovídá na řadu dotazů a hlášení.
