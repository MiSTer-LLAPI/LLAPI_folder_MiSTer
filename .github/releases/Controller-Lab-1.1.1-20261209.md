# Controller Lab 1.1.1 — 9 December 2026

**DRAFT — `PENDING_BUILD_QUALIFICATION`.** This record describes the integrated
candidate with the revised schema-2 artwork, MIF initialization and adapter
capacity controls, including the explicit Classic 1P selection. Its candidate
source is `1369827e4da73959dff4f0b618a9ba73661ca06d`, with CI run `48204574922`
in progress since 9 December at 01:24:31 UTC. Three added `build.py` lines set
`SYNTH_RESOURCE_AWARE_INFERENCE_FOR_BLOCK_RAM OFF`, retaining the native
2048 × 5 atlas layout, RTL and assets. This attempts to recover automatic
screen-buffer RAM inference; current CI must establish the result. No new RBF
or replacement package is available. The distribution remains **Controller Lab 1.1**.
Isolated diagram synthesis passed at 01:26:27 UTC; at 01:27:52 UTC the complete
simulation was still running the Enhanced 1.2 regression, with FPGA compilation
waiting for it. These are the latest verified milestones on 9 December.
Complete the pending fields from the exact final source's original CI artefacts,
then perform the local package and remote publication checks before replacing
either download. Physical MiSTer, adapter, controller, rumble and
firmware-programming tests remain separate and pending.

## Release identity

| Item | Value |
| --- | --- |
| Application / OSD | Controller Lab 1.1.1 |
| Source repository | [MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced) |
| Candidate source commit | [`1369827e4da73959dff4f0b618a9ba73661ca06d`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/1369827e4da73959dff4f0b618a9ba73661ca06d) |
| Candidate source tree | `8435cc2b124d343230e9a90beba2485921190d7f` |
| Source branch | `controller-lab` |
| Candidate CI run | [48204574922](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48204574922) — in progress; started 9 December 2026 at 01:24:31 UTC; qualification pending |
| Isolated diagram synthesis job | `147965091923` — **PASS**, completed 01:26:27 UTC on 9 December |
| Complete simulation job | `147965091403` — result pending; still running Enhanced 1.2 at 01:27:52 UTC |
| Full FPGA job | `PENDING_FINAL_FPGA_JOB` — not started; complete synthesis, Fitter and timing still required |
| Planned distribution channel | `controller_lab`; schema 3; project `Controller Lab`; version `1.1.1` |
| Planned menu RBF | `_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_20261209.rbf` |
| Expected original CI binary | `Controller_Lab_1369827e4da7.rbf` |
| Planned distribution archive | `.github/Controller-Lab-20261209.zip` |
| Planned manual SD-root archive | `.github/releases/Controller_Lab_MiSTer_20261209.zip` |
| Planned evidence directory | `docs/Controller-Lab/20261209-1369827e4da7/` |
| Expected source archive | `LLAPITest-sources.tar.gz` |

The previously qualified 1.1 downloads remain
[Controller-Lab-20261208.zip](../Controller-Lab-20261208.zip) and
[Controller_Lab_MiSTer_20261208.zip](Controller_Lab_MiSTer_20261208.zip) while
this candidate is pending. The planned 20261209 paths are not qualified
downloads yet. Both new installation packages must contain the same single
qualified RBF, with their original bytes and manifests independently checked.

## Controller illustrations and main screen

The header displays **Controller Lab** once as a slanted demoscene-style
wordmark, with a static cyan/magenta chrome finish and a small
**ULTIMATEMISTER** signature. The original bold 7 × 7 title glyphs use the
existing pixel pipeline; diagnostic text keeps the existing font. The controller
cards and measurements retain their positions below the first 31 scanlines.

An original atlas provides **83 controller illustrations**, covering
**55 illustrated manual LLAPI guides** and **80 illustrated Auto IDs**, with
one additional empty RAW slot. These are artwork-coverage counts, not counts
of physically tested controllers. Undocumented identities are not assigned an
invented physical model.

