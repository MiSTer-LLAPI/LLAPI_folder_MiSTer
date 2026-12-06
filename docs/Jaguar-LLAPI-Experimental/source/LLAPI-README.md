# Jaguar: LLAPI controller integration

This development branch implements two digital LLAPI controller ports in the
existing Jaguar core. The original LLAPI-only integration was authorized on
30 November 2026; the controller extension was authorized in three phases on
2 December. Profile 3 adds per-port controller detection, experimental XY-to-
direction conversion and same-player USB complements. The original menu,
status allocation, autofire, keyboard mapping, player swap, spinner, USB analogue
inputs and Team Tap logic remain in place. Profile 3 gives a valid physical
keypad priority over Numstick, as described below.

See [CONTROLLER_PROFILES.md](CONTROLLER_PROFILES.md) for all eight controller
types, the exact action mappings, phase boundaries and hardware-test checklist.
The new source is experimental. The phase receipts in `validation/` record
synthetic simulations and source checks, not physical controller compatibility.
The 3 December continuation adds Atari 7800 ID 4, the cropped row above the
original seven keypad controllers. It supplies directions and A/B while USB
supplies C/Option/Pause/keypad; this non-keypad controller keeps Numstick usable.

The 3 December timing work also reorganizes the Butch DSA command decoder into
one `case` with the same disjoint command bodies. This is the only additional
core RTL change: it adds no state or cycles and changes no clocks or constraints.
The source boundary check reconstructs that exact rewrite from the pinned base;
the workflow also compares opcode selection and full-module sequential behavior.
See [TIMING_WORK.md](TIMING_WORK.md) for the evidence and remaining timing gates.

The project is part of the maintainer's Enhanced 2.1 work. The protocol driver
itself is **LLAPI Enhanced 1.2**, copied byte for byte from the accepted Jotego
implementation. These are separate version numbers; this branch does not
invent or claim a protocol driver version 2.1.

## Source and status

- Official Jaguar base: `MiSTer-devel/Jaguar_MiSTer` at
  `43a761d77751bd1f84ca5e13d67c47838877539b`.
- Preparation base: `MiSTer-LLAPI/Jaguar_MiSTer` at
  `d1b6a9d80e576edac57e9b5fc60eb8fe16f0bd38`.
- Original two-port integration base:
  `1d6e09f9175ef0ef0defdb9845df0f43c24cdbcc`.
- Accepted protocol source: `MiSTer-LLAPI/jtcores`, Black Tiger source
  `8c6b9ccff04f45b6ca52bafb6ea3da9f309d3095`, reconstructed accepted source file
  `modules/jtframe/target/mister/hdl/jtframe_llapi_protocol.sv`.
- Protocol SHA-256:
  `e25b23648bab350b452ddf95bc0c02bc0d53407a7751d3ca95de125f6c5de88a`.

Focused simulations cover the decoder, validity, coherent clock-domain transfer
and the real serial driver with simulated open-drain wires. Their reports are
synthetic; they are not recordings from the maintainer's BlissSTer. Compilation,
routed timing and physical controller validation are separate gates. A workflow
being present, or a simulation passing, does not mean an RBF was accepted or
published. Check the exact Actions run and its retained reports.

The earlier `llapi-prep` files remain historical preparation evidence. In
particular, any earlier menu or autofire proposal is outside the current scope.

## Dedicated projects and port ownership

| Project | Hardware | Compile-time controller profile |
|---|---|---|
| `Jaguar_LLAPI` | Dual SDRAM | 3, explicit automatic controller profiles |
| `Jaguar_LLAPI_Single` | Single SDRAM | 3, explicit automatic controller profiles |

These projects source the respective original QSF and add the LLAPI macro and
QIP. The original `Jaguar` and `Jaguar_Single` projects remain available with
their original behaviour. The original PLL settings and `FAST_CLOCK` remain
unchanged; the driver runs at 50 MHz, while the core normally runs at
106.363636 MHz. The bridge simulations also exercise the existing 53.181818 MHz
clock alternative, using half-periods rounded to the nearest picosecond.

The platform selects its PLL QIP filename from the Quartus major version.
`sys/pll_q20.qip` therefore forwards to the existing `pll_q17.qip` bundle; the
four existing generated PLL/IP sources and their parameters remain unchanged.
The dedicated CDC register assignments are read directly from project scope,
because Quartus rejects those assignments when a QIP adds implicit QIP scope.

The dedicated LLAPI build owns all seven USER pins as open-drain signals:

| USER pin | Function |
|---:|---|
| 0 | P1 latch |
| 1 | P1 data |
| 2 | Synchronized OSD signal, following the accepted LLAPI wrapper |
| 3 | Released |
| 4 | P2 latch |
| 5 | P2 data |
| 6 | Released |

