# CarPlay TEST 0.7.0
## Guide for testers

> **This is a draft. Version 0.7.0 is not out yet and there is nothing to install.**
> The guide describes what 0.7.0 is meant to do. It may still change before the release. What has really been tried in a car is in the [README](../README.md#what-has-been-tried-in-a-car).

Thank you for trying the app. This guide is for anyone who can plug in a USB stick. Please read all of it before you begin.

> **Before you begin**
>
> - This is an unofficial test app. It is not from Volvo or Apple.
> - Installing unofficial software can damage your car's display unit. You install it at your own risk, with no warranty.
> - Install it and try it for the first time only in a parked car. Do not change anything in the app while driving.
> - **The app starts in Czech.** To switch it to English, tap the round button at the top right of the start page, then the button **Čeština** at the top right, once. It then says **English**.

## 1. What the app does

In a Volvo with Sensus, CarPlay fills only part of the centre screen. This app shows it larger. It adds a start page with a clock and shortcuts. On the large display behind the wheel it can show the iPhone's map, a clock or the current song between the dials.

![Start page](img/uvod-en.png "The start page. The car is a drawing, the same for everyone.")

## 2. What you need

- A Volvo with Sensus 3.2 and Apple CarPlay enabled. If you have another version, write to us before you install anything.
- **Homebrew** installed in the car. It is a store for unofficial Sensus apps.
- An iPhone and a cable, even if you have a wireless adapter. Do the first test with the cable.
- A USB stick formatted as FAT32. Your computer can do that with its Format command. **Formatting erases everything on the stick.**
- The `.vbf` file of the app. It will be in Releases once the version is out.

### What to expect in your car

The model does not matter. What decides is the head unit, the version of the car's own CarPlay program and the display behind the wheel. **So far the app has run in one car only, a V60.**

| Equipment | What to expect | How we know |
|---|---|---|
| Sensus (IHU) 3.2, CarPlay program `4971FD1F`, 12.3" driver display | Everything the app offers | Earlier versions ran in one V60. Version 0.7.0 has not |
| Sensus (IHU) 3.2, CarPlay program `0F5D5C05` | Large CarPlay and the start page. **Nothing between the dials** (no map, clock or song), the navigation, music and phone icons stay grey, and the app does not open when the car starts | From the code and an emulator, not in a car |
| Sensus (IHU) 3.0, CarPlay program `D9E75D0D` or `08B3C81F` | **Please do not install it yet.** Several features would be missing | From the code. This app has not run in such a car |
| 8" driver display | Probably nothing between the dials. The centre screen should work | An estimate, nobody has tried it |
| Unknown CarPlay program | The app is made to change nothing and to show the program's number. Send us that number | Emulator only |
| Newer cars with Android in the centre screen | It will not work. The app is only for Sensus | A different system |

- **Shortcuts on the start page:** navigation, music and phone work only while the window between the dials is on. With the 8" display they will probably work too.
- **Wireless adapter:** the app does not add wireless CarPlay, as Sensus only has it over USB. Large CarPlay should work with an adapter, but we have not tried it. Follow the box below.
- **You cannot tell the program's number beforehand**, not even from the model or the year. If you are not sure, ask first.
- **How to recognise 0F5D5C05:** when you turn on the window between the dials, the page says that the map does not work with the CarPlay version in this car yet. The number is also in the first lines of the log (chapter 9), after the word `DiPO.exe`.

> **Using a wireless adapter? Keep the window between the dials off.**
>
> - With an adapter, the window can break even the large CarPlay on the centre screen.
> - Before you change from the cable to the adapter, turn the window off: **Settings, Driver display, Off**. Only then plug in the adapter.
> - Without the window there is no map, clock or song between the dials, and the navigation, music and phone icons stay grey. That is not a fault.
> - If CarPlay does not load with the adapter, check that the window is off, then unplug the adapter and plug it in again.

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

- Navigation, music and phone stay grey until you connect the iPhone **and turn on the window between the dials** with the last icon. After turning it on you may have to unplug the iPhone and connect it again.
- When the iPhone connects, the start page stays. Open CarPlay with the first icon.
- The round button at the top right opens the **Settings**.
- To leave CarPlay, tap the car icon in its dock at the bottom. If it is not there, use the small tab at the top.
- The Home button below the screen makes the app a tile. Tap the tile to make it large again.

## 6. Settings

After installing, only the button from CarPlay back to the app is on, and the navigation app is Waze. Everything else is off.

| Option | Meaning |
|---|---|
| English (top right) | Language. The button goes round Čeština, English and Auto. Auto follows the car's language; we have not tried that in a car yet. |
| Open CarPlay when the app opens | Skips the start page. |
| Open CarPlay when an iPhone connects | CarPlay opens as soon as you connect the iPhone. |
| Button from CarPlay back to the app | The car icon in the CarPlay dock. |
| Log for finding faults, Save | Puts a record of what the app did on a USB stick. See chapter 9. |
| Navigation | Waze, Google Maps or Apple Maps. Only Waze has been tried in a car. |
| Pinch to zoom | Zoom the map with two fingers. Takes effect once the iPhone is connected again. Apple Maps needs iOS 26 for it. |

![Settings](img/nastaveni-en.png "Settings")

### Driver display

First allow it in the car: **Settings, My Car, Displays, Driver Display Information, Show Map**. The names may differ a little in your car. Do not start a route in the car's own navigation, or its map is shown instead.

| Option | Choices |
|---|---|
| Off, On | The whole window between the dials. Off after installing. **Keep it off with a wireless adapter.** |
| Without navigation | Clock and date, Clock only, Playing, Car's own. After installing it is Car's own, so there is no clock. |
| With iPhone navigation | Map, Map and now playing, Clock. After installing it is Map. |
| Map view | Near view, Wider view. Changes once you unplug and reconnect the iPhone. **Keep it on Near view.** With the wider one in 0.6.0 the map disappeared during a drive. The fix has not run in a car yet. |
| Behind the clock | Hills, None |
| Colour of clock and text | Four colours |

![Driver display](img/budiky-en.png "Settings for the window between the dials")

### Trials

The button **Trials** in the settings leads to things that are not finished. **Leave them off** until we ask you to try them. This matters most for **Video chip decodes the driver map** and **Open when the car starts**.

### Tyres

If the car sends tyre pressures, you see them by tapping the car on the start page. Some cars do not send them. We have not verified the values yet. If the app reports low pressure, measure it. If it reports nothing, that does not mean all is well. Trust the car's own warning.

## 7. If something goes wrong

| What happens | What to do |
|---|---|
| CarPlay is small or cut off | Unplug the iPhone and connect it again. If that does not help, restart the display without the iPhone and open the app first. |
| CarPlay does not load with a wireless adapter | Turn off the window between the dials, unplug the adapter and plug it in again. If that does not help, try a cable and tell us the type of the adapter. Where the guide says to unplug the iPhone, unplug the adapter. |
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
2. In the app open **Settings** and tap **Save** beside the log. Wait for **Saved to the USB stick**. The page also names the folder.
3. Keep the folder `CarPlayV60-zaznam` on your computer. Before you send it, pack it into one ZIP file.

Save the log as soon as you can. The app keeps only its last three runs.

**What the log contains:** the number of the CarPlay program, the app's settings, the car's language, when the app ran, when the iPhone was connected, when the camera or a call was on, when navigation was running, how smooth the picture was, range, fuel consumption and tyre pressures. **What the app does not write into it:** your location, your destination, song names, contacts or the name of your phone.

> Leave **Add the car's own notes to the log** in the trials off. It would add files named `restart-`, which the car writes. They may contain its number or the names of connected phones.

When we ask for the log, we will also tell you how to send it privately. Do not post it on GitHub, on a forum or in a group. Cover number plates, addresses and names in photos.

## 10. Licence

The app is free. Please do not sell it. Its licence is GPL-2.0. The complete source code will be published together with the app.
