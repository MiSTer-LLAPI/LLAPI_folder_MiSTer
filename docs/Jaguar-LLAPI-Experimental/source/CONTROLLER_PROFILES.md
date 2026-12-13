# Jaguar LLAPI controller profiles

## Status and scope

This document defines the three approved implementation phases for
`PROFILE=3` and the scoped Atari 7800 extension of 3 December 2026. It records
the selected input contracts, including the assumptions
that still require physical captures. Source changes and synthetic simulations
do not establish an accepted RBF, routed timing, or hardware compatibility.
All physical controller checks below remain pending.

The protocol remains LLAPI Enhanced 1.2. The work concerns digital Jaguar
inputs, including conversion of selected controller axes into directions. SAC
spinner/rotary support, NTT extra-key functions and new overclock settings are
outside these phases. The adapter's firmware, EEPROM and mapping settings are
not changed by these profiles.

## Roadmap

| Phase | Deliverable | Gate before progressing |
|---|---|---|
| 1 | Jaguar, SNES NTT, Coleco and Coleco SAC digital decoding | Independent single-button, keypad, HAT, unsupported-type and serial/snapshot checks pass |
| 2 | Atari 5200 and Intellivision with explicit axis conversion | Axis boundary, orientation, release and type-change checks pass; unresolved hardware contracts remain labelled experimental |
| 3 | Same-player USB complements, Atari keypad mode and LLAPI keypad priority over Numstick | Composition, coherent metadata transfer, player swap, both ports, invalidation and Numstick arbitration checks pass |
| 4 | Atari 7800 from the cropped row above the seven keypad controllers | Two-button/HAT decoding, missing-function USB composition and independent keypad-priority checks pass |

These gates establish software-level progress. Release readiness additionally
requires compilation, the existing routed timing and CDC acceptance gates,
and the physical checks described below. A failed gate must retain its actual
result; completing a phase does not approve an Update All publication.

## Controller identity and keypad contract

The selected IDs come from the manufacturer's DeviceBuddy lookup [S2]. They
are checked explicitly; a report with another type is not interpreted as one
of these controllers.

| Controller | Decimal ID | Hex ID | Phase | Input kind |
|---|---:|---|---:|---:|
| Jaguar | 11 | `0x0B` | 1 | 0 |
| SNES NTT Data | 47 | `0x2F` | 1 | 0 |
| Coleco | 1 | `0x01` | 1 | 1 |
| Coleco SAC | 34 | `0x22` | 1 | 2 |
| Atari 5200 | 6 | `0x06` | 2 | 0 |
| Intellivision | 14 | `0x0E` | 2 | 3 |
| Atari keypad | 43 | `0x2B` | 3 | 4 |
| Atari 7800 | 4 | `0x04` | 4 | 5 |

Ordinary SNES ID 27 (`0x1B`) and Famicom NTT ID 71 (`0x47`) are explicitly
rejected. Neither inherits SNES NTT support. Atari 7800 Flashback ID 77 (`0x4D`)
is a different documented identity and is not aliased to Atari 7800 ID 4.
Unknown types likewise use the
existing invalid-input/fallback path.

LLAPI status byte 0 identifies the controller; bytes 1--3 contain 24 button
bits, and byte 12 contains HAT [S1]. Here `raw[n]` means button bit `n`, with
HID button numbering equal to `n+1`. The selected common keypad contract is
supported by the manufacturer's table and the existing Coleco LLAPI decoder
[S3, S5]:

| Physical key or position | Raw button bit | Jaguar input | Normalized bit |
|---|---:|---|---:|
| 1--9 | 8--16 respectively | 1--9 | 9--17 respectively |
| `*`; Intellivision Clear; Atari keypad 10 | 17 | Star | 19 |
| 0; Atari keypad 11 | 18 | 0 | 18 |
| `#`; Intellivision Enter; Atari keypad 12 | 19 | Hash | 20 |

The resulting keypad has twelve independent bits. The decoder does not reduce
them to a single key code or add modifier chords. Simultaneous values can be
represented in LLAPI; the physical controller may impose additional limits.

Profile 3 uses Jaguar Star on raw bit 17, matching DeviceBuddy's Jaguar layout
[S4]. The historical Star-on-bit-2 hypothesis remains a separate profile 2;
profile 3 never aliases those two inputs. Profile 1 retains the original
Jaguar-only documentary mapping. Profile 0 disables LLAPI; unsupported profile
values must retain the disabled behaviour.

## Selected action mappings

The physical names and raw positions are source data. Their translation into
Jaguar actions for non-Jaguar controllers is an explicit design choice.
`USB` means the same player's HPS USB word supplies that missing action in
phase 3; it does not mean the LLAPI adapter is switched into USB mode.