All 83 nonempty illustrations now use filled shells, static shading, clearer
control rims and family-specific resting button colors. Atlas schema 2 records
24 resting palette indices in previously reserved metadata bits. The live
control zones, ordered button bindings and axis descriptors retain their
existing meanings; the artwork change does not invent additional input support.

Accepted LLAPI identity or a selected manual guide chooses the body independently
of the firmware button map. A recognized controller can retain its picture when
its mapping is unknown or conflicting. Documented physical controls determine
the live highlights; all 32 raw indicators remain available for other inputs.
Press, release and invalidation are reflected in the diagram. Identity, artwork
and input state are captured coherently per frame.

USB uses **one generic MiSTer logical-input illustration**. The official Main
interface does not expose a USB controller model, VID/PID or presence event to
this core. A selected picture never becomes evidence of USB model detection.

Stick markers and trigger highlights use the documented roles. The existing
RGB checks cover PSX/N64/GameCube stick movement and clicks, distinguish Wii
L/R from ZL/ZR and generic USB shoulders from analog triggers, and exercise
documented GameCube/Dreamcast firmware-3 trigger inputs. Unknown mappings keep
their artwork and raw readings without guessed physical highlights.

### Reproducible ROM

The atlas is a single shared five-bit ROM with 160 × 64 pixels per entry.
`rtl/controller_art_pixels.mem` contains exactly **860,160** five-bit binary
words, each followed by LF, loaded with `$readmemb` in simulation. Quartus uses
the equivalent `rtl/controller_art_pixels.mif` through `ram_init_file`; the
simulation initializer is excluded from synthesis. Both describe the same
860,160 × 5-bit array, addresses and synchronous read pipeline. Build staging
checks every MIF address and value against the MEM and rejects gaps, overlaps,
invalid widths and mismatched catalogue hashes.

Metadata remains **2,688 × 16-bit hexadecimal words**. In each 512-bit artwork
record, the first 400 bits retain the palette, control and axis descriptors;
bits 400–471 encode 24 three-bit resting palette indices, bit 472 enables them,
and bits 473–511 remain zero. These artwork schema numbers are independent of
the distribution manifest's schema 3. The old two-digit pixel HEX representation
is not included in the new source archive.

The source archive includes the catalogue, generator, both pixel assets,
metadata, catalogue header and original MIT artwork notice. Pillow 13.0.0 is
pinned for regeneration; Quartus staging checks hashes and formats without
installing Pillow. The independent package qualifier reparses the MEM/MIF and
rebuilds metadata from the catalogue without executing archived code. Actual
M10K placement, resource usage and timing still require the complete FPGA result
for the final candidate source. The prior 1.1 measurements and the diagnostic
probe below are not final-build resource evidence.

## Adapter selection and port availability

**LLAPI adapter** selects **BlisSTer 2P** or **GPA Advanced 1P**, independently
of Legacy/Enhanced driver revision, controller identity and manual guide.
The GPA selection uses the documented P1 level-shifter connection. Enhanced
uses Extended ACK on that path and displays **GPA ACK: Extended**; BlisSTer
retains the user's stored ACK selection. The Legacy driver remains selectable
and unchanged. Adapter selection describes the intended wiring, not automatic
hardware detection.

An unavailable native slot is shaded and labelled on the main screen. It shows
no stale measurements or live controller highlights, and its input, calibration,
autofire and motor actions are blocked. Its **Source** choice remains available:
selecting MiSTer USB restores that independent logical slot even when the native
adapter supports only P1. Returning to supported two-port wiring restores native
availability through the existing guarded handoff and ordinary input checks.

**Classic 1P** explicitly represents a classic adapter with only P1, including
single-port NES/SNES wiring. Adapter code `3` accepts only classic protocols
`0..10`; codes `0` (Classic 7pin-mini), `1` (PSX dual port) and `2` (N64 four
port) retain their meanings. Classic 1P uses the existing P1 pinout, leaves the
P2 serial clock released and publishes no native P2 reports. PSX/N64 with code
`3` remain invalid; N64 mini still uses code `0`. P2's USB source remains
independent. An empty socket on a dual adapter does not reduce its capacity,
and passive NES/SNES samples are not used to infer adapter or controller presence.

