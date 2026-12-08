# Controller Lab 1.1.1 distribution package

The active catalog contains one **Controller Lab** core in
`_SNAC+LLAPI Enhanced/_Utilities/`. Legacy + Josh, Enhanced 1.2 and
experimental Enhanced 1.3 remain selectable inside that core. Earlier
LLAPI Tool / LLAPI Laboratory binaries are no longer installed by the
periodic distribution workflow; their exact bytes remain in git history.

This CLI prepares and verifies a package locally. It does not download,
build, publish, execute firmware, or modify the distribution index.

## Current package identity

| Item | Controller Lab 1.1.1 |
| --- | --- |
| Channel | `controller_lab` |
| Manifest | Schema 3, project `Controller Lab`, version `1.1.1` |
| Original CI binary | `Controller_Lab_<commit12>.rbf` |
| RBF | `Controller_Lab_YYYYMMDD.rbf` |
| Manual ZIP | `Controller_Lab_MiSTer_YYYYMMDD.zip` |
| Evidence | `docs/Controller-Lab/YYYYMMDD-<commit12>/` |
| Driver receipt | `["legacy-josh", "1.2", "1.3-experimental"]` |

The current channel requires version `1.1.1` in both the manifest and the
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
source commit. The values below are placeholders until that final run has
completed; they are not a recorded source revision or a release qualification.
Choose a new release staging directory so the current published ZIPs and
checksums remain intact while the candidate is verified:

```bash
LLAPI_TOOL_FINAL_ARTIFACTS=/path/to/final/ci/artifacts
LLAPI_TOOL_FINAL_SOURCE=FULL_FINAL_1_1_1_COMMIT_SHA
LLAPI_TOOL_RELEASE_STAGE=/path/to/new/controller-lab-1.1.1

python3 .github/llapi_tool_package.py package \
  --artifacts "$LLAPI_TOOL_FINAL_ARTIFACTS" \
  --source "$LLAPI_TOOL_FINAL_SOURCE" \
  --source-repository MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced \
  --date 20261208 \
  --channel controller_lab \
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261208.zip"
```

The CLI refuses existing output packages. It creates the archive and
`.zip.sha256` sidecar only after validation. The archive contains exactly
one RBF, complete corresponding staged sources, licenses, original build
receipts and compiler reports, and the matching firmware companion.
The source branch does not replace the required full commit and matching build
receipt. The current CLI does not fetch or infer a GitHub run or source SHA.

Qualification requires Quartus Lite 20.1.1 Build 720, a clean source tree,
the pinned MiSTer template, successful compile and timing exit codes, and
an independently reparsed original multicorner timing report. All five
categories (setup, hold, recovery, removal and minimum pulse width) must pass
at each reported corner, with at least three slow/fast corners and finite
nonnegative slack. Physical controller, adapter and rumble validation is
recorded separately as pending.

## Firmware companion

The service remains under `LLAPITool/Firmware/` for compatibility. Its
manifest project is `Controller Lab Firmware`, with the exact core-name list
`["Controller Lab", "LLAPI Laboratory", "LLAPI Tool", "BlisSTerUpdater"]`.
Each runtime byte is derived from the same clean compiled source archive.
The BlisSTer firmware, ARM programmer and historical updater source archive
retain their fixed hashes and provenance. Packaging cannot substitute a
GamerPro image or a different programmer under this identity.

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
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261208.zip" \
  --sha256-file "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261208.zip.sha256" \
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

Revision `1.1.1` uses the same release date, `20261208`, and the same catalog
path, `Controller_Lab_20261208.rbf`, as `1.1`. Prepare it in fresh distribution
staging; a different existing RBF under that same name remains a conflict.
The qualified replacement therefore keeps one current catalog entry without
relaxing the installer's ownership, collision or migration checks.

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
  --archive "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261208.zip" \
  --sha256-file "$LLAPI_TOOL_RELEASE_STAGE/Controller-Lab-20261208.zip.sha256" \
  --output "$LLAPI_TOOL_RELEASE_STAGE/Controller_Lab_MiSTer_20261208.zip"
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
