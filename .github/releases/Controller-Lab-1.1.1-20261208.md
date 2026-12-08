# Controller Lab 1.1.1 — 8 December 2026

**DRAFT — `PENDING_BUILD_QUALIFICATION`.** The source below is published, but
the replacement RBF and installation packages are not qualified or published.
The current distribution remains Controller Lab 1.1. Complete the pending
fields from this exact source's original CI artefacts, then perform the package
and remote publication checks before replacing either download. Physical
MiSTer, adapter, controller, rumble and firmware-programming tests remain
separate and pending.

## Release identity

| Item | Value |
| --- | --- |
| Application / OSD | Controller Lab 1.1.1 |
| Source repository | [MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced) |
| Candidate source commit | [`a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8) |
| Source branch | `controller-lab` |
| Candidate CI run | [48167278258](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48167278258) |
| Isolated diagram synthesis job | `147835416663`; **PASS**, module synthesis in 9 seconds |
| Complete simulation job | `147835417331`; **PASS**, including both driver regressions, standalone diagnostics and the RTL raster |
| Full FPGA job | `147846607015`; in progress, started 21:54:27 UTC |
| Planned distribution channel | `controller_lab`; schema 3; project `Controller Lab`; version `1.1.1` |
| Planned menu RBF | `_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_20261208.rbf` |
| Expected original CI binary | `Controller_Lab_a5554d5e6657.rbf` |
| Planned distribution archive | `.github/Controller-Lab-20261208.zip` |
| Planned manual SD-root archive | `.github/releases/Controller_Lab_MiSTer_20261208.zip` |
| Planned evidence directory | `docs/Controller-Lab/20261208-a5554d5e6657/` |
| Expected source archive | `LLAPITest-sources.tar.gz` |

The dated ZIP paths currently contain the preceding qualified 1.1 release.
They must not be described as 1.1.1 downloads until their bytes and manifests
have been replaced and independently checked. The two planned installation
packages must contain the same single qualified RBF.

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
words, each followed by LF, loaded with `$readmemb`. Separate metadata remains
16-bit hexadecimal. The old two-digit pixel HEX representation caused a
Quartus width-warning flood; the binary format preserves every decoded pixel
value without increasing the ROM width or suppressing warnings globally.

The source archive includes the catalogue, generator, ROM data and original MIT
artwork notice. Pillow 13.0.0 is pinned for regeneration; Quartus staging checks
hashes and formats without installing Pillow. Actual M10K placement, resource
usage and timing still require the complete FPGA result for the candidate
source. The prior 1.1 measurements are not reused as evidence for this build.

## Experimental native SNAC

The OSD offers **13 explicit native protocol selections**. Selection chooses
the illustration and the documented button labels; complete native reports
drive the highlights. A selected protocol is not automatic identification of an
adapter, cable or physical controller model.

| Selection | Required routing | Native controller ports within this reader |
| --- | --- | --- |
| NES / Famicom standard pad | Classic seven-signal interface | P1 and P2 with the appropriate dual adapter |
| SNES standard pad | Classic seven-signal interface | P1 and P2 with the appropriate dual adapter |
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
flashing procedure. Merely loading the core does not flash firmware.
GamerPro Advanced firmware is not supplied by this revision; its firmware must
not be confused with the BlisSTer image.

## Compiler diagnosis and candidate correction

The preceding candidate `68d0d47a512c5ce578e269680f60563270d74896`
([run 48129274427](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48129274427))
passed simulation, but the full compiler stopped producing messages at
18:44:03 UTC during elaboration of `llapi_diagram_state`. The run was cancelled
at 21:29:33 UTC after **2 h 45 min 30 s** without new compiler output.
The preserved FPGA artefact contains only the compile log and Quartus version:
there is no completed synthesis, Fitter, STA report, build receipt or RBF.
The last observed module does not by itself prove the compiler's internal cause.

The current candidate moves the native SNAC slot bypass outside the legacy
label-decoding function. That function is byte-identical to the compiled 1.1
implementation. Local validation passed **776,832 differential slot checks**
against the original SNAC decoder and the existing `diagram_tb`, preserving
labels, canonical slots, LLAPI/USB mappings and frame sequencing.

A separate CI job synthesizes the real diagram module with the same pinned
Quartus image and a **180-second process limit**. It runs in parallel with the
unchanged complete simulation suite. Both must pass before the complete FPGA
job starts. This isolated synthesis cannot qualify a core or supply its final
resource use; the full compilation and five timing categories remain mandatory.

The isolated job passed in the current run: module synthesis completed in nine
seconds with zero errors. The reported 1,067 logic cells and 142 registers are
for this isolated module, **not final core ALM/resource figures**. Its original
artefact is `16220014173`, 513,241 bytes, SHA-256
`ff1224811ee2293ff97c46d64a1a5f320e754910de7ea644e50f9275494d5bf9`.
The compiled module SHA-256 is
`1941b66e09133005d9dce226b1187c4cba6fd74e5976ab5040768402be8ed406`.
The complete source's simulation and FPGA build remain separate gates.

The cancelled run's original downloads were checked against GitHub metadata:

| Artefact | ID | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Simulation | `16199678090` | 46,302 | `be3e799661a1b1c24b9aa65c8896e1b2a6b2d1757c2934d54d3469b99f0be625` |
| Incomplete FPGA | `16219333732` | 8,993 | `d7f029c21a140991c78df6373325bd81d2e5a39d876534f853304125fb547617` |
| Startup preflight | `16219427484` | 90,698 | `d262502f34863900cbf861e529c1a07040ccaebae24fd2300b6f32e383422515` |

These records explain the interrupted candidate. They are **not** release
evidence for the current candidate's complete build.

## Qualification evidence — pending

The existing source suite includes 2,328 artwork-selector checks, 114
axis/trigger RGB checks, 995 classic SNAC checks, PSX/N64 wire BFMs, 715 native
drawing checks and 46 integrated ownership checks with fourteen released
handoff guards. The source guide records the prior local passes. The current candidate's complete
simulation also passed. Its original artefact `16221588879` is 46,300 bytes,
SHA-256 `c2b57dbeb15435fe7eff5ccf8e99c56efe92a01e4bcdc57940c74590c74bfe77`;
its ZIP bytes, checksum and member CRCs match the preserved download. The full
FPGA and package results must still be recorded below; previous results and a
matching version string cannot replace them.

| Check | Result to fill from current original artefacts |
| --- | --- |
| Isolated diagram synthesis | **PASS**; job `147835416663`, 9 seconds, zero errors; isolated module only |
| Complete simulation result | **PASS**; job `147835417331`, Enhanced 1.2, Enhanced 1.3, standalone diagnostics, SNAC readers/ownership and RTL raster |
| FPGA job / compile / timing exits | `PENDING_FPGA_RESULT` |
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
| Remote distribution and Downloader verification | `PENDING_REMOTE_VERIFICATION` |
| Physical adapter, controller, rumble and firmware tests | Pending; separate from compilation and simulation |

Acceptance requires finite nonnegative setup, hold, recovery, removal and
minimum pulse-width slack at every reported corner, independently parsed from
the original report. The installation packages must preserve the matching
original artefacts and exact RBF bytes. Local package checks and remote
publication checks must be reported separately.

## Planned installation and migration

The target remains **SNAC+LLAPI Enhanced → Utilities → Controller Lab**.
After qualification, update both dated ZIPs and their checksums atomically with
the recovered 1.1.1 package gates and this completed release record. Keep one
current Controller Lab RBF in the active catalogue. Historical bytes remain
recoverable from git.

The [existing installation procedure](Controller-Lab-1.1-20261208.md#installation-and-migration)
and [package contract](../llapi_tool_package_README.md) retain managed-file
conflict and migration checks. Update All removes obsolete files it manages
when its `allow_delete` setting permits RBF deletion. Manually copied older
binaries require manual cleanup; unrelated cores and settings stay unchanged.

## Guides and visual evidence

- [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/README.pt.md)
- [Revision notes and RTL raster captures](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/REVISION-1.1.1.md)
- [Native SNAC coverage and wiring](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/SNAC.md)
- [Classic pinouts and timing reference](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/SNAC_CLASSIC_REFERENCE.md)
- [Original artwork gallery](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/controller-art-gallery.png)
- [OSD previews and provenance](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/a5554d5e6657b9a5fa4a39dc0ac19e179bbaf3d8/Utilities/LLAPI-Tool/docs/OSD_PREVIEWS.md)

Dashboard captures use the RTL renderer with synthetic inputs. OSD previews
combine source menu strings and Main's font with those rasters. They do not
demonstrate a physical connection, motor movement or successful firmware flash.

## Requested for the next revision

Add an explicit LLAPI adapter selector for **BlisSTer** and **Gamer-Pro Advanced**,
independent of the Legacy/Enhanced driver version and controller guide. The
selected adapter should be visible on the dashboard and use communication
defaults verified for that hardware. Firmware actions must retain distinct
targets and compatibility checks: the BlisSTer firmware must not be offered as a
Gamer-Pro Advanced update. This is a recorded follow-up request, not functionality
implemented or qualified by this 1.1.1 candidate.
