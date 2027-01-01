# SensPlay 0.7.2
## Guide for testers

> **Version 0.7.2 has not run in any car yet**
>
> - It has passed tests on a computer only. The version before it, 0.7.0, had a short trial in one V60 with IHU 3.2 (the IHU is the computer behind the centre screen) and the 12.3" driver display on 31 December 2026, only parked. Nobody has tried a longer drive with either.
> - The app was called CarPlay TEST until 0.7.0.
> - **Try it for the first time only in a parked car.** Do not install it right before a trip on which you need the display.
> - **Do not turn on Video chip decodes the driver map** (in the trials) or **Wider view** of the map. They are the riskiest parts.
> - **If something goes wrong:** unplug the iPhone, restart the display, do not open the app again and uninstall it. Chapters 7 and 8 say how. They also say what we have not verified ourselves.

Thank you for trying the app. This guide is for anyone who can plug in a USB stick. Please read all of it before you begin.

> **Before you begin**
>
> - This is an unofficial test app. It is not from Volvo or Apple.
> - Installing unofficial software can damage your car's display unit. You install it at your own risk, with no warranty.
> - Do not change anything in the app while driving.
> - **The app starts in Czech.** To switch it to English, tap the round button at the top right of the start page, then the button **Čeština** at the top right, once. It then says **English**.

## 1. What the app does

In a Volvo with Sensus, CarPlay fills only part of the centre screen. This app shows it larger. It adds a start page with a clock and shortcuts. On the large display behind the wheel it can show the iPhone's map, a clock or the current song between the dials.

![Start page](img/home-en.png "The start page. The car is a drawing. You choose the model in the settings.")

## 2. What you need

- A Volvo with IHU 3.2 in which **Volvo's own Apple CarPlay already works**. The app only makes it larger and does not add it. If it is not activated in the car, the app does not see the iPhone, according to reports from other people. If you have another IHU version or do not know yours, ask in [Issues](../../../issues/new/choose) before you install anything. We do not have a verified way to look it up in the car yet.
- **Homebrew** installed in the car. It is a store for unofficial Sensus apps.
- An iPhone and a cable, even if you have a wireless adapter. Do the first test with the cable.
- A USB stick formatted as FAT32. Your computer can do that with its Format command. **Formatting erases everything on the stick.**
- The file `SensPlay_v0.7.2.vbf`. It will be in Releases once a version is published. Until then you can [build it yourself](build.md).

### What to expect in your car

The model does not matter. What decides is the head unit, the version of the car's own CarPlay program and the display behind the wheel. **So far the app has run in one car only, a V60.**

| Equipment | What to expect | How we know |
|---|---|---|
| IHU 3.2, CarPlay program `4971FD1F`, 12.3" driver display | Everything the app offers | In one V60, version 0.7.0 and only while parked. Version 0.7.2 on a computer only |
| IHU 3.2, CarPlay program `0F5D5C05` | Large CarPlay and the start page. **Nothing between the dials** (no map, clock or song), the navigation, music and phone icons stay grey, and the app does not open when the car starts | From the code and an emulator, not in a car |
| IHU 3.0, CarPlay program `D9E75D0D` or `08B3C81F` | **Please do not install it yet.** Several features would be missing | From the code. This app has not run in such a car |
| 8" driver display | Probably nothing between the dials. The centre screen should work | An estimate, nobody has tried it |
| Unknown CarPlay program | The app is made to change nothing and to show the program's number. Put that number in a report | Emulator only |
| Newer cars with Android in the centre screen | It will not work. The app is only for Sensus | A different system |

- **Shortcuts on the start page:** navigation, music and phone work only while the window between the dials is on. With the 8" display they will probably work too.
- **Wireless adapter:** the app does not add wireless CarPlay, as Sensus only has it over USB. Large CarPlay should work with an adapter, but we have not tried it. Follow the box below.
- **The model and the year do not tell you the program's number**, and you do not need to find it out beforehand. If the app does not know the program, it says so when you open it and shows the number. Send it in [Issues](../../../issues/new/choose), uninstall the app and stop there.
- **How to recognise 0F5D5C05:** when you turn on the window between the dials, the page says that the map does not work with the CarPlay version in this car yet. The number is also in the first lines of the log (chapter 9), after the word `DiPO.exe`.

