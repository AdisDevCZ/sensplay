# Taking part

You can write in English or Czech.

* **Testing** helps most. Start with the [guide](docs/guide.md) and [What to try](docs/what-to-try.md), then send a [report](../../issues/new/choose). Česky: [návod](docs/navod.md) a [Co vyzkoušet](docs/co-vyzkouset.md).
* **Privacy:** no number plates, VIN, addresses, locations or names, in text or in photos. Do not attach the log from the USB stick, upload it to the private upload form (Google sign-in needed).
* **Never upload files from the car**, such as `DiPO.exe` or other programs by Volvo. The number that the app shows is enough.

## Changing the code

[build.md](docs/build.md) says how to build and test. Please keep to this:

* The program writes into the memory of one of the car's programs. With an unknown version, or a value that is not as expected, it has to change nothing and say so in the log.
* No changes to the car's files or firmware, and no commands to the car.
* Say how you know: tried in a car, tried in the emulator, or an estimate.
* A fix comes with a test that fails without it.
* Only code that may go into a GPL-2.0 program. Code under GPL-3.0 only cannot be used here.
* The unit has Qt 5.1, so the pages can use only `QtQuick 2.0`.
