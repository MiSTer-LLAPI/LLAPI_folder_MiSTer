# LLAPI Tool 0.3 — LLAPI 1.3 experimental + BlisSTer firmware companion

This candidate keeps **Legacy + Josh**, **Enhanced 1.2** and **Enhanced 1.3 EXP** selectable independently for each LLAPI port. The old Tool 0.2 binary and release remain available. Direct MiSTer USB, all existing controller guides, raw input grids, analog checks, autofire measurements and explicit rumble tests are retained.

## What the 1.3 driver changes

The separate 1.3 module checks that both LLAPI lines have stayed released for the existing 3 µs settling interval before transmitting each opcode or parameter byte. A blocked bus still uses the bounded watchdog and recovery, without automatic replay of a rumble command. This fixes reproduced transmit-start cases in 1.2 and preserves its protocol API and normal bit timings. It is an FPGA driver revision, not a new BlisSTer firmware version or a measured latency claim.

The exact 1.2 and Legacy source hashes are retained. Power-on settings still select Enhanced 1.2. In F12 → Port 1/Port 2 controls, choose **Enhanced version → 1.3 EXP** for the experiment, or **Driver → Legacy + Josh rumble** for the original path. The screen identifies the applied revision. Changing revision requests rumble stop on the previous transport, allows a bounded handoff of up to 300 ms, releases the pins and requires both lines to remain idle for 10 ms before activating the next transport. Motor movement is not measured.

## Firmware integration

The firmware page uses the existing USB programmer through one ARM/Linux helper and the official Main's internal UART. No Main patch is required. The dashboard keeps both controller panels visible while showing the selected port, helper state, progress and RESET instructions. Firmware mode pauses tests and releases the LLAPI pins.

Install the complete SD-root ZIP, then run **Scripts → llapi_tool_firmware_install** once. The helper requires **Python 3.9 or newer already installed** and UART mode **None**; the installer does not install Python. The installer checks the package, backs up its startup edit and shares one service with the separate BlisSTerUpdater core. It never stops an existing helper or active programmer; if the old helper is running, the new startup entry takes effect after a later safe reboot.

The installed service defaults to **CHECK-ONLY**. Loading the core, entering firmware mode or choosing Check does not execute the programmer. Open **F12 → Firmware update → Firmware mode → On**, wait for the helper connection and choose **Check firmware package**. This verifies the bundled package; it does not read the firmware installed on the board.

### Intentional flashing session

If the normal check-only watcher is installed, first ensure that no update is active and disable its automatic startup:

```sh
sh /media/fat/Scripts/llapi_tool_firmware_install.sh --disable-autostart
```

This removes automatic startup but leaves the running watcher untouched. Reboot only while no update is active. After reboot, launch the foreground helper explicitly:

```sh
sh /media/fat/LLAPITool/Firmware/start.sh --enable-flash
```

Leave that terminal session open while using the firmware controls. In the OSD, choose **Target port → Port 1 / Port 2 / Both ports**, then **Prepare firmware update**. At **WAIT RESET**, hold only the prompted BlisSTer port's physical RESET and select **Confirm RESET step**. Keep RESET held and power connected until **RELEASE RESET** appears. Release RESET, then select **Confirm RESET step** again. **Both ports** requires a separate sequence and fresh confirmations for the second port. Use a keyboard or another USB controller for the OSD while testing is paused.

Only after the operation is complete and the final RESET-release step is confirmed, press Ctrl-C to stop the foreground helper. Run **Scripts → llapi_tool_firmware_install** again to restore the normal CHECK-ONLY service and startup entry.

P1/P2 are operator labels; the programmer cannot identify which physical port was reset. A core/link change disarms the next operation while allowing an active programmer to finish. Do not close the terminal or interrupt power during flashing.

The bundled image is pinned to **3.0.034.1**. Installed firmware is reported as **UNKNOWN**. A successful programmer return is not an independent flash read-back comparison.