| Selected connection | Native capacity and panel behavior |
| --- | --- |
| LLAPI / BlisSTer | P1 and P2 |
| LLAPI / GPA Advanced with level shifter | P1; P2 shaded and unavailable |
| SNAC / NES or SNES with Classic 1P selected | P1; P2 shaded, no native P2 clock or reports |
| SNAC / NES or SNES with compatible dual wiring | P1 and P2 |
| SNAC / MD 3/6, SMS, PCE 2/6, Saturn digital/3D, Atari 2600/7800 | P1; P2 shaded and unavailable |
| SNAC / dedicated PlayStation dual adapter | P1 and P2 |
| SNAC / Nintendo 64 mini wiring | P1; P2 shaded and unavailable |
| SNAC / dedicated four-port Nintendo 64 adapter | Two slots at a time, physical ports 1–2 or 3–4 |
| SNAC / incompatible protocol and adapter selection | Both native panels unavailable; USER outputs released |
| MiSTer USB in either slot | Independent of native capacity; generic USB diagram |

## Experimental native SNAC

The OSD offers **13 explicit native protocol selections**. Selection chooses
the illustration and the documented button labels; complete native reports
drive the highlights. A selected protocol is not automatic identification of an
adapter, cable or physical controller model.

| Selection | Required routing | Native controller ports within this reader |
| --- | --- | --- |
| NES / Famicom standard pad | Classic seven-signal interface | P1 with Classic 1P; P1 and P2 with compatible dual wiring and Classic 7pin-mini selected |
| SNES standard pad | Classic seven-signal interface | P1 with Classic 1P; P1 and P2 with compatible dual wiring and Classic 7pin-mini selected |
| Mega Drive 3-button | Compatible classic Sega adapter | P1 |
| Mega Drive 6-button | Compatible classic Sega adapter | P1; extended-bank signature checked |
| Master System | Compatible classic Sega adapter | P1 |
| PC Engine 2-button | Compatible PCE adapter | P1 |
| PC Engine 6-button | Compatible dedicated buffered PCE adapter | P1; extension bank checked |
| Saturn digital | Compatible seven-signal Saturn adapter | P1 |
| Saturn 3D | Saturn adapter exposing TL/ACK | P1; native digital `02` and analog `16` replies |
| Atari 2600 | Compatible Atari adapter | P1; directions and fire |
| Atari 7800 | Compatible ProLine two-button circuit | P1; active-high button wiring |
| PlayStation | Dedicated SNAC-PSX pinout | P1 and P2; native IDs `41`, `73`, `79` |
| Nintendo 64 | Dedicated four-port pinout or compatible mini P1 | Two slots for ports 1/2 or 3/4 on the dedicated adapter; mini exposes one port |

**USER I/O has one global owner.** Selecting SNAC suspends both LLAPI hosts.
The previous host drains its transaction and releases the outputs; a 50 ms
released guard precedes the new configuration. Protocol, adapter, native-slot
and N64-bank changes use the same handoff. USB slots remain independent through
Main. Firmware preparation and configured OSD pauses also drain the active
owner before the bus is considered quiet. Invalid combinations release the pins
without probing alternative wiring.

The implementation uses seven USER signals with explicit adapter selection.
Dedicated PSX routing uses USER 0/1 for selects 2/1, USER 2 for command, 3 for
ACK, 4 for data and 5 for clock; USER 6 stays released. Dedicated N64 ports
1/2/3/4 use USER 1/0/5/4 respectively. These are FPGA USER indices, not connector
pin numbers. Product names or connector shapes do not establish compatibility
with every SNAC, SNAX or SNAX64 product.

Normalized controls and native report bytes remain separate. The dashboard
labels the converted grid `NORMALIZED`/`NORM BIT`; native stick/trigger bytes
are reordered only at the existing display/calibration boundary. PSX reads the
current digital, analog or DS2 pressure mode without forcing a mode change.
Saturn 3D digital replies do not advertise analog axes. Passive switch and
shift-register samples preserve unknown presence when they cannot distinguish
an idle pad from a disconnected one.

