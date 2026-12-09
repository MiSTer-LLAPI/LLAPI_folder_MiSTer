# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_SNAC+LLAPI Enhanced`.

## Controller Lab 1.1.1

**Compilation, simulation, all five timing categories and local installation
and migration checks passed.** The source is
[`41089ed65db3`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/41089ed65db38fa9b6977198ce5862eeb06f6c1d),
with [CI run 48258382272](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48258382272).
The [release record](.github/releases/Controller-Lab-1.1.1-20261209.md)
records the measured build results, exact package hashes and validation limits.
**Published in Update All** by [distribution run 48270226441](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/actions/runs/48270226441);
the active catalogue and downloaded release bytes passed all 23 publication checks.

Controller Lab replaces the LLAPI Tool / LLAPI Laboratory names in the
application and OSD. The distribution workflow installs its single current core under
**SNAC+LLAPI Enhanced → Utilities → Controller Lab**, as
`Controller_Lab_20261209.rbf`. Legacy with Josh's rumble, Enhanced 1.2 and
Enhanced 1.3 EXP remain selectable independently for each port inside that
same core; Enhanced 1.2 is the default.

Revision 1.1.1 adds rounded casings and discreet contours across the 83
controller illustrations, preserving their live control zones and atlas capacity.
LLAPI adapter selection distinguishes **BlisSTer 2P** from **GPA Advanced 1P**;
native SNAC includes an explicit **Classic 1P** choice. An unavailable native
P2 is shaded and shows no stale controls or tests, while choosing USB for that
slot remains independent. The native SNAC readers retain their experimental
status and documented protocol limits.

- LLAPI Auto guides follow accepted controller IDs. A new identity or observed
  reconnect expires the previous manual guide; intentional OSD, driver and
  firmware pauses preserve it.
- Button drawings light on press and clear on release. Additional bits remain
  visible in the 32-bit activity strip. An unknown mapping keeps the
  recognized controller illustration and exposes its inputs through raw indicators.
- USB always uses a generic two-stick diagram and Main's logical controls.
  Main does not provide controller identity or physical connection status to
  this core, so no USB brand or detected model is claimed.
- **Auto PSX-N64 test** starts On for LLAPI. Fresh reports spanning at least
  250 ms can request one bounded rumble exercise and show a notice per port.
  N64 requires a Rumble Pak. The notice reports a request, without claiming
  physical motor or accessory detection. USB rumble remains manual, and the
  OSD includes automatic-test Off and Stop controls.
  Stop on a port with no observed session no longer suppresses its next
  controller's first automatic test.
- The main dashboard retains both ports, raw inputs, axes, link counters,
  autofire and manual rumble tests. The included BlisSTer firmware helper
  defaults to check-only; loading the core does not flash firmware.

Download the manual SD-root package:
[Controller_Lab_MiSTer_20261209.zip](.github/releases/Controller_Lab_MiSTer_20261209.zip)
([SHA-256](.github/releases/Controller_Lab_MiSTer_20261209.zip.sha256)).
The periodic distribution workflow installs only the latest Controller Lab binary.
Previous Tool/Laboratory binaries and packages remain recoverable from git history.
Update All removes obsolete
files it manages when the Downloader's `allow_delete` setting permits RBF
deletion; manually copied older binaries need removal from the Utilities
folder. Other cores and settings are preserved.

See the [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/41089ed65db38fa9b6977198ce5862eeb06f6c1d/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and simulated screen previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/41089ed65db38fa9b6977198ce5862eeb06f6c1d/Utilities/LLAPI-Tool/docs/REVISION-1.1.1.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical MiSTer, controller, rumble and firmware-programming validation remains
pending. Native SNAC support is experimental and limited to the documented
readers. A 15 kHz test mode and a GamerPro Advanced firmware image are not included.

## Experimental controller profiles

See the [current controller coverage and SNES NTT variants](docs/LLAPI-Controller-Profiles-Catalog/README.pt.md) for the shared profiles, current menu names and experimental limitations.

## Experimental console refresh (LLAPI 1.2)

The reviewed SMS, ColecoVision, Astrocade, Vectrex and GX4000 refresh packages target `_SNAC+LLAPI Enhanced/_Experimental` and retain the existing classic and controller-profile builds.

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