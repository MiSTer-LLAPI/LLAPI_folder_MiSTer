# Jaguar LLAPI — eight controller profiles — Enhanced Experimental

Both Single and Dual RBFs in this package were compiled from commit `243a28de9dd2d75f96528f3336bac78291ad2e0d`.
The maintainer authorized experimental distribution of both variants. **Neither
build is accepted as stable.** Actual timing/CDC receipts remain unchanged and
physical MiSTer, adapter, firmware and controller validation is still pending.

## Installation

After this package is published through the LLAPI database, Update All installs
both variants under `_SNAC+LLAPI Enhanced/_Experimental`:

| File | Hardware |
|---|---|
| `Jaguar_LLAPI_Single_Experimental_20261203.rbf` | Single SDRAM |
| `Jaguar_LLAPI_DS_Experimental_20261203.rbf` | Dual SDRAM |

For manual testing, copy the matching RBF from this ZIP to that folder. This
package's existence by itself is not confirmation of Update All publication.

## Eight automatic controller profiles

Both variants use the exact Enhanced driver **1.2** and compile-time **profile3**.
The controller identity selects its mapping automatically and independently for
each physical port; users do not select a physical controller profile in a menu.

| Controller | Type ID | Jaguar numeric keypad |
|---|---:|---|
| Coleco | 1 | Twelve keys |
| Atari7800 | 4 | Same-player USB/keyboard/Numstick complement |
| Atari5200 | 6 | Twelve keys |
| Jaguar | 11 | Twelve keys |
| Intellivision | 14 | Twelve keys; Clear/Enter map to */# |
| Coleco SAC | 34 | Twelve keys |
| Atari keypad | 43 | Twelve keys; USB supplies directions/actions |
| SNES NTT Data | 47 | Twelve common keys |

Atari7800 is the new eighth type. Its two action buttons and HAT supply Jaguar
A/B and directions; missing C/Option/Pause and keypad functions retain the
documented same-player complements. A connected Atari7800 does not suppress
Numstick as though it had a keypad. A released LLAPI-owned input is released;
USB does not keep a physical LLAPI button held. Disconnects invalidate ownership.

Atari5200/Intellivision axis calibration remains provisional until captured from
real adapters/controllers. SAC spinner and NTT-specific . / C / End functions
are not mapped to extra Jaguar controls. Ordinary SNES and Famicom NTT are not
aliases of SNES NTT Data. Exact mappings and limits are in
`source/CONTROLLER_PROFILES.md`.

**Controller Guide integration is still pending.** It is intended as an
informational overview. These binaries preserve the existing menu/autofire;
LLAPI owns USER_IO and therefore JagLink is unavailable. The Enhanced folder
name does not add SNAC support to this Jaguar build.

## Actual validation

| Timing category | Single SDRAM | Dual SDRAM |
|---|---:|---:|
| Setup | -11.687 ns | -11.025 ns |
| Hold | +0.240 ns | +0.218 ns |
| Recovery | +2.007 ns | +1.419 ns |
| Removal | +0.730 ns | +0.907 ns |
| Minimum pulse width | +0.427 ns | +0.427 ns |

Full-core setup timing fails. All original STA, fitter and synthesis reports,
including the retained top-50 paths, are preserved for review. These binaries
must not be described as having closed timing for the LLAPI integration.

Full-core CDC validation is **incomplete**: both reporters stop at
`no explicit clock-uncertainty point for 0/request->request_meta`. They record
zero measured data paths and a null maximum data delay. That is neither a
measured violation of the 8ns data bound nor evidence that full-core CDC passed.

The separate small fitted CDC fixture passed with Quartus across eight operating
conditions: 50 data paths per condition, maximum 2.290ns. That result belongs to
the isolated fixture and is distinct from the full Jaguar builds. Its original
receipts are under `evidence/cdc-toolchain/`.

Source and functional checks passed in Actions, including the eight profiles,
USB ownership, Atari7800 Numstick behavior, complete real serial reports and
coherent clock-domain transfer. Synthetic tests do not establish controller or
board compatibility. All physical testing remains pending.

## Provenance

- Source: [commit `243a28de9dd2d75f96528f3336bac78291ad2e0d`](https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/tree/243a28de9dd2d75f96528f3336bac78291ad2e0d).
- Build: [Actions run 47082542982, attempt1](https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/actions/runs/47082542982).
- Original evidence: `evidence/single/` and `evidence/dual/`.
- Licence and source documentation: `LICENSE` and `source/`.
- Artifact identities and ZIP digests: `SOURCE.json`.
- Every payload size and SHA256: `MANIFEST.json`.

The independently verified source/report inventories are: single: 281 source hashes and 117 report hashes; dual: 281 source hashes and 117 report hashes. They were
checked against the pinned source and original archives, together with every
extracted byte and inventory, RBF and API artifact ZIP digest. Original BUILD receipts still say `candidate_accepted=false` and
`publication=not_performed`, describing the build stage. Experimental packaging
does not change those results. Each RBF occurs once in this ZIP; all original
nonbinary reports, logs, settings and receipts are retained byte for byte.
This package contains no games, BIOS or controller firmware.
