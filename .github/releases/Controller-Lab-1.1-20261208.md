# Controller Lab 1.1 — 8 December 2026

**Qualified build and installation packages.** The final simulation and FPGA
jobs passed for the exact source below. Both ZIPs passed source, binary,
original timing-report, installation and migration checks. Physical MiSTer,
controller and rumble validation remains pending.

## Release identity

| Item | Value |
| --- | --- |
| Application / OSD | Controller Lab 1.1 |
| Source repository | [MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced) |
| Exact source | [`4e80a346044b136647719af0756f32600198580b`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/4e80a346044b136647719af0756f32600198580b) |
| Source branch | `controller-lab` |
| CI run | [48071867893](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48071867893) |
| Distribution channel | `controller_lab`; schema 3; project `Controller Lab`; version `1.1` |
| Menu RBF | `_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_20261208.rbf` |
| Original CI binary | `Controller_Lab_4e80a346044b.rbf` |
| Distribution archive | `.github/Controller-Lab-20261208.zip` |
| Manual SD-root archive | `.github/releases/Controller_Lab_MiSTer_20261208.zip` |
| Evidence directory | `docs/Controller-Lab/20261208-4e80a346044b/` |
| Original source archive | `LLAPITest-sources.tar.gz` |
| Physical hardware validation | Pending: controllers, adapter, rumble and firmware programming |

The two ZIPs serve different installation paths and contain the same one RBF.
The manual ZIP includes `Controller_Lab_MANIFEST.json` and
`Controller_Lab_README.txt`, with the manifest recording revision 1.1, the exact
source commit and the size and SHA-256 of every other member. The Quartus
project and timing report retain the internal names `LLAPITest` and
`LLAPITest.sta.rpt`.

## What changed

The application, OSD and build definition now use **Controller Lab 1.1**.
The distribution update replaces older Tool/Laboratory entries with
a single current binary. **Legacy + Josh**,
**Enhanced 1.2** and **Enhanced 1.3 EXP** remain independent per-port choices
inside it, with Enhanced 1.2 selected by default. The preserved Legacy and 1.2
driver sources retain their original fixed hashes.

Automatic LLAPI guides follow accepted controller reports. A newly observed
identity or a real loss/reconnect session expires the previous manual guide
and returns the setting to Auto. Deliberate OSD, firmware and driver pauses
preserve the guide. Drawing highlights follow the documented button and axis
mapping, clear on release or invalid data, and expose additional inputs in a
32-bit activity strip. Unknown or conflicting mappings use an interactive raw
diagram. With the firmware map set to Unknown, automatic mapped guides use
only complete mappings that agree in the pinned 3.x and 4.x references.

USB uses **one generic two-stick diagram** with MiSTer Main's logical input
assignments. Old branded guide selections are ignored for USB, and LLAPI-only
settings are disabled for the USB slot. Main does not expose a USB device
name, VID/PID, plug/unplug event or rumble capability to this core. An idle
slot or a selected diagram therefore cannot be reported as a detected model.
USB rumble remains an explicit test through Main.

Both ports remain on the main dashboard with raw buttons and axes, link
measurements, autofire, calibration and rumble results. The firmware OSD action
masks follow the ordering parsed by official Main.

## Automatic PSX/N64 rumble

**Auto PSX-N64 test** is On by default for LLAPI. Fresh reports identifying a
supported PSX analog/DualShock or N64 controller over at least 250 ms can
request one rumble exercise lasting at most 250 ms of host time. A per-port
notice remains visible for about three seconds. Enhanced tests use raw
duration `08` and level `20`; manual tests retain the operator's presets.
Legacy continues to use Josh's finite-jolt requests.

N64 needs a physical **Rumble Pak**. The notice says a test was requested; the
protocol does not confirm motor movement or accessory presence. PSX digital
ID 65, unknown identities, USB inputs and manually selected PSX/N64 guides
cannot start this automatic test. PSX digital/analog/pressure mode changes
share one identity and do not replay it. Brief faults, intentional pauses,
manual testing, Stop and a busy engine cannot cause repeated automatic
retries. A different controller family or at least 500 ms of actually
observed link loss can establish a new session. Two same-family controllers
exchanged without an observed gap remain indistinguishable.

Use **Rumble → Auto PSX-N64 test → Off** to disable automatic tests. The
existing per-port manual tests and **Stop Both** remain available.

Stop or manual Test on a port with no observed session, including after a
qualified disconnection, no longer suppresses the first automatic test of a
newly connected PSX/N64 controller. An established session stays consumed
across intentional pauses, even if a transient ID was seen before the pause.

## Installation and migration

The distribution workflow installs this RBF under
**SNAC+LLAPI Enhanced → Utilities → Controller Lab**. It replaces the old
LLAPI Tool/Laboratory assembly and installation steps with the current
Controller Lab package. Old release bytes remain available in git history.

For manual installation, download
[Controller_Lab_MiSTer_20261208.zip](Controller_Lab_MiSTer_20261208.zip)
and its [SHA-256 sidecar](Controller_Lab_MiSTer_20261208.zip.sha256).

The Downloader removes obsolete paths that it previously managed when
`allow_delete` is `ALL` or `OLD_RBF`; `NONE` keeps them. Manually copied files
are not owned by that managed-file record. When installing the manual ZIP,
extract it at the MiSTer SD root and remove only these dated predecessors
from the same Utilities folder:

- `LLAPI_Tool_YYYYMMDD.rbf`
- `LLAPI_Tool_13_Experimental_YYYYMMDD.rbf`
- `LLAPI_Laboratory_YYYYMMDD.rbf`
- `LLAPI_Laboratory_13_Experimental_YYYYMMDD.rbf`
- older `Controller_Lab_YYYYMMDD.rbf`

