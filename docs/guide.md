# SensPlay 0.8.3
## Guide for testers

> **Version 0.8.3 is a test version and has not run in a car yet**
>
> - The last version tried in a car is 0.8.2, in one V60 with IHU 3.2 (the IHU is the computer behind the centre screen), the 12.3" driver display and a cable. It ran for about 35 minutes, partly on a drive, without a crash. With 0.8.0 CarPlay came back after the camera both times. What the app does with a wireless adapter and when the car starts is checked only in an emulator on a computer. I have no full results from other cars, other CarPlay programs or wireless adapters. **Try the reversing camera in a parked car first all the same.**
> - **Begin with the Classic theme.** In the other three, up to 0.8.2, the display cancelled about half of the presses in the V60. 0.8.3 should be better, but it has not run in a car.
> - The app was called CarPlay TEST until 0.7.0.
> - **Try it for the first time only in a parked car.** Do not install it right before a trip on which you need the display.
> - **Do not turn on Lighter map on the driver display** (in the trials) or **Wider view** of the map. They are the riskiest parts.
> - **If something goes wrong:** unplug the iPhone, do not open the app again and uninstall it. Chapters 7 and 8 say how. They also say what I have not verified myself. **The display cannot be restarted by hand**, so do not count on that.

Thank you for trying the app. This guide is for anyone who can plug in a USB stick. Please read all of it before you begin.

> **Before you begin**
>
> - This is an unofficial test app. It is not from Volvo or Apple.
> - Installing unofficial software can damage your car's display unit. You install it at your own risk, with no warranty.
> - Do not change anything in the app while driving.
> - **The app starts in Czech.** To switch it to English, tap the round button at the top right of the start page, then the button **Čeština** at the top, left of **Pokusy**, once. It then says **English**.

## 1. What the app does

In a Volvo with Sensus, CarPlay fills only part of the centre screen. This app shows it larger. It adds a start page with a clock and shortcuts. On the large display behind the wheel it can show the iPhone's map, a clock or the current song between the dials.

![Start page](img/home-en.png "The start page. The car is a drawing. You choose the model in the settings.")

## 2. What you need

- A Volvo with IHU 3.2 in which **Volvo's own Apple CarPlay already works**. The app only makes it larger and does not add it. If it is not activated in the car, the app does not see the iPhone, according to reports from other people. If you have another IHU version or do not know yours, ask in [Issues](../../../issues/new/choose) before you install anything. I do not have a verified way to look it up in the car yet.
- **Homebrew** installed in the car. It is a store for unofficial Sensus apps.
- An iPhone and a cable, even if you have a wireless adapter. See the box in chapter 2.
- A USB stick formatted as FAT32. Your computer can do that with its Format command. **Formatting erases everything on the stick.**
- The file `SensPlay_v0.8.3.vbf` from [Releases](../../../releases). You can also [build it yourself](build.md).

### What to expect in your car

The model does not matter. What decides is the head unit, the version of the car's own CarPlay program and the display behind the wheel. **Detailed results come from one car only, a V60.**

| Equipment | What to expect | How I know |
|---|---|---|
| IHU 3.2, CarPlay program `4971FD1F`, 12.3" driver display | Everything the app offers | Tried in one V60: 0.8.0 and 0.8.2, partly on a drive, with known faults, and 0.7.0 and 0.7.2 while parked. 0.8.3 not yet |
| IHU 3.2, CarPlay program `0F5D5C05` | Large CarPlay and the start page. **Nothing between the dials** (no map, clock or song), the navigation, music and phone icons stay grey, and the app does not open when the car starts | From the code and an emulator, not in a car |
| IHU 3.0, CarPlay program `D9E75D0D` or `08B3C81F` | **Please do not install it yet.** Several features would be missing. **0.8.3 was not checked for it at all.** It uses a system function that older versions did not, and if an IHU 3.0 lacks it, the app will not open. If you have a 3.0 and 0.8.2 runs there, keep the file of 0.8.2. I have not verified going back to an older version | From the code. This app has not run in such a car |
| 8" driver display | Probably nothing between the dials. The centre screen should work | An estimate, nobody has tried it |
| Unknown CarPlay program | The app is made to change nothing and to show the program's number. Put that number in a report | Emulator only |
| Newer cars with Android in the centre screen | It will not work. The app is only for Sensus | A different system |