> **Using a wireless adapter? Keep the window between the dials off.**
>
> - With an adapter, the window can break even the large CarPlay on the centre screen.
> - Before you change from the cable to the adapter, turn the window off: **Settings, Driver display, Off**. Only then plug in the adapter.
> - Without the window there is no map, clock or song between the dials, and the navigation, music and phone icons stay grey. That is not a fault.
> - If CarPlay does not load with the adapter, check that the window is off, then unplug the adapter and plug it in again.

## 3. Installing

1. If the car already has another app for large CarPlay (CarPlay Full, Lysview or similar), uninstall it. Two of them get in each other's way.
2. Make a folder on the stick, for example `carplay`, and copy `SensPlay_v0.7.2.vbf` into it. It has to be in a folder, or the car may offer it as an update of its own. Decline such an offer.
3. Unplug the iPhone from the car. If you are updating the app, close it and do not uninstall the old version, or your settings are lost. Updating over an older version has not been tried in a car.
4. Plug in the stick and open **Homebrew** on the display.
5. Tap **Repositories**, then **Install from USB**. Open the folder and choose the file.
6. Wait until Homebrew says it is done. Take the stick out.

The app is among your other apps as **SensPlay**.

## 4. First start

1. Leave the iPhone unplugged.
2. Restart the display: hold the Home button below the screen until the screen goes dark and starts again. It can take half a minute.
3. Open **SensPlay**. The start page appears.
4. Connect the iPhone with the cable.
5. Tap the first icon at the bottom. CarPlay opens in the large size.

If CarPlay is small, unplug the iPhone and connect it again.

## 5. The start page

There are five icons at the bottom:

| Icon | What it does |
|---|---|
| Circle with an arrow (>) | Opens CarPlay. Green when the iPhone is connected. |
| Arrow | Opens navigation on the iPhone. |
| Note | Opens music. |
| Handset | Opens the phone. |
| Dial | Turns the window between the dials on. Once it is on, each tap changes between the iPhone's map (a line under the icon) and always the clock (a dot). With Map and now playing chosen, it comes back as Map alone, so choose it again. Turn the window off in Settings, Driver display. |

- Navigation, music and phone stay grey until you connect the iPhone **and turn on the window between the dials** with the last icon. After turning it on you may have to unplug the iPhone and connect it again.
- When the iPhone connects, the start page stays. Open CarPlay with the first icon.
- Tap the clock to change its style, see below.
- The round button at the top right opens the **Settings**.
- To leave CarPlay, tap the car icon in its dock at the bottom. If it is not there, use the small tab at the top.
- The Home button below the screen makes the app a tile. Tap the tile to make it large again.

### Clock style

Tap the clock on the start page. A panel slides up:

| Option | Choices |
|---|---|
| Top row | **Both** changes the clock on the start page and between the dials together. **Only here** and **Driver display** change just one of them. |
| Typeface | Classic, Round, Serif, Tall, Technical, Wide |
| Weight | Five steps, tap or drag |
| Size | Small, Medium, Large |
| Colour | Eight colours |

The clock changes at once. Close the panel with the cross. **Back to the original look** returns both clocks to the look after installing. The new styles have not been seen in a car yet.

![Clock style](img/clock-style-en.png "The clock style panel")

## 6. Settings

After installing, only the button from CarPlay back to the app is on, and the navigation app is Waze. Everything else is off.

