# Controller Lab distribution packages

The active catalog contains one **Controller Lab** core in
`_Enhanced SNAC+LLAPI/_Utilities/`. Legacy + Josh, Enhanced 1.2 and
experimental Enhanced 1.3 remain selectable inside that core. Earlier
LLAPI Tool / LLAPI Laboratory binaries are no longer installed by the
periodic distribution workflow; their exact bytes remain in git history.

This CLI prepares and verifies a package locally. It does not download,
build, publish, execute firmware, or modify the distribution index.

## Package identity

| Item | Controller Lab |
| --- | --- |
| Channel | `controller_lab` |
| Manifest | Schema 3, project `Controller Lab`, compiled version `1.1`, `1.1.1`, `1.1.2`, `1.1.3` or `1.2.0` |
| Original CI binary | `Controller_Lab_<commit12>.rbf` |
| RBF | `Controller_Lab_YYYYMMDD.rbf` |
| Manual ZIP | `Controller_Lab_MiSTer_YYYYMMDD.zip` |
| Evidence | `docs/Controller-Lab/YYYYMMDD-<commit12>/` |
| Driver receipt | `["legacy-josh", "1.2", "1.3-experimental"]` |

The manifest revision must match the clean compiled `source_identity.json`.
Packaging copies that exact revision into the manifest and manual-install
instructions. Only the revisions listed above are accepted. The driver
identifier `1.2` is invalid as a Controller Lab release number. Existing
1.1 through 1.1.3 archives and their original checksums remain valid for
verification and managed upgrades.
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

For channel `controller_lab`, only compiled versions **1.1.3** and **1.2.0**
use the new public directory in generated packages. `FINAL` remains the
historical `_SNAC+LLAPI Enhanced/_Utilities` path. The function
`final_directory(channel, version)` selects `_Enhanced SNAC+LLAPI/_Utilities`
for these two revisions. Older
Controller Lab versions and both legacy channels retain their original
package layouts, runtime manifests and manual ZIP bytes. This rule does not
automatically apply to a future version or an unrelated channel.

## Prepare a qualified release

Use the completed artifact directory from the exact final source commit:

```bash
python3 .github/llapi_tool_package.py package \
  --artifacts /path/to/final/artifacts \
  --source FULL_FINAL_COMMIT_SHA \
  --source-repository MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced \
  --date 20261210 \
  --channel controller_lab \
  --archive .github/Controller-Lab-1.2.0-20261210.zip
```

The examples use a 1.2.0 candidate dated 10 December 2026. Use the actual
release date consistently in all commands and keep earlier packages and
checksums intact. The CLI refuses existing output packages. It creates the archive and
`.zip.sha256` sidecar only after validation. The archive contains exactly
one RBF, complete corresponding staged sources, licenses, original build
receipts and compiler reports, and the matching firmware companion.

For a qualified 1.1.1 build distributed on 9 December 2026, use
`--date 20261209` and a new `.github/Controller-Lab-20261209.zip` output. Keep the
20261208 package and active distribution selector unchanged until the new
build and package pass all checks. Update the selector in
`.github/update_distribution.sh` on the `develop` branch only when the
replacement is ready: the periodic workflow assembles `main` from `develop`.
Creating or checking a candidate package does not update the current RBF
or `llapidb.json.zip`.

For another qualified patch on the same date, preserve all earlier packages
and checksums by choosing a fresh output. For 1.1.3, use
`.github/Controller-Lab-1.1.3-20261209.zip`. Keep the required dated manual ZIP
name in the new directory
`.github/releases/1.1.3/Controller_Lab_MiSTer_20261209.zip`. Retain both the
1.1.1 packages (`Controller-Lab-20261209.zip` and the unversioned manual path)
and the 1.1.2 packages (`Controller-Lab-1.1.2-20261209.zip` and the `1.1.2/`
manual directory), including their original checksum sidecars. Verify the new
package in a fresh staging directory, as the distribution workflow does;
the installer still rejects different bytes under an existing same-date RBF
name. The source-specific evidence directory distinguishes the revisions.
After publication, verify the catalog hash and the installed binary digest:
the unchanged dated RBF name alone cannot identify the new patch.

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
Runtime files come from the same clean compiled source archive. Versions
1.1.3 and 1.2.0 use the same narrowly defined distribution derivation below.
Earlier revisions retain their original runtime bytes.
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

### Reviewed folder relocation for 1.1.3 and 1.2.0

The compiled source archive, source inventory, original build receipt and RBF
remain byte-identical to the accepted CI artifacts. The distributor changes
only the following line in the **installed copy** of
`firmware/install/install.py`, at runtime path
`LLAPITool/Firmware/install.py`:

