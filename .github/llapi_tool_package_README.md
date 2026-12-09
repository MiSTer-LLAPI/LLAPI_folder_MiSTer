# Controller Lab distribution packages

The active catalog contains one **Controller Lab** core in
`_SNAC+LLAPI Enhanced/_Utilities/`. Legacy + Josh, Enhanced 1.2 and
experimental Enhanced 1.3 remain selectable inside that core. Earlier
LLAPI Tool / LLAPI Laboratory binaries are no longer installed by the
periodic distribution workflow; their exact bytes remain in git history.

This CLI prepares and verifies a package locally. It does not download,
build, publish, execute firmware, or modify the distribution index.

## Package identity

| Item | Controller Lab |
| --- | --- |
| Channel | `controller_lab` |
| Manifest | Schema 3, project `Controller Lab`, compiled version `1.1`, `1.1.1` or `1.1.2` |
| Original CI binary | `Controller_Lab_<commit12>.rbf` |
| RBF | `Controller_Lab_YYYYMMDD.rbf` |
| Manual ZIP | `Controller_Lab_MiSTer_YYYYMMDD.zip` |
| Evidence | `docs/Controller-Lab/YYYYMMDD-<commit12>/` |
| Driver receipt | `["legacy-josh", "1.2", "1.3-experimental"]` |

The manifest revision must match the clean compiled `source_identity.json`.
Packaging copies that exact revision into the manifest and manual-install
instructions; it does not relabel an older binary as a newer version. Only
the explicitly supported revisions `1.1`, `1.1.1` and `1.1.2` are accepted. Existing
1.1 and 1.1.1 archives and their original checksums remain valid for verification and
managed upgrades.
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

## Prepare a qualified release

Use the completed artifact directory from the exact final source commit:

```bash
python3 .github/llapi_tool_package.py package \
  --artifacts /path/to/final/artifacts \
  --source FULL_FINAL_COMMIT_SHA \
  --source-repository MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced \
  --date 20261208 \
  --channel controller_lab \
  --archive .github/Controller-Lab-20261208.zip
```

The CLI refuses existing output packages. It creates the archive and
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

For a second qualified patch on the same date, preserve the earlier package
and checksum by choosing a fresh output, for example
`.github/Controller-Lab-1.1.2-20261209.zip`. Keep the required dated manual ZIP
name in a new directory, such as
`.github/releases/1.1.2/Controller_Lab_MiSTer_20261209.zip`. Verify the new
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
  --archive .github/Controller-Lab-20261208.zip \
  --sha256-file .github/Controller-Lab-20261208.zip.sha256 \
  --target /path/to/distribution-staging \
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
  --archive .github/Controller-Lab-20261208.zip \
  --sha256-file .github/Controller-Lab-20261208.zip.sha256 \
  --output .github/releases/Controller_Lab_MiSTer_20261208.zip
```

This runs the verified installer in temporary staging and produces a ZIP
that can be extracted into the MiSTer SD root. It contains one RBF, the
firmware companion, sources/licenses/evidence, `Controller_Lab_README.txt`
and `Controller_Lab_MANIFEST.json`. The manifest identifies the exact compiled revision,
the exact source commit and updater package, and the size and SHA-256 of
every other member. A `.zip.sha256` sidecar is also generated.

Extracting a ZIP cannot remove old manually copied RBFs. The included
instructions list the exact dated predecessor names to remove from Utilities
while retaining other cores and settings. Existing Update All installations
use the managed-file removal behavior described above.

## Offline regression checks

```bash
python3 -m unittest discover -s .github/tests -p 'test_llapi_tool_package.py'
bash -n .github/update_distribution.sh
```

Fixtures are synthetic, use temporary directories, and are never release
packages. Tests include all three driver receipts, source/version binding,
firmware provenance and runtime hashes, migration from the published
Laboratory companion, single-core cleanup, preservation of unrelated files,
check-only/idempotence, newer-version and symlink rejection, and the manual
ZIP identity. Historical schema 1/2 checks remain covered.