| Option | Meaning |
|---|---|
| English (top right) | Language. The button goes round Čeština, English and Auto. Auto follows the car's language; we have not tried that in a car yet. |
| Open CarPlay when the app opens | Skips the start page. |
| Open CarPlay when an iPhone connects | CarPlay opens as soon as you connect the iPhone. |
| Button from CarPlay back to the app | The car icon in the CarPlay dock. |
| Log for finding faults, Save | Puts a record of what the app did on a USB stick. See chapter 9. |
| Navigation | Waze, Google Maps or Apple Maps. Waze and Google Maps have been tried in a car. |
| Car look | The car model on the start page, or your own picture from a USB stick. See below. |
| Pinch to zoom | Zoom the map with two fingers. Takes effect once the iPhone is connected again. Apple Maps needs iOS 26 for it. |

![Settings](img/settings-en.png "Settings")

### Driver display

First allow it in the car: **Settings, My Car, Displays, Driver Display Information, Show Map**. The names may differ a little in your car. Do not start a route in the car's own navigation, or its map is shown instead.

| Option | Choices |
|---|---|
| Off, On | The whole window between the dials. Off after installing. **Keep it off with a wireless adapter.** |
| Without navigation | Clock and date, Clock only, Playing, Car's own. After installing it is Car's own, so there is no clock. |
| With iPhone navigation | Map, Map and now playing, Clock. After installing it is Map. With Map and now playing the map keeps its full width and loses a narrow strip at the top and bottom. We have not seen this in a car yet. |
| Map view | Near view, Wider view. Changes once you unplug and reconnect the iPhone. **Keep it on Near view.** With the wider one in 0.6.0 the map disappeared during a drive. The fix has not run in a car yet. |
| Behind the clock | Hills, None |
| Colour of clock and text | Four colours. A colour chosen in the clock style (chapter 5) comes first. |

![Driver display](img/dials-en.png "Settings for the window between the dials")

### Car look

In the settings open **Car look** and tap your model: V60, S60, V90, S90, XC60, XC90 or XC40. The drawing changes on the start page and in the tile. It affects nothing else. With another model choose the closest one. **Basic** is a general drawing, shown after installing.

The **Background** button at the top left above the car changes what is behind it: Hills, Black, Studio, Aurora. Each tap shows the next one.

![Car look](img/look-en.png "Car look")

You can also have **your own picture** instead of the drawing:

1. Prepare a picture of the car from the front and side, facing left, with a transparent background. Crop it close to the car.
2. Save it as a PNG named `auto.png`, 660 points wide. The app does not take more than 1320 × 580 points or 1 MB.
3. Copy it to the stick itself, not into a folder. Plug the stick into the car.
4. On the page Car look switch to **Own picture** at the top right and tap **Load from stick**. Then you can take the stick out.

While your own picture is on, there is no choice of model. The button **Original car** brings the drawing back. If the app ends while it loads the picture, it turns the picture off next time and offers **Try again** on this page. Use only a picture you have the right to use. The app sends it nowhere.

### Trials

The button **Trials** in the settings leads to things that are not finished. **Leave them off** until we ask you to try them. This matters most for **Video chip decodes the driver map** and **Open when the car starts**. **Map with a wireless adapter too** is only for number 28 in the list of tests, and **A lower map from the iPhone for the song** for number 30.

### Tyres

If the car sends tyre pressures, you see them by tapping the car on the start page. Some cars do not send them. We have not verified the values yet. If the app reports low pressure, measure it. If it reports nothing, that does not mean all is well. Trust the car's own warning.

## 7. If something goes wrong

Do none of this while driving. Stop in a safe place first. Then go in order, and stop as soon as the display is all right:

| Step | What we know about it |
|---|---|
| **1. Unplug the iPhone** and the USB stick. | In the V60 this brought back the right size of CarPlay. |
| **2. Restart the display:** hold the Home button below the screen until it goes dark and the Volvo logo appears. | Volvo gives this in the car's own manual. The app keeps the larger size only in memory, so a restart should undo it. |
| **3. Do not open the app again, and uninstall it** as in chapter 8. | In one V60 with IHU 3.2, removing an earlier version of this app worked. **We have not tried it with version 0.7.2 yet.** |
| **4. The display keeps restarting?** Leave the iPhone unplugged and do not open the app. As soon as the display stays on, uninstall the app. | According to the code, the app does not start by itself after installing, unless you turn on Open when the car starts. We have not tried this in a car. |
| **5. None of that helped?** Write at once in [Issues](../../../issues/new/choose) and install nothing else. The last resorts are a factory reset (Settings, System) and a Volvo workshop. | A factory reset erases your personal data. **We do not know whether it removes the app.** The workshop may charge you. |

