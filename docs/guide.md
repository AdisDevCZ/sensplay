# CarPlay TEST 0.7.0
## Guide for testers

> **This is a draft. Version 0.7.0 is not out yet and there is nothing to install.**
> The guide describes what 0.7.0 is meant to do. Names, order and behaviour will be checked against the finished version, and pictures added. What has really been tried in a car is in the [README](../README.md#what-has-been-tried-in-a-car).

Thank you for trying the app. This guide is for anyone who can plug in a USB stick. Please read all of it before you begin.

> **Before you begin**
>
> - This is an unofficial test app. It is not from Volvo or Apple.
> - Installing unofficial software can damage your car's display unit. You install it at your own risk, with no warranty.
> - Install it and try it for the first time only in a parked car. Do not change anything in the app while driving.
> - The app is in Czech. English is planned for 0.7.0. This guide gives each Czech name with its meaning.

## 1. What the app does

In a Volvo with Sensus, CarPlay fills only part of the centre screen. This app shows it larger. It adds a start page with a clock and shortcuts. On the large display behind the wheel it can show the iPhone's map, a clock or the current song between the dials.

## 2. What you need

- A Volvo with Sensus 3.2 and Apple CarPlay enabled. If you have another version, write to us before you install anything.
- **Homebrew** installed in the car. It is a store for unofficial Sensus apps.
- An iPhone and a cable.
- A USB stick formatted as FAT32. Your computer can do that with its Format command. **Formatting erases everything on the stick.**
- The `.vbf` file of the app. It will be in Releases once the version is out.

> **The display behind the wheel comes in two sizes.** We have tried the app between the dials only on the large one, 12.3". On the smaller 8" one probably nothing will appear there. The centre screen is not affected.

## 3. Installing

1. If the car already has another app for large CarPlay (CarPlay Full, Lysview or similar), uninstall it. Two of them get in each other's way.
2. Make a folder on the stick, for example `carplay`, and copy the `.vbf` file into it. It has to be in a folder, or the car may offer it as an update of its own. Decline such an offer.
3. Unplug the iPhone from the car. If you are updating the app, close it.
4. Plug in the stick and open **Homebrew** on the display.
5. Tap **Repositories**, then **Install from USB**. Open the folder and choose the file.
6. Wait until Homebrew says it is done. Take the stick out.

The app is among your other apps as **CarPlay TEST**.

## 4. First start

1. Leave the iPhone unplugged.
2. Restart the display: hold the Home button below the screen until the screen goes dark and starts again. It can take half a minute.
3. Open **CarPlay TEST**. The start page appears.
4. Connect the iPhone with the cable.
5. Tap the first icon at the bottom. CarPlay opens in the large size.

If CarPlay is small, unplug the iPhone and connect it again.

## 5. The start page

There are five icons at the bottom:

| Icon | What it does |
|---|---|
| Phone with an arrow | Opens CarPlay. |
| Arrow | Opens navigation on the iPhone. |
| Note | Opens music. |
| Handset | Opens the phone. |
| Dial | Turns the window between the dials on and off. |

- Grey icons are waiting for the iPhone.
- The round button at the top right opens the settings (**Nastavení**).
- To leave CarPlay, tap the car icon in its dock at the bottom. If it is not there, use the small tab at the top.
- The Home button below the screen makes the app a tile. Tap the tile to make it large again.

## 6. Settings (Nastavení)

| Option in the app | Meaning |
|---|---|
| Po otevření aplikace rovnou CarPlay | Go straight to CarPlay when the app opens. |
| Po připojení iPhonu rovnou CarPlay | Go straight to CarPlay when the iPhone is connected. |
| Tlačítko z CarPlay zpět do aplikace | The car icon in the CarPlay dock, which leads back to the app. |
| Navigace | Which navigation app the arrow icon opens. |
| Záznam pro hledání chyb, Uložit | Log for finding faults, Save. Puts a record of what the app did on a USB stick. See chapter 9. |
| Přibližování dvěma prsty | Zoom the map with two fingers. Takes effect once the iPhone is connected again. Apple Maps needs iOS 26 for it. |

### Between the dials (Mezi budíky)

First allow it in the car: **Settings, My Car, Displays, Driver Display Information, Show Map**. The names may differ a little in your car. Do not start a route in the car's own navigation, or its map is shown instead.

| Option in the app | Choices |
|---|---|
| Když nejedeš podle navigace (without a route) | Hodiny a datum: clock and date. Jen hodiny: clock only. Co hraje: current song. Původní: the car's own view. |
| Když jedeš podle navigace v iPhonu (with a route on the iPhone) | Mapa: map. Mapa a co hraje: map and song. Hodiny: clock. |
| Záběr mapy (map area) | Blízké okolí: close. Širší okolí: wider. Changes once you unplug and reconnect the iPhone. **Keep it on close.** With the wider area in 0.6.0 the map disappeared during a drive. The fix has not been tried in a car. |
| Pozadí za hodinami (behind the clock) | Hory: mountains. Žádné: nothing. |
| Barva hodin a textu (colour of clock and text) | Four colours |

### Experiments (Zkoušky)

These are not finished. **Leave them off** until we ask you to try them. This matters most for **Otevřít po nastartování auta** (open when the car starts).

### Tyres (Pneumatiky)

Some cars send tyre pressures, others do not. We have not verified the values yet. If the app reports low pressure, measure it. If it reports nothing, that does not mean all is well. Trust the car's own warning.

## 7. If something goes wrong

| What happens | What to do |
|---|---|
| CarPlay is small or cut off | Unplug the iPhone and connect it again. If that does not help, restart the display without the iPhone and open the app first. |
| The picture is frozen or black | Unplug the iPhone. If that does not help, restart the display: hold the Home button below the screen until it goes dark. |
| The reversing camera did not appear, or froze | Stop using the app and uninstall it. Write to us. |
| The map between the dials is gone | Unplug the iPhone and connect it again. If it keeps going away, turn the window between the dials off. |
| The app says it cannot work with this car's CarPlay version | It has changed nothing in the car. Take a photo of the number it shows, send it to us and uninstall the app. |
| Homebrew does not see the file | Check that the stick is FAT32 and that the file still has its full original name, ending in `.vbf`. |
| The display keeps restarting | Unplug the iPhone and the stick, and write to us. Do not install anything else. |

Do none of this while driving. Stop in a safe place first.

## 8. Uninstalling

1. Unplug the iPhone and close the app.
2. Open **Homebrew**, tap **Apps**, then **Manage**.
3. Find **CarPlay TEST** and uninstall it.
4. Restart the display without the iPhone. Then connect the iPhone. The car's original CarPlay is back.

The app is made not to change any of the car's files or settings. The larger picture is only in memory, and a restart undoes it.

## 9. Telling us how it went

Go through the list **[What to try](what-to-try.md)**. Then fill in the short report on GitHub: **[Issues](../../../issues/new/choose)**. If you have no GitHub account, copy the text from [REPORT.txt](REPORT.txt), fill it in and send it as a message to the person who gave you the app. Add a photo if there is something to see. The time when it happened helps the most.

> **Everyone can see a report on GitHub.** Do not put number plates, the VIN, addresses, locations, names or the log from the USB stick in it. Just say that you have the log.

**When to save the log:** when something went wrong. **Send it only when we ask for it.**

1. Unplug the iPhone and plug in an empty USB stick.
2. In the app open **Nastavení** and tap **Uložit** (save) beside the log. Wait for **Uloženo na flashku** (saved).
3. Keep the folder `CarPlayV60-zaznam` on your computer. Before you send it, pack it into one ZIP file.

Save the log as soon as you can. The app keeps only its last three runs.

**What the log is meant to contain in 0.7.0** (we will check it on a real file before the release): when the app ran, when the iPhone was connected, when the camera or a call was on, how smooth the picture was, range, fuel consumption and tyre pressures. **What it is not meant to contain:** your location, song names, contacts or the name of your phone.

> If you see files in the folder that begin with `restart-`, delete them and do not send them. The car writes them, and they may contain its number or the names of connected phones.

When we ask for the log, we will also tell you how to send it privately. Do not post it on GitHub, on a forum or in a group. Cover number plates, addresses and names in photos.

## 10. Licence

The app is free. Please do not sell it. Its licence is GPL-2.0. The complete source code will be published together with the app.
