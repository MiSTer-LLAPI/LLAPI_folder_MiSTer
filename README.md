# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_Enhanced SNAC+LLAPI`.

## Audio Lab 0.3.0 (experimental)

Run Update All with LLAPI enabled, then open **Scripts → Audio Lab**. Includes MOD, General MIDI, MT32-Pi, five-band EQ, Demo Info (F7), reSIDfp HQ/Fast and SIDLite (Single, Dual and Triple SID). Start with **Demos → SID Tests**; use SIDLite first and compare HQ/Fast. GeneralUser GS 2.0.3 is supplied with its original license and will not overwrite an existing bank. **Scripts → MT32 ARM Test** is an independent offline diagnostic, not yet an integrated synthesizer; supply your own ROMs for actual synthesis. No third-party copyrighted songs or commercial ROMs are included. Hardware testing is pending. The FPGA binary is unchanged from the qualified 0.2.0 release.

[Manual SD package](.github/Audio-Lab-0.3.0-20261211.zip?raw=1) | [Extras: SF2, SID tests and MT-32 diagnostic](.github/Audio-Lab-Extras-20261211.zip?raw=1) | [Release record](.github/releases/Audio-Lab-0.3.0-20261211.md)

## Memory Lab 0.8 RC1 (experimental)

Open **Enhanced SNAC+LLAPI > Utilities** and select the dated core matching the installed hardware:

| Menu core | Approved file | Hardware restriction |
| --- | --- | --- |
| Memory Lab Single RAM | `Memory_Lab_Single_RAM_v0.8_RC1_20261211.rbf` | VGA/HDMI, primary SDRAM only. Never load with a second SDRAM physically installed on the shared GPIO. |
| Memory Lab Dual RAM | `Memory_Lab_Dual_RAM_v0.8_RC1_20261211.rbf` | HDMI, Dual RAM. Never load with an analog I/O board occupying the shared GPIO. |

Both files are byte-identical to their original qualified 0.8 RC1 CI binaries. Only the catalogue names changed; the original date, archives, source and qualification evidence remain. The 0.7 RC1 executable is retired from the active catalogue; its original package and evidence remain archived. Update All cleanup on an individual SD card depends on the downloader's deletion policy. No physical validation is claimed.

## Controller Lab 1.1.3

**Compilation, simulation, all five timing categories and local package checks
passed** for source [`b1b12bb6d4f5`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526),
in [CI run 48329746538](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48329746538). The [release record](.github/releases/Controller-Lab-1.1.3-20261209.md) retains measured
timing, fitter resources, package hashes and validation limits.

Open **Enhanced SNAC+LLAPI → Utilities → Controller Lab**. The single binary
`Controller_Lab_20261209.rbf` includes Legacy + Josh, Enhanced 1.2 and Enhanced 1.3 EXP, with
independent per-port settings and Enhanced 1.2 as the default.

Revision 1.1.3 puts **User port mode**, **P1 input** and **P2 input**
directly in the main menu, beneath **USB / LLAPI / SNAC**. Select LLAPI or
SNAC for the shared native connector, then native input or **USB (MiSTer)**
independently for each slot. P2 USB remains available with a one-port adapter.
The dashboard header reports the selected P1/P2 sources, and LLAPI waiting
guidance explicitly says **INSERT CONTROLLER**.

Complete settings remain under **LLAPI / SNAC setup**, **Controller settings**,
**Autofire tests**, **Analog calibration**, **Rumble tests**, **General options**
and **BlisSTer firmware**. Controller settings retains the **Edit port** selector
and independent saved P1/P2 values. The N64 drawing gains a longer central
grip and an octagonal stick gate, with its existing button roles and axes.
The SNES casing adds the SNES label above Select/Start (37 static texels).
All other 83 atlas slots, including N64 and Saturn Digital/3D, are unchanged
relative to the seed 2 base; control zones and metadata are preserved.

Download the manual SD-root package:
[Controller_Lab_MiSTer_20261209.zip](.github/releases/1.1.3/Controller_Lab_MiSTer_20261209.zip)
([SHA-256](.github/releases/1.1.3/Controller_Lab_MiSTer_20261209.zip.sha256)). This patch keeps the same dated RBF
name; identify 1.1.3 by its source receipt and binary SHA-256
`f0407ea4125a1ad7d044853d3c6dd37bf29974bf36bf97fb50b6f59a7ac989cb`. The earlier 1.1.1 and 1.1.2 packages and checksum
sidecars remain preserved.

The manual package and firmware companion use the current **Enhanced SNAC+LLAPI**
directory. The companion's path-only packaging adjustment is recorded in its
manifest; the FPGA binary, original receipt and source archive retain their
qualified CI identity.

The distribution workflow selects this one current Controller Lab core.
Update All updates managed files using the catalog hash; its configured
deletion policy controls cleanup of obsolete dated RBFs. The source and
compiler evidence are installed under `docs/Controller-Lab/20261209-b1b12bb6d4f5/`.

See the [Portuguese guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and native previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/docs/REVISION-1.1.3.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical controller/adapter, rumble movement and firmware-programming
validation remain pending for this build. Native SNAC remains experimental;
USB uses Main's generic logical controls. Firmware programming remains a
separate explicit operation. A 15 kHz test mode and GPA firmware image are
not included.

## Experimental controller profiles

See the [current controller coverage and SNES NTT variants](docs/LLAPI-Controller-Profiles-Catalog/README.pt.md) for the shared profiles, current menu names and experimental limitations.

## Experimental console refresh (LLAPI 1.2)

The reviewed SMS, ColecoVision, Astrocade, Vectrex and GX4000 refresh packages target `_Enhanced SNAC+LLAPI/_Experimental` and retain the existing classic and controller-profile builds.

| Core | Experimental menu file | Reviewed source and build |
| --- | --- | --- |
| SMS | `SMS_LLAPI12_Experimental_20261204.rbf` | [Source b61fec67](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/b61fec67b3fb359f96d1980230220e3f63658da4), [run 47425547408](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408) |
| ColecoVision | `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf` | [Source 1525e351](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1), [run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699) |
| Astrocade | `Astrocade_LLAPI12_Experimental_20261205.rbf` | [Source 8eb049ed](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/commit/8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0), [run 47446201549](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/actions/runs/47446201549) |
| Vectrex | `Vectrex_LLAPI12_Experimental_20261205.rbf` | [Source 1c6f95dd](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/commit/1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd), [run 47503534298](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/actions/runs/47503534298) |
| GX4000 | `GX4000_LLAPI12_Experimental_20261205.mgl` | [Source f379c20d](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/commit/f379c20de4630031ba55635d766306dd2891df76), [run 47522102254](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/actions/runs/47522102254) |

Open the GX4000 `.mgl` to apply the GX4000 model after saved settings; games stay in `games/Amstrad`, with a separate `GX4000_LLAPI12_Experimental` configuration. Direct RBF launch uses its saved model setting. This release pins upstream `665977e7`; three later CRO/OSD commits through `c3512377`, including corrections for valid padded/odd-length cartridges, remain for a subsequent update. See the [complete GX4000 scope and launch notes](.github/console_refresh_README.pt.md).

All five passed compilation and the five timing categories with Quartus 17.0.2 Build 602 Lite Edition. Physical CDC and hardware validation remain pending; no build is declared stable. The [package contract and original evidence](.github/console_refresh_README.pt.md) document the exact upstream revisions, source hashes, reports and limitations.

#### List of Tags that you may use with the Downloader and the 'Custom Download Filters' feature.

ALL_TAGS_GO_HERE