## Validation and release evidence

The [complete GitHub Actions run](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/47581317830) passed both simulation and full FPGA compilation. The released RBF is built from clean source commit [`01851b832da42b5f93463543513770c51a458ddb`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/tree/01851b832da42b5f93463543513770c51a458ddb), using Quartus Prime Lite 20.1.1 Build 720 and the pinned MiSTer template. Compilation and explicit timing analysis both returned zero.

All four timing corners passed all five required categories. The worst slack values are:

| Category | Worst slack |
|---|---:|
| Setup | +0.236 ns |
| Hold | +0.046 ns |
| Recovery | +4.559 ns |
| Removal | +0.429 ns |
| Minimum pulse width | +1.122 ns |

FPGA resource use is 32,680 / 41,910 ALMs (78%). The RBF is 3,094,744 bytes, with SHA-256 `502417a9d94e6a30fe618e64fd443242e706eaa4ce34d2fb667d384c271aa43b`.

The original build receipt, full timing report, corresponding sources, pinned firmware and original license notices are included. The package verifier checks the original timing report and every file hash; firmware runtime files must match the archived compiled sources byte for byte.

The same successful CI run records: 59 preserved-1.2 configurations; 4 baseline reproductions + 26 candidate cases + all 59 compatibility configurations; 14 Tool RTL fixtures; 9 Tool Python tests; 37 helper/install tests. All completed with exit 0. The packager passed 24 tests and an independent review, including installation of both channels in either order and rejection of edited runtime files.

Physical MiSTer/controller/motor tests and firmware flashing remain unvalidated. USB controller models, VID/PID and physical presence are not exposed through the standard Main core interface; the USB guides are manual and USB statistics describe observed state changes.

## Installation / instalação

Extract the complete manual ZIP to the MiSTer SD root, preserving folders. Open **SNAC+LLAPI Enhanced → Utilities → LLAPI Tool 13 Experimental**. Update All installs this separately named utility alongside the original Tool, together with the firmware companion files; run the installer script once when you want to enable the check-only service. Keep the separately named Tool 0.2 reference. The experimental package contains the firmware companion, complete corresponding build sources, original licenses, reports and manifests.

PT: extrai o ZIP completo para a raiz do cartão. A Legacy e a 1.2 continuam disponíveis dentro do core e o ficheiro anterior fica preservado. O serviço de firmware começa em verificação; a gravação precisa do modo explícito e das confirmações no ecrã.

## Downloads

- [Complete manual SD-root ZIP](LLAPI_Tool_13_Experimental_MiSTer_20261205.zip)
- [Manual ZIP SHA-256](LLAPI_Tool_13_Experimental_MiSTer_20261205.zip.sha256)
- [Published Utilities directory](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/tree/main/_SNAC%2BLLAPI%20Enhanced/_Utilities)
- [Experimental source branch](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/tree/llapi-13-experimental)
- [Preserved Tool 0.2 release](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/releases/tag/llapi-tool-v0.2-20261205)

The manual ZIP contains the RBF and its required runtime files. Copying only the RBF does not install the Linux firmware helper.

### Package hashes

| File | Bytes | SHA-256 |
|---|---:|---|
| `LLAPI_Tool_13_Experimental_MiSTer_20261205.zip` | 3,146,417 | `013ad8cbb3f07364e05a0095564eb120c9bdb2bec92bf7ef503a7f1192296e41` |
| `LLAPI-Tool-13-Experimental-20261205.zip` (Update All input) | 3,137,067 | `f903f75902078070dcfe07bf77a5ecc0902a29a4fd089ae18d77c1247870032c` |

Both real installation orders were tested with the published reference package. The old RBF remains exactly `c46510fdc6055c4bf40db40c27db2e9233c520c296a3e51bffab9103a926e346`. The installed companion passes offline verification without executing the programmer or opening USB/UART devices.