- **Shortcuts on the start page:** navigation, music and phone work only while the window between the dials is on. With the 8" display they will probably work too.
- **Wireless adapter:** best use a cable. See the box below.
- **The model and the year do not tell you the program's number**, and you do not need to find it out beforehand. If the app does not know the program, it says so when you open it and shows the number. Send it in [Issues](../../../issues/new/choose), uninstall the app and stop there.
- **How to recognise 0F5D5C05:** when you turn on the window between the dials, the page says that the map does not work with the CarPlay version in this car yet. The number is also in the first lines of the log (chapter 9), after the word `DiPO.exe`.

> [!CAUTION]
> **Use a cable. If you connect through a wireless adapter all the same, keep the window between the dials and Pinch to zoom off.** A tester with an XC90 and IHU 3.2 reported that the whole display unit restarted after starting an earlier version with an adapter, with the window on. The cause is not known, and I do not claim that 0.8.2 or 0.8.3 repairs it. The app cannot recognise an adapter beforehand, so it can only warn you.
>
> Turn both off before you plug the adapter in, and try it only in a parked car. Without the window there is no map, clock or song between the dials, and the navigation, music and phone icons stay grey.
>
> **The first two times with an adapter the car's own CarPlay will probably open and SensPlay will close.** The app has to see this twice before it knows that your car has an adapter. Each time open SensPlay again, unplug the adapter and plug it in with the app open. From the third connection on CarPlay should come up in SensPlay. This is checked only in an emulator, and with some adapters it may not help. After three connections in a row by cable the app forgets the adapter.

## 3. Installing

There are two ways. In both, first uninstall any other app for large CarPlay and unplug the iPhone.

**Through Homebrew, with internet in the car.** New, and nobody has tried it in a car yet.

1. Open **Homebrew**, tap **Repositories**, then **Add repository** and type `AdisDevCZ/sensplay`.
2. Tap **Apps**, open **SensPlay** and install it. If SensPlay is installed already, Homebrew offers an update only when mine is newer.
3. From then on Homebrew offers each new version with an **Update** button. A new version can take a few minutes to appear. If you installed from a USB stick, adding the repository is enough to get updates, do not uninstall anything.

**From a USB stick**

1. If the car already has another app for large CarPlay (CarPlay Full, Lysview or similar), uninstall it. Two of them get in each other's way.
2. Make a folder on the stick, for example `carplay`, and copy `SensPlay_v0.8.3.vbf` into it. It has to be in a folder, or the car may offer it as an update of its own. Decline such an offer.
3. Unplug the iPhone from the car. **If you have SensPlay 0.7.2 or newer**, close it and do not uninstall it, so that your settings stay. From 0.7.2 to 0.8.0 they did in the V60. Coming from CarPlay TEST 0.7.0 the settings are lost in any case, because Homebrew takes the new name for another app.
4. Plug in the stick and open **Homebrew** on the display.
5. Tap **Repositories**, then **Install from USB**. Open the folder and choose the file.
6. Wait until Homebrew says it is done. Take the stick out.

The app is among your other apps as **SensPlay**.

## 4. First start

1. Leave the iPhone unplugged.
2. You do not have to restart anything.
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
| Dial | While the window between the dials is off, it only opens the page Driver display with the warning about wireless adapters. You turn the window on there. Once it is on, each tap changes between the iPhone's map (a line under the icon) and always the clock (a dot). The map comes back as you chose it, with the song too. Turn the window off in Settings, Driver display. |

- Navigation, music and phone stay grey until you connect the iPhone **and turn on the window between the dials**. The last icon opens the page for it. After turning it on you may have to unplug the iPhone and connect it again.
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

The clock changes at once. Close the panel with the cross. **Back to the original look** returns both clocks to the look after installing. Choosing a style worked in the V60 (0.7.2).

![Clock style](img/clock-style-en.png "The clock style panel")

## 6. Settings

After installing, only the button from CarPlay back to the app is on, and the navigation app is Waze. Everything else is off.

