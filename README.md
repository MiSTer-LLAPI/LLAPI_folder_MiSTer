# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_Enhanced SNAC+LLAPI`.

## Controller Lab 1.1.2

**Compilation, simulation, all five timing categories and local package checks
passed** for source [`4a637aa818af`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/4a637aa818af22f3b36860ca75af7888395932de),
in [CI run 48278018640](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48278018640). The [release record](.github/releases/Controller-Lab-1.1.2-20261209.md) retains measured
timing, fitter resources, package hashes and validation limits.

Open **SNAC+LLAPI Enhanced → Utilities → Controller Lab**. The single binary
`Controller_Lab_20261209.rbf` includes Legacy + Josh, Enhanced 1.2 and Enhanced 1.3 EXP, with
independent per-port settings and Enhanced 1.2 as the default.

Revision 1.1.2 organizes the OSD into **Connections, Controllers,
Autofire, Analog, Rumble, Options and Firmware**. Controllers provides an
**Edit port** selector for P1/P2. Native adapter capability and USB selection
remain independent, including P2 USB with a GPA one-port adapter.
Saturn Digital and Saturn 3D have refined native casings while retaining
their existing live button zones and analog behavior.

Download the manual SD-root package:
[Controller_Lab_MiSTer_20261209.zip](.github/releases/1.1.2/Controller_Lab_MiSTer_20261209.zip)
([SHA-256](.github/releases/1.1.2/Controller_Lab_MiSTer_20261209.zip.sha256)). This second patch keeps the same dated RBF
name; identify 1.1.2 by its source receipt and binary SHA-256
`82939777ebe6668407aca6ed3a0d9639e6aa73f6a1fddcfdef7618841108caad`. The earlier 1.1.1 packages remain preserved.

The distribution workflow selects this one current Controller Lab core.
Update All updates managed files using the catalog hash; its configured
deletion policy controls cleanup of obsolete dated RBFs. The source and
compiler evidence are installed under `docs/Controller-Lab/20261209-4a637aa818af/`.

See the [Portuguese guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4a637aa818af22f3b36860ca75af7888395932de/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and native previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4a637aa818af22f3b36860ca75af7888395932de/Utilities/LLAPI-Tool/docs/REVISION-1.1.2.md)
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