Keep the current `Controller_Lab_20261208.rbf`, unrelated cores and settings.
Extraction alone cannot remove older manually installed names. See the
[package contract](../llapi_tool_package_README.md) for managed-file handling,
conflict checks and the Downloader source references.

The BlisSTer firmware companion keeps its compatible runtime directory
`LLAPITool/Firmware/` and installer
`Scripts/llapi_tool_firmware_install.sh`. Its manifest is **Controller Lab
Firmware**, accepting the current and historical core names. It defaults to
check-only and uses the pinned **BlisSTer 3.0.034.1** image; loading a core or
checking the package does not flash a device. This is not a GamerPro Advanced
firmware package. See the
[firmware procedure](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/firmware/README.md).

## Build qualification

The checks below concern the original CI evidence and local package staging.
Local package validation does not establish that the remote distribution
branch or Update All database has been updated; those must be checked after
publication and reported separately. The complete [local validation record](Controller-Lab-1.1-20261208.validation.json) preserves this pre-publication scope.

| Check | Result from original CI evidence or local staging |
| --- | --- |
| Simulation job | Success in [run 48071867893](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48071867893) |
| FPGA job / compile exit | Success; job `147505311860`; `compile_exit=0`; `timing_exit=0` |
| Fitter status | Successful; Cyclone V `5CSEBA6U23I7`; final timing models |
| Fitter resources (ALMs / registers / memory / DSP / PLLs) | 36,566 / 41,910 ALMs (87%); 29,023 registers; 383,744 / 5,662,720 memory bits; 51 / 553 RAM blocks; 34 / 112 DSP blocks; 3 / 6 PLLs |
| Quartus actual version | `Version 20.1.1 Build 720 11/11/2020 SJ Lite Edition`; required Lite 20.1.1 Build 720 |
| MiSTer template | Required `d6324f239f43d3b357ddcd82326e10533e32af6e` |
| Clean source identity | PASS: project `Controller Lab`, version `1.1`, exact source `4e80a346044b136647719af0756f32600198580b`, `source_dirty=false`, matching template and all 121 archived source files |
| Multicorner timing acceptance | PASS: accepted receipt and independent original-report parse; all five categories finite and nonnegative at all four corners |
| Setup worst slack | +0.006 ns |
| Hold worst slack | +0.078 ns |
| Recovery worst slack | +3.760 ns |
| Removal worst slack | +0.517 ns |
| Minimum pulse-width worst slack | +1.122 ns |
| Timing corners / original report | Four: Slow/Fast at 1100 mV, each at 100 C and -40 C; original `LLAPITest.sta.rpt` SHA-256 `49b8dce1258d88980504715e69e324f90a6073f2d15fa364599d3c3ff807d123` verified |
| RBF byte count | 3194800 |
| RBF SHA-256 | `aa060652e63966f49108b51c88b23933fddb59e0381173affdccd2f11c46aca7` |
| Distribution ZIP SHA-256 | `917a2e8cb0481d8c2716b0f4b9f35134b13e3b7cfba2dc3287795ff7ff107413` |
| Manual ZIP SHA-256 | `4a0249625fab018cf42832c3830967dc5de3d0d211593fd3dea0cf6e774487fa` |
| Source archive SHA-256 | `e5a5182d73c0446d53652dff6f856179752d37ddefbfdfd6766e528ad739c0f7` |
| Local installation / SD ZIP / generated database verification | PASS: real historical Laboratory migration; check-only makes no writes; repeat install makes no rewrites; unrelated files preserved; one current RBF; all 66 manual ZIP members verified; local database size `3194800` and MD5 `0ea2f09ce6568c4ec829aee0d5830377` |
| Physical MiSTer/controller/rumble/flashing checks | Pending; separate from compilation and simulation |

Publication requires the successful simulation and FPGA jobs for the exact
source commit, a clean build receipt, preserved driver hashes, and an
independent parse of the original report confirming nonnegative finite setup,
hold, recovery, removal and pulse-width slack at every reported corner. The
manifest version alone does not qualify a binary. A passing build cannot
establish physical controller compatibility or confirm that a motor moved.

The minimum setup margin is **0.006 ns**, on the HDMI scaler path
`ascal|o_hacc_next[5]` to `ascal|o_hacc_next[9]` in the Slow 1100 mV -40 C
model. The core clock domain has a worst setup margin of 1.773 ns. These are
compiler timing results for this exact placement, not hardware measurements.

The original Actions ZIPs were verified before extraction: FPGA artifact
`16177255374`, SHA-256 `8330411643ed3c91d5d57521a68263ff1255f50244fb3f041cb8be91df5f4670`;
simulation artifact `16173381973`, SHA-256
`9dbc21c766edcccc6634fe73aba8ef6f0110e58fb94ebbd54765ba6b5ac518cd`.
Both identify the same final source commit. The packages retain every original
FPGA artifact byte and include the matching simulation logs.

## Further details and screen previews

- [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/README.pt.md)
- [Revision 1.1 tests, dashboard and rumble notices](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/docs/REVISION-1.1.md)
- [OSD preview provenance](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/docs/OSD_PREVIEWS.md)
- [USB input contract](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/docs/usb-input-contract.md)
- [Cable/profile coverage](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/docs/CABLE_PROFILE_COVERAGE.md)

Dashboard images are raster captures from the real renderer driven by
synthetic testbench inputs; OSD images are configuration-derived previews
using Main's font. They are not photographs of connected controllers. This
revision keeps the existing HDMI-oriented video mode and does not add SNAC
transactions or a 15 kHz test mode.