| Option | Meaning |
|---|---|
| English (at the top) | Language. The button goes round Čeština, English and Auto. Auto follows the car's language; I have not tried that in a car yet. |
| Open CarPlay when the app opens | Skips the start page. |
| Open CarPlay when an iPhone connects | CarPlay opens as soon as you connect the iPhone, and also when you open the app with the iPhone connected already. When you go to the start page yourself, it stays there. |
| Back from CarPlay | The car icon in the CarPlay dock. |
| Error log, Save | Puts a record of what the app did on a USB stick. It is for yourself. Unplug the iPhone first, see chapter 9. |
| Navigation | Waze, Google Maps or Apple Maps. Waze and Google Maps have been tried in a car. |
| Theme and car | The look of the app, its colour, the fuel range, and the car. See below. |
| Pinch to zoom | Zoom the map with two fingers. Takes effect once the iPhone is connected again. Apple Maps needs iOS 26 for it. |

![Settings](img/settings-en.png "Settings")

### Driver display

First allow it in the car: **Settings, My Car, Displays, Driver Display Information, Show Map**. The names may differ a little in your car. Do not start a route in the car's own navigation, or its map is shown instead.

| Option | Choices |
|---|---|
| Off, On | The whole window between the dials. Off after installing. **Keep it off with a wireless adapter.** |
| Without navigation | Clock and date, Clock only, Song, Original. After installing it is Original, what the car itself shows, so there is no clock. |
| With iPhone navigation | Map, Map and song, Clock. After installing it is Map. With Map and song the map keeps its full width and loses a narrow strip at the top and bottom. |
| Map view | Near view, Wider view. Changes once you unplug and reconnect the iPhone. **Keep it on Near view**, the iPhone sends 30 pictures a second with it, though on a drive fewer can be drawn. With the wider one it is only 14 to 15, unless you turn on the trial Lighter map on the driver display, and nobody has tried the two together in a car. In 0.6.0 the map even disappeared during a drive, which did not happen on the first drive with 0.8.0. |
| Behind the clock | Hills, None |
| Colour of clock and text | Four colours. A colour chosen in the clock style (chapter 5) comes first. |

![Driver display](img/dials-en.png "Settings for the window between the dials")

### Theme and car

In the settings open **Theme and car**. On the left is a small live view of the start page, on the right are the four themes, and under them their colours:

| Theme | What it is like | Colours |
|---|---|---|
| Classic | The look of the older versions, set after installing | Charcoal, Denim, Dusk, Pine |
| Tiles | Square tiles on black | Orange, Denim, Dusk, Pine, Dawn |
| Calm | A little content and much black | Denim, Dusk, Pine, Dawn, Ice |
| Landscape | Hills behind the car and a list of shortcuts | Dusk, Denim, Pine, Dawn, Ice |

**Begin with Classic.** Up to 0.8.2 Tiles, Calm and Landscape responded badly to touch. 0.8.3 counts a press that the display cancels at once as a tap, but this has not run in a car yet.

A theme changes the app's own pages and its tile, not CarPlay and not the driver display. Each theme keeps the colour you chose last. A colour chosen in the clock style comes first.

**Show the fuel range next to the date** shows the range that the car gives, if it gives one, with a small fuel pump in front of it. It is off after installing. In a plug-in hybrid it is the range on fuel only. In a car set to miles the unit next to the number is probably wrong.

![Theme and car](img/theme-en.png "Theme and car")

### Car look

On the page Theme and car tap **Change** at the bottom, then tap your model: V60, S60, V90, S90, XC60, XC90 or XC40. The drawing changes on the start page and in the tile. It affects nothing else. With another model choose the closest one. **Basic** is a general drawing, shown after installing.

In the Classic theme, the **Background** button at the top left above the car changes what is behind it: Hills, Black, Studio, Aurora. Each tap shows the next one.

![Car look](img/look-en.png "Car look")

You can also have **your own picture** instead of the drawing:

1. Prepare a picture of the car from the front and side, facing left, with a transparent background. Crop it close to the car.
2. Save it as a PNG named `auto.png`, 660 points wide. The app does not take more than 1320 × 580 points or 1 MB.
3. Copy it to the stick itself, not into a folder. Unplug the iPhone, then plug the stick into the car.
4. On the page Car look switch to **Own picture** at the top right and tap **Load from stick**. Then you can take the stick out.