**Native SNAC rumble is unavailable.** The PSX and N64 readers issue no motor,
mode-configuration or Pak-write commands. Memory cards, multitaps, N64 Paks,
native GameCube/Dreamcast readers and lightgun-position tests are outside this
reader set. Eight-signal SNAC8/DB9 transport and IEC are not implemented.
Ordinary Sega/Atari DB9 controller connectors are distinct from that transport.

The core retains its **640 × 480 / HDMI** presentation; this revision does not
add a 15 kHz video mode. Viewing button input on HDMI does not validate optical
lightgun sensing. Physical adapter/cable/controller validation remains pending,
so the native integration remains experimental.

## Retained test functions and firmware helper

The [1.1 release note](Controller-Lab-1.1-20261208.md) documents the retained
two-port dashboard, profile switching, raw inputs, axes, statistics,
calibration, autofire and manual rumble. **Legacy + Josh**, **Enhanced 1.2**
and **Enhanced 1.3 EXP** remain selectable inside one current core, with 1.2
the default. The preserved Legacy and 1.2 driver sources keep their fixed hashes.

The bounded automatic PSX/N64 rumble exercise remains available on the LLAPI
path, explicitly labelled **LLAPI auto PSX-N64**. Native SNAC selections cannot
start LLAPI motor requests. N64 LLAPI still requires a physical Rumble Pak;
requests do not confirm motor movement. USB manual motor tests use Main.

The BlisSTer firmware helper retains its check-only default and explicit
flashing procedure. New package-check, prepare and start-flash actions are
permitted only with **LLAPI / BlisSTer** selected. The adapter and USER-mode
selectors are locked while firmware mode holds the ports. Cancellation and the
acknowledgement that RESET has been released remain available to finish an
existing session. The footer explains the incompatible target when GPA or SNAC
is selected. Merely loading the core does not flash firmware. GPA Advanced
firmware and its target-specific programmer are not supplied by this revision;
the BlisSTer image is not offered as a GPA update.

## Compiler diagnosis and initialization correction

The preceding candidate `68d0d47a512c5ce578e269680f60563270d74896`
([run 48129274427](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48129274427))
passed simulation, but the full compiler stopped producing messages at
18:44:03 UTC during elaboration of `llapi_diagram_state`. The run was cancelled
at 21:29:33 UTC after **2 h 45 min 30 s** without new compiler output.
The preserved FPGA artefact contains only the compile log and Quartus version:
there is no completed synthesis, Fitter, STA report, build receipt or RBF.
The last observed module does not by itself prove the compiler's internal cause.

The retained decoder correction moves the native SNAC slot bypass outside the legacy
label-decoding function. That function is byte-identical to the compiled 1.1
implementation. Local validation passed **776,832 differential slot checks**
against the original SNAC decoder and the existing `diagram_tb`, preserving
labels, canonical slots, LLAPI/USB mappings and frame sequencing.

A separate CI job synthesizes the real diagram module with the same pinned
Quartus image and a **180-second process limit**. It runs in parallel with the
preserved driver regressions and complete diagnostics suite. Both must pass before the complete FPGA
job starts. This isolated synthesis cannot qualify a core or supply its final
resource use; the full compilation and five timing categories remain mandatory.

The later source `a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8`
([run 48167278258](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48167278258))
passed its isolated decoder job `147835416663` in nine seconds with zero errors.
The reported 1,067 logic cells and 142 registers belong to that isolated module,
**not final core ALM/resource figures**. Its original artefact is `16220014173`,
513,241 bytes, SHA-256
`ff1224811ee2293ff97c46d64a1a5f320e754910de7ea644e50f9275494d5bf9`.
The compiled module SHA-256 is
`1941b66e09133005d9dce226b1187c4cba6fd74e5976ab5040768402be8ed406`.
Its complete simulation job `147835417331` also passed. That original artefact
`16221588879` is 46,300 bytes, SHA-256
`c2b57dbeb15435fe7eff5ccf8e99c56efe92a01e4bcdc57940c74590c74bfe77`.
The full FPGA job `147846607015` was subsequently **cancelled**, after
38 min 49 s without new compiler output; it produced no qualified map, Fitter,
timing report or RBF. This is historical evidence for a555, not the current
integrated candidate or an active CI run.