| Controller | Jaguar A | Jaguar B | Jaguar C | Option | Pause |
|---|---|---|---|---|---|
| Jaguar | A, `raw[7]` | B, `raw[1]` | C, `raw[0]` | `raw[4]` | `raw[5]` |
| SNES NTT | Y, `raw[2]` | B, `raw[0]` | A, `raw[1]` | Select, `raw[4]` | Start, `raw[5]` |
| Coleco | Left, `raw[0]` | Right, `raw[1]` | USB | USB | USB |
| SAC | Yellow, `raw[0]` | Red, `raw[1]` | Purple, `raw[2]` | Blue, `raw[3]` | USB |
| Atari 5200 | Top, `raw[0]` | Bottom, `raw[1]` | Reset key, `raw[2]` | `raw[4]` | `raw[5]` |
| Intellivision | Bottom left, `raw[0]` | Top, `raw[1]` | Bottom right, `raw[2]` | USB | USB |
| Atari keypad | USB | USB | USB | USB | USB |
| Atari 7800 | Left, `raw[0]` | Right, `raw[1]` | USB | USB | USB |

The 5200 Reset key produces only Jaguar C. It never resets the core. NTT X,
L/R and its extra keypad keys have no assigned Jaguar action. Coleco's two
buttons are not combined to invent C, Option or Pause; every numeric key keeps
its own function. Before phase 3, missing actions are absent from LLAPI output.
The existing keyboard composition can help P1 when enabled, but does not
establish equivalent keyboard support for P2.

Jaguar, NTT, Coleco, SAC and Atari 7800 directions use HAT values 0--7, including
diagonals. Other HAT values are neutral. Atari keypad supplies no direction,
HAT or axis input.

## Atari 7800 extension: non-keypad capability

The original image includes a cropped Atari 7800 row immediately above Jaguar.
The manufacturer's FW3/4 table identifies that row as 74 and assigns only left
and right actions plus directions [S3]; DeviceBuddy identifies `A7800` as ID 4
and `A7800FB` separately as ID 77 [S2]. The seven complete keypad rows 75--81
were already implemented before this extension.

For ID 4, only `raw[0]`, `raw[1]` and HAT are consumed. Every other raw button
and both axes are ignored. In particular, bits 8--19 cannot produce a fabricated
keypad. The old FW1/2 table's "both buttons" position [S3] and DeviceBuddy's third
button drawing [S9] are not mapped to an independent Jaguar C. Actual firmware
reports and HAT orientation still require physical captures.

Atari 7800 owns Jaguar directions and A/B. The same player's USB word supplies
C, Option, Pause and all twelve keypad inputs. Its LLAPI connection remains
valid, while its separate keypad-valid indication remains false. Numstick is
therefore available when this controller is selected as logical P1; a keypad
on the other port can still take priority after the existing player swap.
No additional profile menu, driver change or adapter configuration is required.

## Phase 2 axis contract: experimental

For Atari 5200 and Intellivision, `raw_axis_x` and `raw_axis_y` are the first
two bytes of `LLAPI_ANALOG`, corresponding to status bytes 4 and 5. Their
unsigned values are converted into Jaguar directions using the contract from
the existing Coleco LLAPI implementation [S5]:

| Condition after configured orientation | Direction |
|---|---|
| X strictly below low threshold | Left |
| X strictly above high threshold | Right |
| Y strictly below low threshold | Up |
| Y strictly above high threshold | Down |

The initial parameter values are **50 and 200**. Equality at either boundary
is neutral for that axis. Both axes may assert together to form a diagonal.
Optional axis swap and X/Y inversion are compile-time choices for each
controller; their defaults are all zero. They are never inferred from button
activity. Thresholds must be valid ordered values within the unsigned byte
range. These values are starting assumptions, not measured calibration.

There is a documented 5200 conflict [S3, S6]: the global table places Start on
raw bit 4 and Pause on bit 5, while DeviceBuddy's layout labels `s` on bit 5
and `p` on bit 4. DeviceBuddy also displays exchanged axis byte assignments
with Y inversion. This implementation deliberately selects the global-table
action order and Coleco axis contract. Captures must settle the installed
firmware's behaviour before a compatibility claim. Combining the conflicting
bits or axes would not resolve the ambiguity.

The 5200 stick does not return itself to centre [S8]. Do not automatically
learn a centre from the first report, which may have been sampled while the
stick was displaced. Record centre and extremes on the actual adapter.

For Intellivision, the global table places the disc on the main axes and does
not provide a HAT mapping [S3]. Its sixteen positions must be reduced to the
Jaguar's eight digital directions. The sixteen emitted X/Y pairs and neutral
value have not been captured; thresholds and orientation therefore remain
experimental. The original controller cannot use the keypad and disc
simultaneously, although disc plus an action button is supported [S7]. The
core does not invent missing combinations or retain an old direction to hide
this physical limitation.

## Phase 3 composition and coherent metadata

The 32-bit mailbox word carries the normalized Jaguar inputs in bits 20--0
and three-bit `input_kind` metadata in bits 23--21. Kind travels through the
same validity, snapshot and CDC handshake as the inputs. No unsynchronized
raw controller ID is used to select a mask in the core clock domain. Metadata
must be removed before the word reaches the Jaguar's game inputs.

