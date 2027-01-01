# Building and testing

This makes the package for the car on your own computer. You need Python 3.9 or newer and git. It has been built on Linux with Python 3.13.

## Build

```sh
git clone https://github.com/belikadam-svg/sensplay
cd sensplay
pip install ziglang==0.17.1 pillow
python tools/get-build-tools.py
python carplay-core/build.py --app . usb AK
```

The file is `build/usb/SensPlay_v0.8.0.vbf`. `AK` are the version letters. The car skips a file whose letters it already has, so use higher ones for every new build. Another `ziglang` makes a different program.

**The build tools** (`carplay-core/ihu/*.py`, `divide.s`, `applog.h` and `libc/`) are by aaayd and have a licence of their own, PolyForm Noncommercial 1.0.0. They are not part of this repository. `tools/get-build-tools.py` gets them unchanged from [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core), always from the same commit. If you already have a clone of CarPlay Core, give the script its folder and it needs no internet. Read `carplay-core/ihu/LICENSE.md` before you pass anything on.

Two builds of the same source differ in a few bytes of each `.exe`: the time of the build.

## Test on a computer

```sh
pip install PySide6 unicorn==2.1.4
python carplay-core/build.py --app .
python carplay-core/build.py --app . --fake30
python tests/test_page.py
python tests/unit.py 1/24
```

* `tests/test_page.py` opens every page and taps through it. Add a folder name to get screenshots. It takes a few minutes. On Linux it needs `libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1`.
* `tests/unit.py` runs the very program for the car in an emulator of its processor, with stand-ins for the car's programs and the iPhone. There are 445 stories. Run the parts `1/24` to `24/24` one after another. One story takes about 1.2 GB of memory, and as many run at once as your computer has processor cores. All of them take roughly an hour.
* `--fake30` has to be built as well, or the stories of an IHU 3.0 fail.
* A few stories (`mapstep`, `mapbusy`, `dialhold`) are sensitive to a busy computer. Run them again alone before you look for a fault.

**The tests say nothing about a real car.** What has been tried in one is in the [README](../README.md#what-has-been-tried-in-a-car).

## Change the pictures

`pip install pillow numpy resvg_py fonttools`, then `python obrazky/vyrob.py` draws the start page, the icons and the letters again. For another car save it as `obrazky/auto.png`, 1496 × 800 with a transparent background.

The line drawings of the models are in `qml/img/modely` and, for the themes, in `qml/img/m/auta`, and their list is in `qml/Models.js`. To build without them, delete both folders and leave only the first row of the list. `tests/test_page.py` then has to lose its checks of the models too.