The earlier `68d0d47a512c` run's original downloads were checked against GitHub metadata:

| Artefact | ID | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Simulation | `16199678090` | 46,302 | `be3e799661a1b1c24b9aa65c8896e1b2a6b2d1757c2934d54d3469b99f0be625` |
| Incomplete FPGA | `16219333732` | 8,993 | `d7f029c21a140991c78df6373325bd81d2e5a39d876534f853304125fb547617` |
| Startup preflight | `16219427484` | 90,698 | `d262502f34863900cbf861e529c1a07040ccaebae24fd2300b6f32e383422515` |

These records explain the interrupted candidates. They are **not** release
evidence for the final integrated candidate's complete build.

### Controlled video/MIF probe

The unchanged full video context at a555 timed out after 180 seconds during
artwork elaboration in [run 48174971640](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48174971640).
The decoder with the real global synthesis assignments passed. Changing only
pixel initialization to the equivalent MIF advanced beyond that boundary:
[run 48179246147](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48179246147)
recognized the ROM and progressed from the RTL worker to the MLS worker before
its 180-second limit. That result justified extending the diagnostic time limit
without another RTL change.

The identical MIF candidate in
[run 48180878353](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48180878353),
workflow commit `7ba51f905e1ec9b918136e35657a4e8ae90e343b`, completed video
**Analysis & Synthesis in 2 min 40 s, with zero errors and 47 warnings**.
The process limit was 600 seconds for video and remained 180 seconds for the
decoder. The compiler recognized one **860,160 × 5-bit M10K pixel ROM** with
`INIT_FILE=rtl/controller_art_pixels.mif` and a **2,688 × 16-bit metadata ROM**.
The combined declared memory was **4,343,808 bits**. Process samples showed the
RTL and MLS workers complete in sequence, followed by completion of the map.

The diagnostic `.map.rpt` estimates 9,506 ALMs, 12,580 combinational ALUTs,
7,825 registers and 3 DSP blocks for its exposed video-module top. These are
**pre-Fitter estimates for the a555 diagnostic**, not utilization figures for
the integrated core. No Fitter, STA or RBF was produced by this probe.

| Probe evidence | Value |
| --- | --- |
| Job | `147883176526`; **PASS** |
| Original artefact | `16226946483` |
| Original ZIP bytes | `530960` |
| Original ZIP SHA-256 | `a393f00a2b8ed50f57e77f7d1055998f7f4f65d944b0aac9bb8ea0cd24b142d4` |
| Archived workflow SHA-256 | `62ad0bf5a7f859c51947aef22da08d0c919a615552ff38464621b8e6a6ec8bf9` |
| Preservation checks | GitHub size/digest, ZIP CRC and 28 input hashes verified |
| Initialization equivalence | All 860,160 MEM/MIF values identical; unchanged a555 RTL raster byte-identical |

This establishes a completed synthesis result for the minimal initialization
change. It did not qualify the complete core; the subsequent capacity failure
and the current candidate are recorded below.

### Previous integrated candidate capacity failure

Source `360b662de3e1e4d8362f27233e0605efffa17142`,
[run 48189170673](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48189170673),
passed diagram synthesis and simulation but failed the Fitter
with **89,536 combinational nodes against 83,820 available**. The mapped pixel
ROM uses **525 M10K blocks**, metadata **8**, and infrastructure **40**: their
**573-block total exceeds the device's 553**. The HDMI and VGA OSD buffers
mapped to logic instead of block RAM, adding approximately 32,000 ALUT and
66,000 registers together. These resource mappings are the diagnosed capacity
drivers. No corrected implementation is yet qualified, and this run produced
no release RBF or passing full-core timing result.