| Kind | Meaning | LLAPI-owned normalized mask | USB complement |
|---:|---|---|---|
| 0 | Full: Jaguar, NTT, 5200 | `0x001FFFFF` | None within the 21 Jaguar inputs |
| 1 | Coleco | `0x001FFE3F` | C, Option, Pause |
| 2 | SAC | `0x001FFEFF` | Pause |
| 3 | Intellivision | `0x001FFE7F` | Option, Pause |
| 4 | Atari keypad | `0x001FFE00` | Directions and A/B/C/Option/Pause |
| 5 | Atari 7800 | `0x0000003F` | C, Option, Pause and all twelve keypad inputs |

For a valid recognized kind, the lower 21-bit composition is
`(usb & ~owned_mask) | (decoded & owned_mask)`. The composer also masks the
decoded word so inputs outside its ownership cannot leak through. Reserved
kinds 6--7 must not be interpreted as
full controllers. With no valid LLAPI snapshot, the normal USB fallback
applies. This fallback does not prove that the same physical adapter port
also produces USB reports while LLAPI remains active.

Each physical LLAPI port combines with its corresponding HPS player before
the existing player swap. There is no implicit P2-keypad-to-P1 redirection.
Disconnect, invalid status, type change, timeout, reset and OSD entry must
clear obsolete input and metadata together, preserving the existing release
and reconnection guarantees.

After player swap, a valid supported LLAPI keypad assigned to logical P1
takes priority over Numstick keypad replacement. This rule must work with a
controller physically attached to either LLAPI port. When that keypad becomes
invalid, the original Numstick behaviour resumes. This priority does not
remove the existing P1 keyboard composition.
Connection-valid and keypad-valid are separate outputs derived from the same
coherent snapshot. Kind 5 is connected without claiming keypad priority; all
recognized kinds 0--4 retain keypad priority even while their keys are released.

## Acceptance and pending hardware checks

Synthetic checks must cover every accepted type and raw button, all twelve
keypad outputs, HAT neutrality/diagonals, unsupported IDs, ignored extras and
absence of cross-controller aliases. Phase 2 adds threshold equality and both
sides of each boundary, all orientation options, centre/release and changes
between digital and axis-based types. Phase 3 adds USB ownership masks,
reserved metadata handling, atomic CDC transfer, disconnect/reconnect under
load and post-swap keypad/Numstick priority with both physical ports.

Before a physical compatibility result is recorded, capture the exact RBF
hash, board, adapter firmware, controller model and adapter mapping mode.
For both ports test every direction, action and key; valid combinations;
release; a held input during unplugging; rapid reconnection; controller-type
changes; reset; OSD; player swap; and Numstick. Test mixed controller types
simultaneously. Capture raw reports to verify all mappings, the 5200 disputes,
and the Intellivision disc's sixteen positions. Record physical limitations
and failures rather than marking untested combinations as passing.

## Primary sources

- **[S1]** Bliss-Box LLAPI status format:
  <https://bliss-box.com/pages/integration>
- **[S2]** Manufacturer controller IDs, pinned DeviceBuddy revision:
  <https://github.com/ulao/DeviceBuddy/blob/ebebde02951e61784d5d69d52e54f45d07fdb6ca/bliss_box_api.js>
- **[S3]** Manufacturer global mappings, version 3/4 section, rows 74--81:
  <https://docs.google.com/spreadsheets/d/1Bk3j5kaKfV1tOfzCq3GLKFsff027RdmwOuSfBLM3Ims/edit?usp=sharing>
- **[S4]** Manufacturer Jaguar layout, pinned revision:
  <https://github.com/ulao/DeviceBuddy/blob/ebebde02951e61784d5d69d52e54f45d07fdb6ca/controllers/jaguar.layout>
- **[S5]** Existing Coleco LLAPI implementation and initial 5200 thresholds:
  <https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/blob/3f78d7fa4ebdd8aafc83eb49d815721ca0615954/ColecoVision.sv>
- **[S6]** Manufacturer Atari 5200 layout, including conflicting labels/axes:
  <https://github.com/ulao/DeviceBuddy/blob/ebebde02951e61784d5d69d52e54f45d07fdb6ca/controllers/atari5200.layout>
- **[S7]** Mattel Intellivision owner's manual, hand-controller section
  (archived reproduction):
  <https://www.digitpress.com/library/manuals/intv/intellivision.pdf#page=9>
- **[S8]** Activision Space Shuttle manual, Atari 5200 equipment note
  (archived original):
  <https://www.ataricompendium.com/archives/manuals/5200/space_shuttle.pdf#page=2>
- **[S9]** Manufacturer Atari 7800 layout, including the unassigned third drawing:
  <https://github.com/ulao/DeviceBuddy/blob/ebebde02951e61784d5d69d52e54f45d07fdb6ca/controllers/atari7800.layout>

Live manufacturer documentation may change. The pinned source revisions and
the installed firmware must be distinguished in future updates to this file.
