# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_SNAC+LLAPI Enhanced`.

## Controller Lab 1.1.1

**DRAFT — PENDING_BUILD_QUALIFICATION.** The candidate source is
[`a5554d5e6657`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8),
with [CI run 48167278258](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48167278258).
The isolated diagram synthesis passed; complete simulation, FPGA fit/timing,
package qualification and remote distribution checks are still pending.
The [release draft](.github/releases/Controller-Lab-1.1.1-20261208.md)
records the exact candidate and evidence still required. The published
installation packages currently remain the qualified 1.1 release.

The planned installation remains
**SNAC+LLAPI Enhanced → Utilities → Controller Lab**, as
`Controller_Lab_20261208.rbf`. Legacy with Josh's rumble, Enhanced 1.2 and
Enhanced 1.3 EXP remain selectable inside one current core; Enhanced 1.2 is
the default. The application and OSD retain the **Controller Lab** name.

- The main screen has a static demoscene-style title and an original atlas of
  **83 controller illustrations**. Accepted LLAPI identity or a selected manual
  guide chooses the body independently of the firmware button map. Documented
  button assignments light on press and clear on release; raw inputs remain
  visible when their physical mapping is unknown.
- **Native SNAC** adds 13 explicit protocol selections: NES/Famicom, SNES,
  Mega Drive 3/6-button, Master System, PC Engine 2/6-button, Saturn digital/3D,
  Atari 2600/7800, PlayStation and Nintendo 64. Each selection chooses its
  illustration and labels. The
  [SNAC guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/SNAC.md)
  specifies the required pinout, electrical adapter and port limits.
- USER I/O has one global owner. Switching to SNAC drains and suspends both
  LLAPI hosts before the native reader starts; protocol, adapter and N64-bank
  changes use the same guarded handoff. USB slots remain independent.
- USB uses a **generic MiSTer logical-input illustration**. Main does not expose
  the physical controller model or connection status to this core. Native
  passive SNAC samples also preserve unknown presence when their protocol
  cannot prove that a controller is connected.
- **LLAPI auto PSX-N64** can request a bounded rumble exercise after fresh
  reports spanning at least 250 ms, with a notice per port. N64 requires a
  Rumble Pak. Manual tests and Stop controls remain available; USB motors are
  controlled manually through Main. **Native SNAC rumble is unavailable** in
  this revision. A request does not confirm physical motor movement.
- Both ports, normalized and native inputs, axes, statistics, calibration,
  autofire and manual rumble remain on the dashboard. The included BlisSTer
  firmware helper defaults to check-only and uses an explicit flashing
  procedure; opening the core does not flash firmware.

Current manual SD-root package (**still 1.1 while this draft is pending**):
[Controller_Lab_MiSTer_20261208.zip](.github/releases/Controller_Lab_MiSTer_20261208.zip)
([SHA-256](.github/releases/Controller_Lab_MiSTer_20261208.zip.sha256)).
The distribution workflow retains only the latest qualified Controller Lab
binary. Previous Tool/Laboratory binaries and packages remain recoverable from
git history. Update All removes obsolete files it manages when the Downloader's
`allow_delete` setting permits RBF deletion; manually copied older binaries need
removal from Utilities. Other cores and settings are preserved.

See the [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and simulated screen previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/REVISION-1.1.1.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical MiSTer, adapter, controller, rumble and firmware-programming validation
remains pending. Native SNAC is experimental. This revision retains the
640 × 480/HDMI presentation; it does not add a 15 kHz test mode, native motor/Pak
or memory-card operations, eight-signal SNAC8/DB9 transport, or a GamerPro
Advanced firmware image.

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