JagLink shares USER pins and is unavailable in this dedicated build. Its serial
input is held idle. The platform's optional HDMI-audio override on USER pins
2/4/5 is also excluded from this build; the normal HDMI audio output is not
changed. An ordinary Jaguar build retains the original JagLink and USER-pin
behaviour. Do not attach another USER-port peripheral while using LLAPI.

## Explicit raw-to-Jaguar mapping

The Jaguar mapping in profiles 1 and 3 uses the vendor's documentary layout from
[`ulao/DeviceBuddy@ebebde0`, `controllers/jaguar.layout`](https://github.com/ulao/DeviceBuddy/blob/ebebde02951e61784d5d69d52e54f45d07fdb6ca/controllers/jaguar.layout).
The controller lookup in the same revision identifies Jaguar as `0x0B`.
The vendor's [integration documentation](https://bliss-box.com/pages/integration)
defines controller type in status byte 0, the 24 raw buttons in bytes 1–3 and
HAT in byte 12. The
[published LLAPI transport](https://github.com/ulao/Bliss-Box-LLAPI/blob/abdb246195d5d089b6fd968ebb98aa86ce3c6a70/LLAPI%20open%20source.c)
copies the already prepared controller report into its response. An earlier
firmware remapper can still change that report. These sources establish the
selected documentary contract, not the firmware installed on a particular
BlissSTer.

| Jaguar input | Raw button bit, zero-based | Core joystick bit |
|---|---:|---:|
| A | 7 | 4 |
| B | 1 | 5 |
| C | 0 | 6 |
| Option | 4 | 7 |
| Pause | 5 | 8 |
| 1–9 | 8–16 respectively | 9–17 respectively |
| 0 | 18 | 18 |
| Star (`*`) | 17, HID button 18 | 19 |
| Hash (`#`) | 19 | 20 |
| Right, Left, Down, Up | Decoded from HAT | 0, 1, 2, 3 respectively |

HAT values 0–7 select the eight compass directions, including diagonals. All
other HAT values are neutral. The digital profiles ignore analogue axes. Only
the experimental Atari 5200 and Intellivision profiles convert the first XY
pair into directions; those profiles ignore HAT. The independent Atari Keypad
ignores all movement inputs. Keypad bits are never interpreted as Start/Coin,
direction bits, modifiers or implicit button combinations.

Profile 0, or an unknown profile, releases every USER output and disables
polling. Inputs come from the original HPS USB words. Profile 2 is retained only
as an explicit historical-table hypothesis with Star on raw bit 2/HID button 3;
neither project selects it. Profile 3 identifies the documented controller type
from each complete report and applies an explicit per-type mapping. It does not
guess firmware layouts or alias alternative Star positions. There is no runtime
profile menu. The analogue limits and orientation are named build-time parameters
on the bridge, snapshot and decoder; the defaults are documentary starting points,
not calibration. See the 5200 source conflict in the controller specification.

The base controller's complete 21-bit digital input is covered. This is not a
claim that every Jaguar-compatible accessory, rotary controller, ProController
variation or physical Team Tap has been tested. The original additional HPS
players remain connected as before; this bridge adds two LLAPI ports.

## Validity, disconnects and clock transfer

Each port independently accepts a controller only after a complete, valid
status report for the selected type. The driver's general `LLAPI_EN` is not used
as proof of fresh button data. An unsupported type, link fault, invalid status
or report timeout clears that port's external sample. A fresh complete report
renews the timeout even if no button changes. The extra timeout is 100 ms at
50 MHz; this is an implementation choice, allowing the accepted driver's
extended P1 polling acknowledgement, rather than a measured adapter guarantee.

The valid bit, 21 normalized button bits and 3 capability bits cross together
through a request/acknowledge mailbox. Capability occupies payload bits 23:21;
the composer removes it before passing inputs to the Jaguar. Bits 31:24 are
constant zero. The physical gate covers all 50 dynamic data paths across the
two ports, including capability and validity, with the original 8 ns bound.
The holding register remains unchanged until the destination captures
it and the acknowledgement returns. An invalidation has priority over a later
reconnection sample, so a quick reconnect cannot erase the intermediate release.
Reset and OSD entry start a common handshake epoch with asynchronous assertion
and separate synchronous release in the two clock domains.

Invalid LLAPI data selects the original HPS USB word for that player. This
preserves an independent USB controller as a fallback. It does **not** prove
that the same BlissSTer port returns to USB while an active profile keeps the
shared LLAPI request asserted; that adapter behaviour needs physical testing.
For profile 3, the synchronized capability also identifies missing functions:
Coleco C/Option/Pause, SAC Pause and Intellivision Option/Pause remain available
from that player's independent HPS/USB input. Atari Keypad replaces only the
12 keypad bits; the same player's USB directions and actions remain available.
Atari 7800 replaces only directions and A/B; USB keeps C/Option/Pause and the
complete keypad. Its connected indication remains separate from keypad validity.
An unknown capability falls back to USB. No other LLAPI port is borrowed.

After the original player swap, a valid profile-3 keypad assigned to P1 disables
both Numstick key generation and its display. Presence, not a held key, controls
that priority; release of the final physical key cannot activate a stale Numstick
key. Timeout/disconnection restores the requested Numstick state. Profiles 1/2
retain the original selection and Numstick behaviour.
The same rule leaves Numstick available for Atari 7800, which has no keypad,
and follows the selected physical port when players are swapped.

Immediate repoll is enabled on both ports. Extended poll ACK is enabled only on
P1. Automatic adapter modes, auxiliary commands and mode writes are disabled.
No firmware update is sent to the adapter.

## Reproduce checks and builds

Use Icarus Verilog 12 or a compatible installation:

```sh
python3 llapi/check_scope.py --output llapi/reports/scope
python3 llapi/tests/run_butch_equivalence.py --output llapi/reports/butch-equivalence
python3 llapi/run_checks.py --output llapi/reports/simulation --jobs 3
python3 -m unittest discover -s llapi/tests -p 'test_build_gates.py' -v
tclsh llapi/tests/test_cdc_api.tcl
```

`check_scope.py` checks the original tracked sources against the pinned base,
the unchanged menu bytes and four real-preprocessor comparisons of the two
edited top files with LLAPI disabled, for Single and Dual SDRAM. The sole extra
exception is the exact body-preserving Butch command rewrite: any further byte
change in that file fails its structural proof. The checker also verifies the
exact accepted driver hash. It is not a substitute for Quartus elaboration.

The Actions workflow uses the same pinned Quartus 20.1.1 Build 720 Lite image as
the accepted Jotego builds. After the source/simulation gates, it fits a small
two-port mailbox fixture and runs the actual physical CDC reporter on that
netlist. This catches Quartus API and collection-lifetime errors before the full
Jaguar builds. The fixture has its own reports and does not produce an installable
Jaguar core. Its result validates the reporting toolchain; each complete Jaguar
fit must still pass its own timing and CDC checks.

The Tcl regression also checks collection lifetime with synthetic objects. That
local test is not a substitute for the real Quartus fixture or the complete-core
physical reports. No delay bound, clock constraint or timing acceptance threshold
is relaxed by either test.

Once the fixture passes, the workflow compiles the two dedicated projects
sequentially. It retains original tool reports, project
settings, logs and a source/run/attempt manifest. Only an RBF whose compile,
five-category timing and dedicated physical CDC checks pass can enter the
candidate artifact. No workflow in this branch publishes to Update All.
If compilation succeeds but acceptance fails, the generated RBF is retained
separately under `experimental/` in the original-build-reports artifact, with
its verified hash, an explicit experimental notice, licence and finalized build
manifest. This diagnostic retention does not change the failed workflow status
or approve a stable candidate; the original timing and CDC results remain intact.
Generated assignment-default QDF files and `build_id.v` are retained alongside
the pre- and post-compile project settings.

The original SDC separates the 50 MHz and PLL clock groups. Generic positive
setup/hold results therefore do not prove this new mailbox's data-path timing.
The added constraints and post-fit report gate must match the actual registered
data and synchronizer paths and establish a conservative routed delay bound.
An empty or incomplete path collection is a failure, not a waiver. Preserve the
raw reports to review the exact fitted implementation. Physical I/O timing and
actual controller behaviour remain separate from these internal timing checks.

## Physical test checklist — all pending

Record the RBF SHA-256, exact board/adapter/firmware and controller model. For
both P1 and P2, exercise every direction and diagonal, A/B/C, Option/Pause,
0–9, Star and Hash individually, then combinations and release. Include holding
a button while disconnecting, reconnecting rapidly, changing the connected
type, using both ports simultaneously, opening/closing the OSD, resetting the
core and using the original player-swap/keyboard/Numstick options. Compare the
captured raw report with the selected profile before claiming all keys work.

Hardware status remains **POR TESTAR** until these checks are actually carried
out on the MiSTer. A Mac's USB inventory or an old capture from another core
cannot establish Jaguar button compatibility.

## Attribution

Original Jaguar and platform notices are retained. The accepted LLAPI protocol
keeps its complete original licence and authorship notice. New bridge and test
files carry their own SPDX headers. No BIOS, game ROM or controller firmware
binary is included.
