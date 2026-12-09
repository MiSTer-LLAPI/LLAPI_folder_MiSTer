# Controller Lab 1.1.1 distribution package

**Preparation only — `PENDING_BUILD_QUALIFICATION`.** The published packages
remain the qualified **1.1** release dated **20261208**. This document describes the prepared 1.1.1
package gate and independent local qualifier for the integrated candidate.
Its candidate source is `1369827e4da73959dff4f0b618a9ba73661ca06d`, tree
`8435cc2b124d343230e9a90beba2485921190d7f`, with run `48204574922` in progress
since 9 December at 01:24:31 UTC. Three added build-script lines set
`SYNTH_RESOURCE_AWARE_INFERENCE_FOR_BLOCK_RAM OFF`; the native 2048 × 5 atlas,
RTL, assets and existing size/inference rules remain unchanged. Screen-buffer
RAM recovery must be confirmed by the complete build. Previous source `ac356f`
passed simulation but failed Fitter capacity at 01:17:22 UTC, despite its
420-block atlas and 468 mapped M10K total; OSD/other automatic RAMs stayed in logic.
No RBF was produced. See the [release record](releases/Controller-Lab-1.1.1-20261209.md#full-core-depth-candidate-and-memory-inference-attempt)
for archived evidence. Current simulation, fit/timing, original artefact checks
and package qualification remain pending. Isolated diagram synthesis passed
at 01:26:27 UTC; at 01:27:52 UTC the complete simulation was still running the
Enhanced 1.2 regression, with FPGA compilation waiting for it.

The active catalog contains one **Controller Lab** core in
`_SNAC+LLAPI Enhanced/_Utilities/`. Legacy + Josh, Enhanced 1.2 and
experimental Enhanced 1.3 remain selectable inside that core. Earlier
LLAPI Tool / LLAPI Laboratory binaries are no longer installed by the
periodic distribution workflow; their exact bytes remain in git history.

This CLI prepares and verifies a package locally. It does not download,
build, publish, execute firmware, or modify the distribution index.

## Candidate package contract

| Item | Controller Lab 1.1.1 |
| --- | --- |
| Channel | `controller_lab` |
| Manifest | Schema 3, project `Controller Lab`, version `1.1.1` |
| Original CI binary | `Controller_Lab_<commit12>.rbf` |
| RBF | `Controller_Lab_YYYYMMDD.rbf` |
| Manual ZIP | `Controller_Lab_MiSTer_YYYYMMDD.zip` |
| Evidence | `docs/Controller-Lab/YYYYMMDD-<commit12>/` |
| Driver receipt | `["legacy-josh", "1.2", "1.3-experimental"]` |

The prepared 1.1.1 gate requires version `1.1.1` in both the manifest and the
clean compiled `source_identity.json`. A `1.1` receipt or manifest is rejected;
changing a ZIP name or its outer checksum does not qualify an older build.
The selected full source commit, binary digest, source inventory and original
compiler/timing evidence are checked independently; a matching version label
alone cannot qualify an artifact. Enhanced 1.2 and Legacy retain their
published fixed SHA-256 pins. The 1.3 digest must match its archived source.
The compiled binary name is checked against the selected commit before the
public dated name is assigned. Internal Quartus project/report names remain
`LLAPITest`, and the corresponding source archive remains
`LLAPITest-sources.tar.gz`.

Schema 1 (`llapi12`) and schema 2 (`llapi13_experimental`) remain readable
for historical verification. They retain their original format and
per-channel installation behavior. The distribution workflow uses only
schema 3 and does not reinstall these old channels.
Historical schema 3 revision `1.1` remains in git with its corresponding
packager and evidence. This current gate accepts only revision `1.1.1`.

Package schema 3, artwork schema 2 and the independent qualifier's report
schema are separate contracts. The integrated candidate supplies 83 nonempty
controller illustrations plus an empty RAW entry, schema-2 resting colors and
the equivalent MEM/MIF pixel assets. It also introduces the BlisSTer 2P / GPA
Advanced 1P selector, unavailable native-slot masks and shaded panels, SNAC
capacity checks, independent generic USB slots and the BlisSTer-only firmware
action gate. These features must be bound to the final archived source and
its original simulation/build evidence; a version string cannot establish them.

The explicit **Classic 1P** SNAC adapter uses code `3` for classic protocols
`0..10` only, preserving `0` for Classic 7pin-mini, `1` for PSX dual port and
`2` for N64 four port. NES/SNES users can therefore select physical single-port
wiring instead of the reader's maximum dual-port capacity. Classic 1P keeps the
existing P1 routing, shades unavailable native P2, leaves its serial clock
released and publishes no native P2 reports. PSX/N64 with code `3` are invalid;
N64 mini continues to use code `0`. MiSTer USB in P2 remains independent,
including its input and motor requests. This is a wiring selection, not
automatic detection of a connected controller.

## Native SNAC qualification

Controller Lab `1.1.1` also requires the complete native SNAC integration in
the archived staged sources:

- `rtl/llapi_snac_classic.sv`
- `rtl/llapi_snac_psx.sv`
- `rtl/llapi_snac_n64.sv`
- `rtl/llapi_snac_bus.sv`
- `rtl/llapi_snac_map.sv`
- `docs/SNAC.md`

Every required file must be nonempty. Each SNAC RTL file must occur exactly
once as a `SYSTEMVERILOG_FILE` assignment in `files.qip`; simulation's RTL
glob alone does not establish that Quartus compiled the reader. Any additional
archived `rtl/llapi_snac_*.sv` file is subject to the same inclusion and
receipt checks.

The compiled `source_identity.json` must contain the exact `snac` object
produced by the source build script: the SHA-256 of `files.qip`, a `sources`
entry with the SHA-256 and integer byte count of every archived SNAC RTL file,
`experimental: true`, and `physical_hardware_validated: false`. Missing,
additional or mismatched receipt fields are rejected, including numeric values
substituted for the validation booleans. The general source hash inventory
also covers `docs/SNAC.md` and every other archived file.

These checks run during packaging and again before installation or manual ZIP
creation. Updating the ZIP checksum, package manifest and general source hash
inventory cannot hide a mismatch with the compiled SNAC receipt. SNAC remains
experimental with physical adapter/controller validation pending. Historical
schema 1 and schema 2 packages retain their original requirements and do not
need SNAC sources or a SNAC receipt.

## Prepare a qualified release

Use the completed CI artifact directory from the exact final `controller-lab`
source commit. The source/run identities below name the current memory-inference
candidate, retaining `max_depth=2048` and Classic 1P. It has no RBF available yet. Use these commands
only after its complete simulation, FPGA build and timing pass and the original
artefacts have been verified.
These commands are a preparation recipe, not a recorded release qualification.
Choose a new release staging directory so the current published ZIPs and
checksums remain intact while the candidate is verified:

```bash
LLAPI_TOOL_FINAL_ARTIFACTS=/path/to/final/ci/artifacts
# Final integrated source; use its matching original CI artefacts.
LLAPI_TOOL_FINAL_SOURCE=1369827e4da73959dff4f0b618a9ba73661ca06d
LLAPI_TOOL_RELEASE_STAGE=/path/to/new/controller-lab-1.1.1

python3 .github/llapi_tool_package.py package \
  --artifacts "$LLAPI_TOOL_FINAL_ARTIFACTS" \
  --source "$LLAPI_TOOL_FINAL_SOURCE" \
  --source-repository MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced \
  --date 20261209 \
  --channel controller_lab \
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip"
```

The CLI refuses existing output packages. It creates the archive and
`.zip.sha256` sidecar only after validation. The archive contains exactly
one RBF, complete corresponding staged sources, licenses, original build
receipts and compiler reports, and the matching firmware companion.
The source branch does not replace the required full commit and matching build
receipt. The current CLI does not fetch or infer a GitHub run or source SHA.
Retain the unmodified original FPGA and simulation download ZIPs for the
independent qualification step. The packaging input directory must contain all
FPGA artefact members at its root and all simulation artefact members under
`simulation/`, preserving their relative paths and bytes. The package places
the RBF under `binary/`, the complete staged source archive under `source/`,
other FPGA members under `evidence/`, and simulation members under
`evidence/simulation/`. Filtering logs or recreating a receipt would fail the
original-member comparison.

Qualification requires Quartus Lite 20.1.1 Build 720, a clean source tree,
the pinned MiSTer template, successful compile and timing exit codes, and
an independently reparsed original multicorner timing report. All five
categories (setup, hold, recovery, removal and minimum pulse width) must pass
at each reported corner, with at least three slow/fast corners and finite
nonnegative slack. Physical controller, adapter and rumble validation is
recorded separately as pending.

The completed [MIF diagnostic run 48180878353](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48180878353)
supports the initialization change: the a555 video context passed Analysis &
Synthesis in 2 min 40 s with the correct 860,160 × 5-bit ROM. It did not run
Fitter or STA, did not contain the final artwork/adapter integration and did not
produce a release RBF. It cannot qualify the final integrated source or replace
the required complete results from run `48204574922`.

## Firmware companion

The service remains under `LLAPITool/Firmware/` for compatibility. Its
manifest project is `Controller Lab Firmware`, with the exact core-name list
`["Controller Lab", "LLAPI Laboratory", "LLAPI Tool", "BlisSTerUpdater"]`.
Each runtime byte is derived from the same clean compiled source archive.
The BlisSTer firmware, ARM programmer and historical updater source archive
retain their fixed hashes and provenance. Packaging cannot substitute a
GamerPro image or a different programmer under this identity.

In the integrated core, new package-check, prepare and start-flash actions are
allowed only for LLAPI / BlisSTer. Firmware mode locks the adapter and USER-mode
selectors while retaining Cancel and RESET-release acknowledgement for an
existing session. GPA and SNAC cannot start the BlisSTer package. A GPA-specific
firmware package/programmer is not included; this runtime target gate is
separate from the package's byte and provenance checks.

Installation verifies and copies files only. It never starts the helper,
changes startup, opens USB/UART or flashes a device. The user-facing script
`Scripts/llapi_tool_firmware_install.sh` installs the check-only watcher when
run. See `LLAPITool/Firmware/README.md` for the firmware procedure.

An existing managed companion can be migrated from both old catalog names
or from an earlier Controller Lab package only when its manifest is complete
and every managed runtime file matches its recorded hash. User-edited or
incomplete runtime bundles cause failure before writes. The published
catalog-only Laboratory rename is recognized without treating it as a new
compiled source.

## Single current core in the distribution

```bash
python3 .github/llapi_tool_package.py install \
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip" \
  --sha256-file "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip.sha256" \
  --target "$LLAPI_TOOL_RELEASE_STAGE/distribution" \
  --check-only
```

Remove `--check-only` to install. The distribution workflow invokes this
before renaming `_LLAPI Enhanced` to `_SNAC+LLAPI Enhanced`. The RBF name
already is Controller Lab; the old catalog-only renamer is no longer run.

After every package member and destination conflict has been checked, the
installer writes the new files, writes the RBF last, then removes only these
recognized dated predecessors in the staging Utilities directory:

- `LLAPI_Tool_YYYYMMDD.rbf`
- `LLAPI_Tool_13_Experimental_YYYYMMDD.rbf`
- `LLAPI_Laboratory_YYYYMMDD.rbf`
- `LLAPI_Laboratory_13_Experimental_YYYYMMDD.rbf`
- older `Controller_Lab_YYYYMMDD.rbf`

Unrelated tools and custom names remain untouched. Existing newer dated
versions, conflicting bytes under the current name, symlinks, unsafe archive
paths, duplicate members or mismatched evidence cause failure before writes.
Repeated installation of the same verified release is idempotent.

Revision `1.1.1` is prepared with date `20261209` and catalog path
`Controller_Lab_20261209.rbf`. The previously qualified `1.1` release and its
downloads retain date `20261208` while this candidate remains pending.
Prepare the new release in fresh distribution staging. After qualification,
the installer replaces the recognized older dated core, keeping one current
catalog entry under its existing ownership, collision and migration checks.

After qualification, publish the updated gate and the new package/checksum
together at the paths used by `.github/update_distribution.sh`. Publishing
the version gate alone would reject the still-current `1.1` package. Historical
release notes and their qualification records are not rewritten by this CLI.

The generated Update All database therefore contains just the current RBF.
The official Downloader identifies obsolete paths from its local managed
file store and removes them when `allow_delete` permits RBF deletion
(`ALL` or `OLD_RBF`; `NONE` preserves them). It does not infer ownership of
manually copied files. See the upstream
[index comparison](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/jobs/process_db_index_worker.py)
and [removal policy](https://github.com/MiSTer-devel/Downloader_MiSTer/blob/5d0771359ae396aaea64453e6791ac87781d78f4/src/downloader/online_importer.py).
No broad filesystem deletion rule is added to the database generator.

## Manual SD-root ZIP

```bash
python3 .github/llapi_tool_package.py sd-package \
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip" \
  --sha256-file "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip.sha256" \
  --output "$LLAPI_TOOL_RELEASE_STAGE/Controller_Lab_MiSTer_20261209.zip"
```

This runs the verified installer in temporary staging and produces a ZIP
that can be extracted into the MiSTer SD root. It contains one RBF, the
firmware companion, sources/licenses/evidence, `Controller_Lab_README.txt`
and `Controller_Lab_MANIFEST.json`. The manifest identifies revision `1.1.1`,
the exact source commit and updater package, and the size and SHA-256 of
every other member. A `.zip.sha256` sidecar is also generated.

Extracting a ZIP cannot remove old manually copied RBFs. The included
instructions list the exact dated predecessor names to remove from Utilities
while retaining other cores and settings. Existing Update All installations
use the managed-file removal behavior described above.

## Independent local release qualification

After creating both candidate packages, run `.github/qualify_controller_lab.py`
against the **unmodified original FPGA and simulation download ZIPs**. It uses
the reviewed local `llapi_tool_package.py` gate for parsing and installation,
and the local `calculate_db.py` for database generation. It does not execute
the source archive's `build.py`, artwork generator or firmware helper. Inputs
and local helper files are hashed again at the end to reject changes during
qualification.

The qualifier checks the following evidence together:

- Original ZIP SHA-256 values, optional independently supplied byte counts,
  safe members and complete FPGA outputs. The exact final source, clean receipt,
  pinned template, driver hashes, full source inventory, native SNAC QIP/receipt
  and firmware companion must pass the package gate.
- Every original artefact member retained byte-for-byte, with FPGA evidence at
  `evidence/` and simulation at `evidence/simulation/`; the single original RBF
  and complete staged source archive retain their bytes in their package paths.
- A fresh parse of the original STA report, including setup, hold, recovery,
  removal and minimum pulse width at every reported corner. The package's
  recorded acceptance does not replace this parse.
- Original Enhanced 1.2, Enhanced 1.3 and standalone completion markers,
  including `PASS snac classic:`, `snac_psx_tb PASS wire timing`,
  `snac_n64_tb PASS wire timing`, `PASS SNAC art:` and
  `PASS emu SNAC ownership:`. The simulation staging identity must match the
  FPGA source/template/drivers/artwork/SNAC receipt. PNG CRCs and the exact
  decoded 640 × 480 pixels are compared with the complete PPM raster.
- Check-only installation with no target writes, actual installation in isolated
  temporary staging, idempotent reinstallation, exactly one Controller Lab RBF
  and preservation of an unrelated sentinel file.
- The manual SD ZIP's exact helper-derived layout, per-member sizes/hashes,
  manifest and byte-identical single RBF; then a locally generated Downloader
  database with one corresponding utility entry and the exact RBF size/MD5.

### Independent schema-2 artwork checks

The qualifier rebuilds each metadata record from the archived catalogue. It
checks the 84 sequential artwork IDs, the empty RAW slot, 83 nonempty pictures,
manual/automatic selector bindings, palettes, 24 ordered controls and axis
descriptors. For artwork schema 2 it validates 24 three-bit resting palette
indices in bits 400–471, the enable flag at bit 472 and zero reserved padding
in bits 473–511. The original 400-bit descriptor layout remains unchanged.
It compares the packed records with all **2,688 16-bit metadata words**.

The pixel MEM must contain exactly **860,160 five-bit LF-ended binary words**.
Schema 2 additionally requires the MIF in the generated-file inventory and
compiled artwork receipt. The independent MIF parser accepts the reviewed
5-bit/860,160-word header, hexadecimal addresses, five-bit binary values and
single-address or equal-value range records. Addresses must cover the complete
array in order without gaps, overlap, reversal or overflow. Every decoded span
is compared directly with its MEM words; hashes alone do not establish this
equivalence. Catalogue hashes, dimensions and the RTL catalogue header must
also agree. Artwork schema 1 remains readable for its earlier metadata layout;
this integrated candidate uses schema 2. Neither rasterizer execution nor
physical-controller testing is claimed by this local checker.

### Run the qualifier

Replace every pending artefact field below with independently obtained metadata
for the final run identified here. Keep the original ZIPs distinct from
reconstructed/extracted packaging inputs. `--output` must name a **new** file: the qualifier refuses to
overwrite a report, including a previous failure report.

```bash
# Final integrated source run; qualification requires its completed artefacts.
LLAPI_TOOL_FINAL_CI_RUN=48204574922

python3 .github/qualify_controller_lab.py \
  --source "$LLAPI_TOOL_FINAL_SOURCE" \
  --ci-run "$LLAPI_TOOL_FINAL_CI_RUN" \
  --fpga-zip /path/to/original-fpga.zip \
  --fpga-artifact-id PENDING_FPGA_ARTIFACT_ID \
  --fpga-sha256 PENDING_FPGA_ZIP_SHA256 \
  --fpga-zip-bytes PENDING_FPGA_ZIP_BYTES \
  --simulation-zip /path/to/original-simulation.zip \
  --simulation-artifact-id PENDING_SIMULATION_ARTIFACT_ID \
  --simulation-sha256 PENDING_SIMULATION_ZIP_SHA256 \
  --simulation-zip-bytes PENDING_SIMULATION_ZIP_BYTES \
  --distribution-zip "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip" \
  --distribution-sidecar "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261209.zip.sha256" \
  --sd-zip "$LLAPI_TOOL_RELEASE_STAGE/Controller_Lab_MiSTer_20261209.zip" \
  --sd-sidecar "$LLAPI_TOOL_RELEASE_STAGE/Controller_Lab_MiSTer_20261209.zip.sha256" \
  --output "$LLAPI_TOOL_RELEASE_STAGE/qualification.json"
```

The JSON records local checks, input/helper hashes, source identity, original
artefacts, timing, artwork, package/RBF digests and the local installation and
database results. A failed qualification records `FAIL` with its reason and
returns failure. A successful local result does **not** check GitHub job
conclusions, prove the operator-supplied run/artefact metadata, fetch the remote
distribution or validate hardware. Those fields remain explicitly false and
the external checks remain listed in the report. Verify the exact remote
source/jobs and original artefact metadata separately, then verify published
bytes and Downloader state after publication. The complete positive run for the
integrated candidate remains `PENDING_QUALIFICATION_REPORT` until its final RBF
and matching artefacts are available.

## Offline regression checks

```bash
python3 -m unittest discover -s .github/tests -p 'test_*.py'
bash -n .github/update_distribution.sh
```

Fixtures are synthetic, use temporary directories, and are never release
packages. Tests include all three driver receipts, source/version binding,
firmware provenance and runtime hashes, migration from the published
Laboratory companion, single-core cleanup, preservation of unrelated files,
check-only/idempotence, newer-version and symlink rejection, and the manual
ZIP identity. Old `1.1` receipts/manifests and conflicting same-date RBFs are
rejected before writing. SNAC cases cover all five missing/empty readers or
integration modules, missing/empty protocol documentation, omitted/duplicate
QIP assignments, changed source/QIP bytes, incomplete or malformed receipts,
additional archived SNAC RTL, and installer revalidation after inner and outer
hashes have been rewritten. Historical schema 1/2 checks remain covered.