### Particular problems

| What happens | What to do |
|---|---|
| CarPlay is small or cut off | Unplug the iPhone and connect it again. If that does not help, restart the display without the iPhone and open the app first. |
| CarPlay does not load with a wireless adapter | Turn off the window between the dials, unplug the adapter and plug it in again. If that does not help, try a cable and put the type of the adapter in a report. Where the guide says to unplug the iPhone, unplug the adapter. |
| The picture is frozen or black | Steps 1 and 2 above. |
| The reversing camera did not appear, or froze | Stop using the app, uninstall it and write at once in [Issues](../../../issues/new/choose). |
| The map between the dials is gone | Unplug the iPhone and connect it again. If it keeps going away, turn the window between the dials off. |
| The app says it cannot work with this car's CarPlay version | It has changed nothing in the car. Put the number it shows in a report and uninstall the app. |
| Homebrew does not see the file | Check that the stick is FAT32 and that the file still has its full name `SensPlay_v0.7.2.vbf`. |
| The display restarted | Uninstall the app and write at once in [Issues](../../../issues/new/choose). If it keeps restarting, step 4 above. |

## 8. Uninstalling

1. Unplug the iPhone and close the app.
2. Open **Homebrew**, tap **Apps**, then **Manage**.
3. Find **SensPlay** and uninstall it.
4. Restart the display without the iPhone. Then connect the iPhone. The car's original CarPlay should be back.

If the app is still in the list, restart the display and look again. Sometimes Homebrew only removes it with the restart.

> **What is verified:** in one V60 with IHU 3.2, removing an earlier version of this app worked. The authors of Homebrew write the same about their car. We have not tried it with SensPlay 0.7.2 yet. If you try it, tell us how it went.

The app is made not to change any of the car's files or settings. The larger picture is only in memory, and a restart undoes it.

## 9. Telling us how it went

Go through the list **[What to try](what-to-try.md)**. Then fill in the short report on GitHub: **[Issues](../../../issues/new/choose)**. If somebody gave you the app and you have no GitHub account, fill in [REPORT.txt](REPORT.txt) and send it to them. Add a photo if there is something to see. The time when it happened helps the most.

> **Everyone can see a report on GitHub.** Do not put number plates, the VIN, addresses, locations, names or the log from the USB stick in it. Logs, and photos that should not be public, go through the private upload form.

**When to save and send the log:** when something went wrong.

1. Unplug the iPhone and plug in an empty USB stick.
2. In the app open **Settings** and tap **Save** beside the log. Wait for **Saved to the USB stick**. The page also names the folder.
3. On your computer pack the folder `CarPlayV60-zaznam` into one ZIP file.
4. Upload it to the private upload form and write the same nickname there as in your report. Google asks you to sign in for this, and we may see the account you upload from.

Save the log as soon as you can. The app keeps only its last three runs.

**What the log contains:** the number of the CarPlay program, the app's settings, the car's language, when the app ran, when the iPhone was connected, when the camera or a call was on, when navigation was running, how smooth the picture was, range, fuel consumption and tyre pressures. **What the app does not write into it:** your location, your destination, song names, contacts or the name of your phone.

> Leave **Add the car's own notes to the log** in the trials off. It would add files named `restart-`, which the car writes. They may contain its number or the names of connected phones.

Do not post the log on GitHub, on a forum or in a group. Cover number plates, addresses and names in photos.

## 10. Licence

The app is free. Please do not sell it. Its licence is GPL-2.0. The complete source code is in this repository.
