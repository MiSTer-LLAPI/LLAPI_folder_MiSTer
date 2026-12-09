# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_SNAC+LLAPI Enhanced`.

## Controller Lab 1.1.1 — candidate

**DRAFT — PENDING_BUILD_QUALIFICATION.** The integrated candidate is
[`1369827e4da7`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/1369827e4da73959dff4f0b618a9ba73661ca06d)
with [CI run 48204574922](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48204574922)
in progress, started on 9 December at 01:24:31 UTC. Three added build-script
lines set `SYNTH_RESOURCE_AWARE_INFERENCE_FOR_BLOCK_RAM OFF`, retaining the
native 2048 × 5 atlas layout, RTL and assets. This attempts to recover the
automatic screen-buffer RAM implementation; the complete build must confirm it.
The preceding `ac356f` build passed simulation but failed the Fitter: its atlas
used 420 M10K and total mapped RAM was 468, yet OSD/other automatic memories
remained in logic. Its 211% failed-fit ALM summary is not valid core occupancy.
No new RBF is available. Simulation, fit/timing, package qualification and
publication for the current source remain pending. Isolated diagram synthesis
passed at 01:26:27 UTC; at 01:27:52 UTC the complete simulation was still running
the Enhanced 1.2 regression, with FPGA compilation waiting for it. The
[release draft](.github/releases/Controller-Lab-1.1.1-20261209.md) records the
exact source and evidence still required. **The published installation packages
remain the qualified 1.1 release of 8 December 2026.** Earlier cancelled candidates are historical
records, not the current build.

The planned installation remains
**SNAC+LLAPI Enhanced → Utilities → Controller Lab**, as
`Controller_Lab_20261209.rbf`. Legacy with Josh's rumble, Enhanced 1.2 and
Enhanced 1.3 EXP remain selectable inside one current core; Enhanced 1.2 is
the default. The application and OSD retain the **Controller Lab** name.

- The main screen combines the static demoscene-style title with **83 revised
  controller illustrations**: filled shells, static shading, clearer control
  rims and family-specific resting button colors. Atlas schema 2 preserves
  live-control bindings and axis descriptors. Accepted LLAPI identity or a
  manual guide chooses the picture independently of the firmware button map;
  verified buttons highlight on press and clear on release, while raw inputs
  remain available for unknown mappings.
- **LLAPI adapter** selects **BlisSTer 2P** or **GPA Advanced 1P**, independently
  of the driver revision. GPA uses the documented P1 level-shifter connection
  and Extended ACK with Enhanced. An unavailable native P2 is shaded
  and labelled, with readings and test actions blocked. Its Source choice stays
  available for independent MiSTer USB input.
- **Native SNAC** offers 13 explicit protocol selections: NES/Famicom, SNES,
  Mega Drive 3/6-button, Master System, PC Engine 2/6-button, Saturn digital/3D,
  Atari 2600/7800, PlayStation and Nintendo 64. Each selection chooses its
  illustration and labels. The selected reader and adapter determine native
  port capacity; incompatible selections release USER outputs and show
  unavailable panels. The [SNAC guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/SNAC.md)
  and [adapter guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/ADAPTERS.md)
  specify wiring and capacity. Selecting a picture does not detect a physical
  controller or certify an adapter.
- **Classic 1P** explicitly selects a single-port classic SNAC adapter,
  including NES/SNES wiring with only P1. Native P2 is shaded and unavailable;
  its serial clock remains released and no native P2 reports are published.
  Compatible NES/SNES dual wiring retains both ports through **Classic 7pin-mini**.
  The new selector uses adapter code `3` for classic protocols `0..10` only;
  PSX and N64 require their existing adapter selections. P2 can still use
  independent MiSTer USB input and USB motor tests. Port capacity is selected
  explicitly, not inferred from whether a controller appears idle or absent.
- USER I/O has one global owner. Switching to SNAC drains and suspends the
  LLAPI hosts before the native reader starts; protocol, adapter and N64-bank
  changes use the same guarded handoff. **USB slots remain independent** of
  native port limits and always use a generic MiSTer logical-input diagram.
  Main does not expose a USB model or connection signal to this core. Passive
  SNAC inputs preserve unknown presence when the protocol cannot prove it.
- **LLAPI auto PSX-N64** can request a bounded rumble exercise after qualified
  reports, with a notice per port. N64 requires a Rumble Pak. Manual tests and
  Stop remain available; USB motors use Main. Native SNAC rumble is unavailable
  in this revision, and a request does not confirm motor movement.
- Normalized/native inputs, axes, statistics, calibration, autofire and manual
  rumble remain on the dashboard for available slots. New firmware package-check,
  prepare and start actions are gated to **LLAPI / BlisSTer**. The helper keeps
  its check-only default and explicit RESET procedure; GPA and SNAC cannot start
  the BlisSTer package. Firmware mode locks the adapter selectors while allowing
  an existing session to be cancelled or acknowledge RESET release.

The shared artwork ROM retains **860,160 five-bit pixels**. Simulation reads
MEM; Quartus uses a MIF with identical decoded pixel values. A controlled
[MIF probe](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48180878353)
completed video-module synthesis in 2 min 40 s with the correct ROM. It did not
qualify the integrated core's fit, timing or resources. The prepared independent
package qualifier checks all MEM/MIF values, schema-2 metadata, original
artefacts, timing, installation and the single-core package identity; the final
positive qualification is still pending.

Previously qualified manual SD-root package (**1.1, dated 8 December; still the published download while this draft is pending**):
[Controller_Lab_MiSTer_20261208.zip](.github/releases/Controller_Lab_MiSTer_20261208.zip)
([SHA-256](.github/releases/Controller_Lab_MiSTer_20261208.zip.sha256)).
The distribution workflow retains only the latest qualified Controller Lab
binary. Previous Tool/Laboratory binaries and packages remain recoverable from
git history. Update All removes obsolete files it manages when the Downloader's
`allow_delete` setting permits RBF deletion; manually copied older binaries need
removal from Utilities. Other cores and settings are preserved.

See the [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and simulated screen previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/REVISION-1.1.1.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical MiSTer, adapter, controller, rumble and firmware-programming validation
remains pending. Native SNAC is experimental. This revision retains the
640 × 480/HDMI presentation; it does not add a 15 kHz test mode, native motor/Pak
or memory-card operations, eight-signal SNAC8/DB9 transport, a GPA firmware
image/programmer, or a language selector.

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
