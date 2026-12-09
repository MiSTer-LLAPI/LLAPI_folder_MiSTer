# Controller Lab firmware companion

This companion connects the Controller Lab's firmware page to the existing
BlisSTer USB programmer through the official MiSTer Main's internal UART.
It also serves the separate `BlisSTerUpdater` core. One shared watcher owns
the UART only for the exact core names `Controller Lab`, `LLAPI Laboratory`,
`LLAPI Tool` and `BlisSTerUpdater`. Historical names remain accepted for service
compatibility; the active catalogue distributes only the latest Controller Lab.
Switching between those cores requires a fresh session and disarms any
unconfirmed operation.

The installed helper defaults to **CHECK-ONLY**. Opening either core,
checking files, reconnecting the link or changing ports cannot flash a device.
The package targets **3.0.034.1**; the installed firmware version is unknown.
Physical MiSTer/BlisSTer validation remains pending.

## Install from the Controller Lab package

Extract the complete package into the MiSTer SD card root. It includes:

- `LLAPITool/Firmware/`: the shared helper, pinned offline firmware/programmer,
  original sources, licenses, provenance and installation manifest.
- `Scripts/llapi_tool_firmware_install.sh`: the one-time setup script.
- `SNAC+LLAPI Enhanced / Utilities / Controller Lab`: the core.

Run **Scripts → llapi_tool_firmware_install** once. The installer verifies
the installed package before changing `linux/user-startup.sh`. It preserves
the user's other startup commands and creates a timestamped backup of every
changed startup file.

If the separate BlisSTer Updater was already installed, its managed startup
block is replaced by one shared startup block. Its files and core remain
available. Both helpers use the same process and UART locks, so they cannot
run programmers concurrently. An already running helper is never killed or
replaced: the new startup entry takes effect on a later reboot when no flash
is active. The installer reports this case instead of starting another watcher.

Load **Controller Lab** and open its firmware controls. **Check**
validates the offline Intel HEX and ARM programmer hashes without executing
the programmer. The helper requires UART mode **None**; it does not change
global UART modes or stop MIDI, PPP, getty or another UART owner.

## Explicit bench flashing

The normal startup entry always selects check-only mode. An intentional bench
session can launch the helper with flashing enabled:

```sh
sh /media/fat/LLAPITool/Firmware/start.sh --enable-flash
```

This launch requires ARM Linux MiSTer and an available shared helper lock.
An existing check-only watcher must first be stopped by the operator while
idle. The launcher never stops another helper or an active flash for you.
The startup entry remains check-only after the next boot.

Preparing an update checks the package and asks for P1, P2, or both. The
operator then holds only the prompted port's RESET and explicitly confirms.
Exactly one matching USB bootloader must be present. After that programmer
finishes, release RESET and confirm again. A both-port operation then needs
a separate fresh confirmation for P2.

P1/P2 are operator labels: the historical programmer cannot identify which
physical port was reset. A successful programmer exit is not an independent
read-back comparison. A core or link change disarms pending actions and never
starts the next port. An already active flash is allowed to finish; do not
remove power or change cores during it.

## Package and protocol

The firmware and programmer bytes are unchanged from the pinned upstream
checkout recorded in `PROVENANCE.json`. The complete upstream source archive,
original protocol description, firmware provenance and license notices are
under `reference/`. The `BU` wire protocol remains version 1 at 115200 baud,
8N1 with CRC16, session tokens and duplicate-command rejection. The integration
extends the service's accepted core identities without changing wire commands.

The installer can remove only the managed startup entry, preserving installed
files and running tasks:

```sh
sh /media/fat/Scripts/llapi_tool_firmware_install.sh --disable-autostart
```

To validate the package on a development machine without opening USB or UART:

```sh
python3 host/blisster_updater.py --check-package --package-dir package
```

Host tests use fake USB enumeration, simulated programmer jobs and pseudo
terminals. They never execute the real programmer.