Its diagram job `147912318585` and simulation job `147912317799` passed;
simulation finished on 9 December at 00:00:48 UTC. Its log records
`ADAPTER_PORTS PASS`, 168 ownership checks, 26 released guards and 83,192
Classic 1P quiet-P2 cycles over 8 P1 reports. Full FPGA job `147922177691`
failed capacity. These results belong to the previous source.

### Isolated ROM-depth comparison

The verified original artefacts of
[run 48197848920](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48197848920),
workflow commit `86b7c413554b1dc26cd6c71c276ddbdc4d64818b`, compare the same
860,160 × 5-bit ROM with and without `max_depth=2048`. Both isolated fits
completed. M10K use fell **525 → 420** (105 blocks, 20%), while ALMs rose
**185 → 741**. Both retained the same **4,300,800 logical bits** and byte-identical
MIF, SHA-256 `3380b5b7ad6a465f0169fa7b3e83de7a70d9cfbfc2e3ba9d13bb8e23777c5fea`.

| Original probe ZIP | Artefact ID | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Baseline | `16233369045` | `482658` | `93988d58da623368fec2716b478811b3c00d5a255a241f9350775d79f9b3bc51` |
| With `max_depth=2048` | `16235066249` | `475428` | `518a2cccffac38cd47142891a474607d8550dd2eebab9aa5f1120e2c6ce8e12b` |

GitHub sizes/digests and ZIP CRCs were verified. The QSF, QPF, timing constraints,
MIF and archived workflow are byte-identical between variants; the sole top-level
RTL difference is the depth attribute. The archived workflow SHA-256 is
`7c8aa0ad0eacd25c4d16c9ab2e8c0221b63c11abcdcaf74ab2117b215e2483a1`.

**Limitation:** Quartus ignored the intended virtual-pin assignments because of
invalid brace-wrapped node names and assignments associated with `sys_top`.
Both fits used **27 physical pins**, with the same configuration. This preserves
the measured ROM-packing comparison but does not demonstrate virtual-pin execution
or qualify whole-core fit, recovered OSD memories, timing, hardware or an RBF.

### Full-core depth candidate and memory-inference attempt

Source `ac356f39b7ea2d9a7a56edea4c424dbb2bec4260`,
[run 48196805034](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48196805034),
passed isolated decoder job `147938618014` and complete simulation job
`147938617614` (finished 9 December at 00:50:22 UTC). FPGA job `147948130915`
failed at **01:17:22 UTC**, compile exit `3`, with **90,068 combinational nodes
against 83,820 available**. Analysis and synthesis completed, and the atlas
actually used **420 M10K**, with **468 mapped M10K total**. The earlier RAM
placement error `170040` was absent, but OSD and other affected automatic RAMs
still had no block-memory implementation. There was no STA report or RBF.
The failed summary's **211% ALM demand is not occupancy of a completed core**.

| Original ac356f ZIP | Artefact ID | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Decoder synthesis | `16232893372` | `513680` | `591e06f43eedda35d2a6f35397b3c273069312dc0d6ffcc089fd28dde8884561` |
| Complete simulation | `16235846986` | `47480` | `d52a05b3b857aeb33ddc5426d48d5e5f72049bbde4f5f45f433547ff42f7b442` |
| Failed FPGA build | `16235884661` | `2722897` | `279a52b983313fb3e76c16eef14f81a8beacb5a29bb17467d1ea8c83fc466f03` |

GitHub sizes/digests and ZIP CRCs were verified. The original map-report SHA-256
is `948a4a67ffe77f204564f46a68ebc910c50f148b59cdfceda6f605a65635b4c7`; the failed
fit-report SHA-256 is `ea4c5961ac82e5d19d46edf7be46ad936dad4aacbe924c1d32a27191cbf897b5`.

