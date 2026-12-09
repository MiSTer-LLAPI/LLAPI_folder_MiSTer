# Controller Lab 1.1.2 — 9 December 2026

**Build and local package qualification passed.** The simulation, diagram
synthesis and complete FPGA jobs passed in [CI run 48278018640](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48278018640) for
source [`4a637aa818af22f3b36860ca75af7888395932de`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/4a637aa818af22f3b36860ca75af7888395932de).
The recorded original reports qualify these exact bytes. This record covers
the build and package; remote publication and physical hardware results are
tracked separately.

## Changes

- Seven OSD pages: Connections, Controllers, Autofire, Analog, Rumble,
  Options and Firmware. Main-menu tests and system sections are clearly separated.
- Controllers has an Edit port selector for P1/P2. Their saved settings stay
  independent; a one-port native adapter still permits USB on the other slot.
- Existing option bits, firmware interlocks and Cancel remain intact.
- Saturn Digital has a more compact casing; Saturn 3D has a distinct rounded
  body and clearer analog surround. Live control zones, bindings, axes and
  atlas capacity are preserved.

See the [source revision notes](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4a637aa818af22f3b36860ca75af7888395932de/Utilities/LLAPI-Tool/docs/REVISION-1.1.2.md),
[Portuguese guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4a637aa818af22f3b36860ca75af7888395932de/Utilities/LLAPI-Tool/README.pt.md) and
[native Saturn comparison](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4a637aa818af22f3b36860ca75af7888395932de/Utilities/LLAPI-Tool/docs/controller-art-saturn-before-after.png).

## Files and identity

The original CI binary is `Controller_Lab_4a637aa818af.rbf`. The installation path is
`_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_20261209.rbf`. Version **1.1.2**, source `4a637aa818af22f3b36860ca75af7888395932de` and manifest schema 3
are retained in both packages. Installed evidence is under
`docs/Controller-Lab/20261209-4a637aa818af/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Controller_Lab_20261209.rbf` | 4,312,988 | `82939777ebe6668407aca6ed3a0d9639e6aa73f6a1fddcfdef7618841108caad` |
| [Update All package](../Controller-Lab-1.1.2-20261209.zip) | 6,154,760 | `ce0446e2880cde3737bee46883e9a3bda26337d0156c71ceec76e1e4962c0e8c` |
| [Manual SD-root package](1.1.2/Controller_Lab_MiSTer_20261209.zip) | 6,164,174 | `3987e604c06bcc1bdbab192849b77aa57e57ab9f2ec0dd0e59e535b97cabd7f7` |

This is a second patch with the same dated RBF name. The binary hash and
source receipt distinguish it from 1.1.1. The earlier updater and manual ZIPs
remain preserved. Fresh staging was verified without relaxing the installer's
same-name conflict checks.

## Measured build results

| Timing category | Worst slack (ns) |
| --- | ---: |
| setup | +0.306 |
| hold | +0.081 |
| recovery | +4.359 |
| removal | +0.470 |
| minimum pulse width | +1.122 |

| Fitter resource | Measured result |
| --- | --- |
| Logic utilization (in ALMs) | 37,210 / 41,910 ( 89 % ) |
| Total registers | 33081 |
| Total block memory bits | 4,727,552 / 5,662,720 ( 83 % ) |
| Total RAM Blocks | 479 / 553 ( 87 % ) |
| Total DSP Blocks | 36 / 112 ( 32 % ) |

The [validation record](Controller-Lab-1.1.2-20261209.validation.json)
contains the original receipt, source/archive checks, artifact digests,
simulation evidence, timing reparse and package/fresh-staging verification.

**Physical MiSTer, adapter, controller, rumble movement and firmware-programming
validation remain pending for this build.** Native SNAC retains its documented
experimental limits. Loading or installing the core does not flash BlisSTer;
its firmware companion retains the separate check-only default and explicit
flashing procedure. A 15 kHz test mode and GPA firmware image are not included.