```python
CORE_PREFIX = "_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_"
```

becomes:

```python
CORE_PREFIX = "_Enhanced SNAC+LLAPI/_Utilities/Controller_Lab_"
```

The original must contain exactly one complete matching line, including its
newline, and match SHA-256
`0b5ecbea2d3b24d603c7b1d8cfa676d5a9caa1b96e9bca23eaba9a0362536f6a`.
The derived 9,583-byte file must match SHA-256
`3c170bca24efa3c99f163387124962676a49f1bbb67dbddd1c655b9600b1bf35`.
Any other source bytes, missing/duplicate line or different result cause
failure before an output package is written. Packaging never imports or
executes the archived installer.

The runtime manifest records the old and new RBF paths and a `distribution`
record for channel `controller_lab` with the exact compiled version,
either `1.1.3` or `1.2.0`. Its
`installer_derivation` records the source/runtime paths, both fixed hashes,
the exact old/new lines and the one-line replacement operation. Its `files`
hashes cover the derived installer and the unchanged RBF at the new path.
Every package verification reconstructs this runtime from the original
archive and compares all bytes, including the derivation record. Recomputing
an outer ZIP checksum or manifest cannot authorize another modification.

A managed Controller Lab predecessor can use either of the two explicit
public directory names. A predecessor using the new name must have the exact
reviewed derivation record for an allowed relocation version and the pinned
derived installer hash. Runtime hashes, symlink checks, same-name RBF
conflicts and checks before writes remain mandatory. Historical LLAPI Tool
and Laboratory companion identities retain only their original prefix.

## Single current core in the distribution

```bash
python3 .github/llapi_tool_package.py install \
  --archive .github/Controller-Lab-1.2.0-20261210.zip \
  --sha256-file .github/Controller-Lab-1.2.0-20261210.zip.sha256 \
  --target /path/to/distribution-staging \
  --check-only
```

Remove `--check-only` to install. Staging remains `_LLAPI Enhanced`; the
distribution workflow invokes this before its existing intermediate rename
to `_SNAC+LLAPI Enhanced` and final public rename to `_Enhanced SNAC+LLAPI`.
Keep the final migration block introduced by PR 28 when updating the package
selector. The installer refuses a target that already contains either public
directory. It does not rename the public distribution or modify the catalog.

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
  --archive .github/Controller-Lab-1.2.0-20261210.zip \
  --sha256-file .github/Controller-Lab-1.2.0-20261210.zip.sha256 \
  --output .github/releases/1.2.0/Controller_Lab_MiSTer_20261210.zip
```

This runs the verified installer in temporary staging and produces a ZIP
that can be extracted into the MiSTer SD root. It contains one RBF, the
firmware companion, sources/licenses/evidence, `Controller_Lab_README.txt`
and `Controller_Lab_MANIFEST.json`. The manifest identifies the exact compiled revision,
the exact source commit and updater package, and the size and SHA-256 of
every other member. A `.zip.sha256` sidecar is also generated.

For 1.1.3 and 1.2.0, the manual ZIP places its only RBF under
`_Enhanced SNAC+LLAPI/_Utilities/`, and its README and firmware manifest use
that same path. Historical manual ZIP generation retains the earlier layout.

Extracting a ZIP cannot remove old manually copied RBFs. The included
instructions list the exact dated predecessor names to remove from Utilities
while retaining other cores and settings. Existing Update All installations
use the managed-file removal behavior described above.

## Offline regression checks

```bash
python3 -m unittest discover -s .github/tests -p 'test_llapi_tool_package.py'
bash -n .github/update_distribution.sh
```

Compiler fixtures are synthetic, use temporary directories, and are never
release packages. The only original-code fixture is the reviewed installer
with the fixed source hash above. Its known derivation is exercised in a
temporary MiSTer root with `validate_bundle()` and `--no-start`; synthetic
firmware/programmer hashes are substituted only as test trust anchors.
The test blocks subprocess launching and process signalling. It never
executes code extracted from a CI/source archive, flashes a device or changes
the real system's startup files.

Tests include all three driver receipts, source/version binding,
firmware provenance and runtime hashes, migration from the published
Laboratory companion, single-core cleanup, preservation of unrelated files,
check-only/idempotence, newer-version and symlink rejection, and the manual
ZIP identity. They also cover managed upgrades from 1.1.2 to 1.1.3 and
from 1.1.3 to 1.2.0, same-date
conflict preservation, exact installer source, forged derivation records and
both explicit Controller Lab prefixes without widening legacy channels.
Historical schema 1/2 checks remain covered.