The current source `1369827` retains the successful ROM-depth constraint and
adds `set_global_assignment -name SYNTH_RESOURCE_AWARE_INFERENCE_FOR_BLOCK_RAM OFF`
to the staged QSF. Normal minimum-size and automatic-inference options stay
unchanged. This targets early resource-budget suppression of RAM inference;
the new whole-core fit must confirm actual screen-buffer recovery and timing.

A focused staging/archive check passed on local source
`9cf60cb029139ff6408c59f5c1bbecc011519aca`. Its `build.py` is byte-identical to
the published candidate, SHA-256
`cca742618e9d84da1e1c7cc5338b5eb842fe128d2fa233e58d8e78089febe6d8`.
That check preserved all RTL/SDC/QIP bytes and the pinned system files; it made
no Quartus or timing claim. The published source adds only three generic-date
README edits to that local tree. Its own CI results remain required.

## Qualification evidence — pending

The final source suite must include both Enhanced driver regressions,
standalone diagnostics, artwork selection and live controls, PSX/N64 wire
BFMs, classic SNAC readers, native illustrations, guarded ownership, adapter
capacity including NES/SNES dual-to-Classic-1P transitions, independent USB,
unavailable-panel actions and the firmware target
gate. The final source's RTL raster and exact staging receipt must accompany
the original simulation logs. Earlier passes recorded above do not establish
the result for the current memory-inference source,
`1369827e4da73959dff4f0b618a9ba73661ca06d`.

