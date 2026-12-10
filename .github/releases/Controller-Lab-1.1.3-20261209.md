# Controller Lab 1.1.3 — 9 December 2026

**Build and local package qualification passed.** The simulation, diagram
synthesis and complete FPGA jobs passed in [CI run 48329746538](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48329746538) for
source [`b1b12bb6d4f5fa47a94aea1ed0a31580387a1526`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526).
The recorded original reports qualify these exact bytes. This record covers
the build and package; remote publication and physical hardware results are
tracked separately.

## Changes

- The main menu exposes **User port mode**, **P1 input** and **P2 input**
  directly beneath **USB / LLAPI / SNAC**. Each slot names its actual native
  source (LLAPI or SNAC), with **USB (MiSTer)** as the independent alternative.
- Explicit submenus retain the complete settings: **LLAPI / SNAC setup**,
  **Controller settings**, **Autofire tests**, **Analog calibration**,
  **Rumble tests**, **General options** and **BlisSTer firmware**.
- The dashboard header identifies the selected P1/P2 sources. LLAPI
  controller-insertion guidance uses **INSERT CONTROLLER** for its waiting
  state. The header no longer advertises USB as though it were selected.
- Controller settings retains Edit port for P1/P2 and their independent
  saved values. A one-port native adapter still permits USB on the other slot;
  unavailable native inputs are identified in the main menu.
- Existing option bits, firmware interlocks and Cancel remain intact.
- The N64 drawing has a longer central grip, shorter outer grips and an
  octagonal stick gate. Its relocated controls retain all fourteen button
  roles and ST-X/ST-Y. The SNES casing now carries the SNES label above
  Select/Start: 37 static texels changed relative to the seed 2 base. All
  other 83 slots (including N64 and accepted Saturn Digital/3D), metadata
  and control zones remain identical to that base; atlas capacity is unchanged.
- The initial seed 1 build was rejected for HDMI scaler setup slack of
  -0.023 ns. This reviewed replacement uses fitter seed 2 without changing
  RTL, clocks or timing constraints; the subsequent SNES label changes only
  static artwork. All five timing gates remain
  mandatory.

See the [source revision notes](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/docs/REVISION-1.1.3.md),
[Portuguese guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/README.pt.md) and
[main-menu preview](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/docs/osd-main.png).

## Files and identity

The original CI binary is `Controller_Lab_b1b12bb6d4f5.rbf`. The installation path is
`_Enhanced SNAC+LLAPI/_Utilities/Controller_Lab_20261209.rbf`. Version **1.1.3**, source `b1b12bb6d4f5fa47a94aea1ed0a31580387a1526` and manifest schema 3
are retained in both packages. Installed evidence is under
`docs/Controller-Lab/20261209-b1b12bb6d4f5/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Controller_Lab_20261209.rbf` | 4,338,372 | `f0407ea4125a1ad7d044853d3c6dd37bf29974bf36bf97fb50b6f59a7ac989cb` |
| [Update All package](../Controller-Lab-1.1.3-20261209.zip) | 6,510,083 | `e533d8298956a2e47e742fe1db32d17f865afac49d938f087c9de0c5cade7e23` |
| [Manual SD-root package](1.1.3/Controller_Lab_MiSTer_20261209.zip) | 6,519,488 | `92354876750282fd4ec416b79e37fca5d1535aaea70e4d5cd3887dd7ce540c56` |

This revision shares the dated RBF name with 1.1.1 and 1.1.2. Its binary hash
and source receipt identify the new build. Both earlier updater/manual ZIPs
and all four checksum sidecars remain byte-identical to the reviewed
distribution base. Fresh staging was verified without relaxing the
installer's same-name conflict checks.

## Distribution directory compatibility

This package uses the current `_Enhanced SNAC+LLAPI` public directory introduced
by distribution PR 28. The FPGA binary, original build receipt and staged source
archive are unchanged from the successful CI above. Only the installed firmware
companion's Python `CORE_PREFIX` literal is relocated during packaging, from the
historical directory to the current directory. The packager requires the exact
original and derived SHA-256 values and records the derivation in the companion
manifest. All other companion source files are preserved; generated manifests
record the relocated paths and hashes. Historical release archives are unchanged.

## Measured build results

| Timing category | Worst slack (ns) |
| --- | ---: |
| setup | +0.262 |
| hold | +0.006 |
| recovery | +3.829 |
| removal | +0.431 |
| minimum pulse width | +1.122 |

| Fitter resource | Measured result |
| --- | --- |
| Logic utilization (in ALMs) | 37,438 / 41,910 ( 89 % ) |
| Total registers | 33101 |
| Total block memory bits | 4,727,552 / 5,662,720 ( 83 % ) |
| Total RAM Blocks | 479 / 553 ( 87 % ) |
| Total DSP Blocks | 36 / 112 ( 32 % ) |

The [validation record](Controller-Lab-1.1.3-20261209.validation.json)
contains the original receipt, source/archive checks, artifact digests,
simulation evidence, timing reparse and package/fresh-staging verification.

**Physical MiSTer, adapter, controller, rumble movement and firmware-programming
validation remain pending for this build.** Native SNAC retains its documented
experimental limits. Loading or installing the core does not flash BlisSTer;
its firmware companion retains the separate check-only default and explicit
flashing procedure. A 15 kHz test mode and GPA firmware image are not included.