While your own picture is on, there is no choice of model. The button **Use original car** brings the drawing back. If the app ends while it loads the picture, it turns the picture off next time and offers **Try again** on this page. Use only a picture you have the right to use. The app sends it nowhere.

### Trials

The button **Trials** in the settings leads to things that are not finished. **Leave them as they are after installing** until I ask you to try them. This matters most for **Lighter map on the driver display** and **Open the app when the car starts**. **Leave Map with a wireless adapter too off in any case.** **Put back a missing icon in the car's menu** is only for number 34 in the list of tests.

**Count a touch the car takes back at once**, on the third page, is the one that is on after installing. It is the repair of lost taps. Turn it off only if something gets pressed by itself, and tell me.

**Open the app when the car starts** did not work in 0.8.1 and older versions in a car whose display brings the app back by itself as a hidden tile. 0.8.2 is made to repair it, but only an emulator says so. If you want to help, number 40 in the list of tests says how, in a parked car.

The settings also have a hidden part for developers behind a code. It has nothing for everyday use. What can be saved there are copies of Volvo's programs, so never share those files.

### Tyres

If the car sends tyre pressures, you see them by tapping the car on the start page. Some cars do not send them. I have not verified the values yet. If the app reports low pressure, measure it. If it reports nothing, that does not mean all is well. Trust the car's own warning.

## 7. If something goes wrong

Do none of this while driving. Stop in a safe place first. Then go in order, and stop as soon as the display is all right:

| Step | What I know about it |
|---|---|
| **1. Unplug the iPhone** and the USB stick. | In the V60 this brought back the right size of CarPlay. |
| **2. Is the display frozen or still wrong?** Park, get out, lock the car and leave it for about 30 minutes. The display then starts again by itself. | This is Volvo's advice for cars with Sensus. I have not tried it after a fault of this app. Holding the Home button does not restart the display, it only turns the screen off for cleaning. The app keeps the larger size only in memory, so a new start should undo it. |
| **3. Do not open the app again, and uninstall it** as in chapter 8. | In one V60 with IHU 3.2, removing an earlier version of this app worked. **I have not tried it with version 0.8.0 or newer yet.** |
| **4. The display keeps restarting?** Leave the iPhone unplugged and do not open the app. As soon as the display stays on, uninstall the app. | The display can bring the app back by itself after a start, as a tile that you cannot see. I know this from one car. CarPlay does not open in it without an iPhone. So do not leave the app installed if the display keeps restarting. |
| **5. None of that helped?** Write at once in [Issues](../../../issues/new/choose) and install nothing else. The last resorts are a factory reset (Settings, System) and a Volvo workshop. | A factory reset erases your personal data. **I do not know whether it removes the app.** The workshop may charge you. |

### Particular problems

| What happens | What to do |
|---|---|
| CarPlay is small or cut off | Unplug the iPhone and connect it again. If that does not help, leave the locked car for about 30 minutes, then open the app first and only then connect the iPhone. |
| You have a wireless adapter connected and something is wrong | Park, unplug it and use a cable. With an adapter the whole display unit restarted in one car. |
| With an adapter the car's own CarPlay opens and SensPlay closes | Expected the first two times, see the box in chapter 2. If it goes on after that, use a cable and tell me the type of the adapter in [Issues](../../../issues/new/choose). |
| The car's own CarPlay opens when you connect the iPhone by cable | This happened in one car with 0.8.1. Open SensPlay again. |
| The app does not open when the car starts, though you turned that on | Tap its tile. After two such starts the switch turns itself off and says so. |
| The picture is frozen or black | Steps 1 and 2 above. |
| The car's own CarPlay is black after you used SensPlay | Close SensPlay, unplug the iPhone and connect it again. I know this fault from the code and have not seen it in a car. |
| The reversing camera did not appear, or froze | Stop using the app, uninstall it and write at once in [Issues](../../../issues/new/choose). |
| The app says it failed soon after the iPhone connected | It has turned the window between the dials and Pinch to zoom off by itself. If the car only cut the power at that moment, turn them on again. Otherwise leave them off and tell me in [Issues](../../../issues/new/choose) what you had connected. |
| The start page responds only to the second or third tap | This happened up to 0.8.2 in Tiles, Calm and Landscape. If it happens with 0.8.3 too, tell me in [Issues](../../../issues/new/choose) in which theme, and choose Classic in Settings, Theme and car. |
| Something in the app gets pressed by itself | Turn off Count a touch the car takes back at once, on the third page of the trials, and tell me in [Issues](../../../issues/new/choose). |
| The car's own menu opens instead of the settings | In Tiles and Landscape the settings icon is near the car's top bar. Close the menu and tap a little lower. Since 0.8.1 the icon is further from the bar. |
| The app's language has changed by itself | A fault of 0.8.0 and older, which should be gone in 0.8.1. Tap the language button at the top of the settings until it is right, and tell me if it happens with 0.8.3. |
| The song's name between the dials is missing | It may come back with the next song. If not, unplug the iPhone and connect it again when parked. I do not know the cause yet. The name also goes about 8 seconds after you pause the music, and comes back when it plays. |
| The map between the dials is gone | Unplug the iPhone and connect it again. If it keeps going away, turn the window between the dials off. |
| The app says it cannot work with this car's CarPlay version | It has changed nothing in the car. Put the number it shows in a report and uninstall the app. |
| Homebrew does not see the file | Check that the stick is FAT32 and that the file still has its full name `SensPlay_v0.8.3.vbf`. |
| SensPlay has no icon in the car's menu | A known fault. I saw it with 0.7.2. With 0.8.2 the icon's files were there right after installing and missing after the display's next start. The app itself opens all the same. Try number 34 in [What to try](what-to-try.md) and tell me. |
| The display restarted | Uninstall the app and write at once in [Issues](../../../issues/new/choose). If it keeps restarting, step 4 above. |