The prepared local qualifier independently checks schema-2 catalogue bindings,
metadata and all MEM/MIF words, reparses the original STA report, and verifies
that both installation packages retain the exact original artefacts and single
RBF. Its complete positive qualification run remains pending until the final
RBF and matching original ZIPs are available. See the
[independent qualification contract](../llapi_tool_package_README.md#independent-local-release-qualification).

| Check | Result to fill from current original artefacts |
| --- | --- |
| Exact integrated source | `1369827e4da73959dff4f0b618a9ba73661ca06d` |
| Candidate CI run and required job conclusions | `48204574922` in progress; `PENDING_FINAL_JOB_RESULTS` |
| Isolated diagram synthesis for final source | Job `147965091923`; **PASS** at 01:26:27 UTC; original artefact verification pending |
| Complete simulation result for final source | Job `147965091403`; Enhanced 1.2 still running at 01:27:52 UTC; `PENDING_FINAL_SIMULATION_RESULT` |
| Schema-2 atlas, complete MEM/MIF equality and metadata receipt | `PENDING_FINAL_ATLAS_QUALIFICATION` |
| Adapter capacity, USB independence, shaded panels and firmware gate | `PENDING_FINAL_SIMULATION_RESULT` for the current source |
| FPGA job / compile / timing exits | Not started; `PENDING_FPGA_RESULT` |
| Clean receipt and exact source/template/driver hashes | `PENDING_SOURCE_IDENTITY_CHECK` |
| Quartus actual version | `PENDING_QUARTUS_ACTUAL`; required Lite 20.1.1 Build 720 |
| MiSTer template | Required `d6324f239f43d3b357ddcd82326e10533e32af6e`; receipt check pending |
| Fitter status and device | `PENDING_FITTER_RESULT` |
| ALMs / registers / memory bits / RAM blocks / DSP / PLLs | `PENDING_FITTER_RESOURCES` |
| Original multicorner timing-report parse | `PENDING_TIMING_ACCEPTANCE` |
| Worst setup slack | `PENDING_SETUP_SLACK` |
| Worst hold slack | `PENDING_HOLD_SLACK` |
| Worst recovery slack | `PENDING_RECOVERY_SLACK` |
| Worst removal slack | `PENDING_REMOVAL_SLACK` |
| Worst minimum pulse-width slack | `PENDING_PULSE_WIDTH_SLACK` |
| Timing corners and report SHA-256 | `PENDING_TIMING_REPORT` |
| RBF byte count | `PENDING_RBF_SIZE` |
| RBF SHA-256 | `PENDING_RBF_SHA256` |
| Source archive SHA-256 | `PENDING_SOURCE_ARCHIVE_SHA256` |
| Original Actions artefact IDs, sizes and ZIP SHA-256 values | `PENDING_ARTIFACT_ORIGINS` |
| Distribution ZIP bytes and SHA-256 | `PENDING_DISTRIBUTION_ZIP` |
| Manual SD ZIP bytes and SHA-256 | `PENDING_MANUAL_ZIP` |
| Local check-only, installation, idempotence, one-core and database checks | `PENDING_PACKAGE_VALIDATION` |
| Independent qualifier report and helper hashes | `PENDING_QUALIFICATION_REPORT` |
| Remote distribution and Downloader verification | `PENDING_REMOTE_VERIFICATION` |
| Physical adapter, controller, rumble and firmware tests | Pending; separate from compilation and simulation |

Acceptance requires finite nonnegative setup, hold, recovery, removal and
minimum pulse-width slack at every reported corner, independently parsed from
the original report. The installation packages must preserve the matching
original artefacts and exact RBF bytes. Local package checks and remote
publication checks must be reported separately.

## Planned installation and migration

The target remains **SNAC+LLAPI Enhanced → Utilities → Controller Lab**.
After qualification, publish both new 20261209 ZIPs and their checksums atomically with
the recovered 1.1.1 package gates and this completed release record. Keep one
current Controller Lab RBF in the active catalogue. Historical bytes remain
recoverable from git.

The [existing installation procedure](Controller-Lab-1.1-20261208.md#installation-and-migration)
and [package contract](../llapi_tool_package_README.md) retain managed-file
conflict and migration checks. Update All removes obsolete files it manages
when its `allow_delete` setting permits RBF deletion. Manually copied older
binaries require manual cleanup; unrelated cores and settings stay unchanged.

## Guides and visual evidence

The following guides and images are pinned to the current integrated source
`1369827e4da73959dff4f0b618a9ba73661ca06d`, including the explicit Classic 1P
selection. Captures demonstrate the renderer with synthetic inputs; final
build and hardware qualification remain separate.

| Guide or image | Final source path |
| --- | --- |
| Portuguese user guide | [README.pt.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/README.pt.md) |
| Revision notes and RTL raster captures | [docs/REVISION-1.1.1.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/REVISION-1.1.1.md) |
| Adapter capacity, GPA 1P and firmware boundary | [docs/ADAPTERS.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/ADAPTERS.md) |
| Native SNAC coverage and wiring | [docs/SNAC.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/SNAC.md) |
| Classic pinouts and timing reference | [docs/SNAC_CLASSIC_REFERENCE.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/SNAC_CLASSIC_REFERENCE.md) |
| Schema-2 artwork and binding-preservation notes | [docs/CONTROLLER_ART_VISUAL_DEVELOPMENT.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/CONTROLLER_ART_VISUAL_DEVELOPMENT.md) |
| Original artwork gallery | [docs/controller-art-gallery.png](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/controller-art-gallery.png) |
| GPA 1P screen with unavailable P2 shaded | [docs/controller-lab-1.1.1-gpa-1p.png](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/controller-lab-1.1.1-gpa-1p.png) |
| SNAC Classic 1P screen with unavailable P2 shaded | [docs/controller-lab-1.1.1-snac-classic-1p.png](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/controller-lab-1.1.1-snac-classic-1p.png) |
| Explicit Classic 1P OSD selection | [docs/osd-snac-classic-1p.png](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/osd-snac-classic-1p.png) |
| OSD previews and provenance | [docs/OSD_PREVIEWS.md](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/1369827e4da73959dff4f0b618a9ba73661ca06d/Utilities/LLAPI-Tool/docs/OSD_PREVIEWS.md) |

Dashboard captures use the RTL renderer with synthetic inputs. OSD previews
combine source menu strings and Main's font with those rasters. They do not
demonstrate a physical connection, motor movement or successful firmware flash.

## Later follow-up

The requested BlisSTer/GPA selector and unavailable-port display are now part of
the integrated candidate described above; final qualification is still pending.
A selectable dashboard/OSD language remains a later feature and is not included
in 1.1.1. A GPA-specific firmware programmer/package also remains unimplemented.