## 8. Uninstalling

1. Unplug the iPhone and close the app.
2. Open **Homebrew**, tap **Apps**, then **Manage**.
3. Find **SensPlay** and uninstall it.
4. Lock the car and leave it for about 30 minutes, so that the display starts again. Then connect the iPhone. The car's original CarPlay should be back.

If the app is still in the list, look again after that. Sometimes Homebrew only removes it with the display's next start.

> **What is verified:** in one V60 with IHU 3.2, removing an earlier version of this app worked. The authors of Homebrew write the same about their car. I have not tried it with SensPlay 0.8.0 or newer yet. If you try it, tell me how it went.

The app is made not to change any of the car's files or settings. The larger picture is only in memory, and the display's next start undoes it.

## 9. Telling me how it went

Go through the list **[What to try](what-to-try.md)**. Then fill in the short report on GitHub: **[Issues](../../../issues/new/choose)**. If somebody gave you the app and you have no GitHub account, fill in [REPORT.txt](REPORT.txt) and send it to them. Add a photo if there is something to see. The time when it happened helps the most.

> **Everyone can see a report on GitHub.** Do not put number plates, the VIN, addresses, locations, names or the log from the USB stick in it.

**The log:** do not send it and do not post it anywhere. You can use it yourself: one of its first lines has the number of your car's CarPlay program after the word `DiPO.exe`, and that number is all I need in a report. The app keeps only its last three runs.

**Saving the log:** the stick and the iPhone do not work at the same time. In the V60, the car blocks the stick while the iPhone is connected by cable and runs CarPlay instead. I do not know how other cars behave, so do it in this order everywhere:

1. Try what you want to try, with the iPhone connected.
2. Park and unplug the iPhone. Do not close the app.
3. Plug in the stick.
4. In **Settings** tap **Save** beside the log and wait until the app says **Saved**. The log is on the stick in the folder `CarPlayV60-zaznam`.
5. Take the stick out. Then you can connect the iPhone again.

**What the log contains:** the number of the CarPlay program, the app's settings, the car's language, when the app ran and when it was asked to open after the car's start, when the iPhone was connected, when the camera or a call was on, when navigation was running, how smooth the picture was, where and when you tapped the pages of the app itself, range, fuel consumption and tyre pressures. **What the app does not write into it:** where you tap in CarPlay, your location, your destination, song names, contacts or the name of your phone.

> Leave **Add the car's own logs** in the trials off. It would add files named `restart-`, which the car writes. They may contain its number or the names of connected phones.

Do not post the log on GitHub, on a forum or in a group. Cover number plates, addresses and names in photos.

## 10. Licence

The app is free. Please do not sell it. Its licence is GPL-2.0. The complete source code is in this repository.
