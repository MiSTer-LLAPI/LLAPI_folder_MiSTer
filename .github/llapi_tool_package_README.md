# LLAPI Laboratory distribution package

Update All shows the utility as **LLAPI Laboratory**, with a separate **1.3 Experimental** entry. The verified source packages and the firmware watcher retain their original identifiers.

This CLI prepares and verifies one LLAPI Tool package locally. It does not
download, build, publish, or modify the distribution index.

## Keep the reference and experimental channels separate

The original package remains schema 1 with unchanged paths and command-line
defaults. It contains the released Legacy/1.2 diagnostic core. The additional
`llapi13_experimental` channel uses schema 2 and a separate filename so that
installing the experiment preserves the exact reference RBF.

| Channel | Manifest | RBF filename | Manual ZIP filename |
| --- | --- | --- | --- |
| `llapi12` (default) | Schema 1; no channel field | `LLAPI_Tool_20261205.rbf` | `LLAPI_Tool_MiSTer_20261205.zip` |
| `llapi13_experimental` | Schema 2; explicit channel | `LLAPI_Tool_13_Experimental_20261205.rbf` | `LLAPI_Tool_13_Experimental_MiSTer_20261205.zip` |

The experimental core exposes Legacy, 1.2 and experimental 1.3. Its build
receipt must contain `driver_versions` equal to
`["legacy-josh", "1.2", "1.3-experimental"]`. The installer verifies
`enhanced_v13_driver_sha256` against the archived
`rtl/llapi_enhanced_v13.sv`, and requires both `legacy_driver_sha256` and
`rtl/llapi_legacy_josh.sv` to match the preserved Legacy pin. The released
Enhanced 1.2 pin remains mandatory in both channels.

An experimental build cannot be packaged through the default reference
channel. Unknown channels, mismatched channel filenames, and incomplete or
contradictory driver receipts fail before an output package is created.

## Firmware companion in the experimental package

Schema 2 also installs `LLAPITool/Firmware/` and
`Scripts/llapi_tool_firmware_install.sh`. Every helper, installer, firmware,
programmer, license and provenance byte is derived from the same clean
compiled source archive under `firmware/`; an outer package checksum alone
cannot substitute a different runtime file. The vendor firmware, historical
ARM programmer and complete original upstream source archive have fixed
SHA-256 pins. The distribution installer only verifies and copies files; it
never executes the packaged helper or programmer.

A generated `LLAPITool/Firmware/manifest.json` binds all companion files to
the experimental RBF and source commit. The user runs the Script once to
install the **check-only** watcher. Distribution installation itself does
not edit startup, open USB/UART or start a service. See the companion README
for the separate explicit `--enable-flash` bench gate.

The shared watcher supports the exact `LLAPI Tool` and `BlisSTerUpdater` core
names, shares the original helper's process/UART locks, and disarms pending
actions when switching identities. Its installer replaces the original
managed startup block with one shared watcher, retaining a complete backup.
It never kills an existing helper or interrupts an active flash.

Later same-channel packages may replace companion files only if the existing
companion manifest is complete and every managed runtime file still matches
its recorded hash. User-edited or incomplete runtime installations fail
before writes. Existing Legacy/1.2 RBFs and documentation remain untouched.

## Prepare a release

Use the completed artifact directory from `build.py`, and explicitly select
the full commit of the final source. Do not select an earlier build made
before USB support or other final changes were committed.

For the original Legacy/1.2 channel, the existing command stays valid:

```bash
python3 .github/llapi_tool_package.py package \
  --artifacts /path/to/final/artifacts \
  --source FULL_FINAL_COMMIT_SHA \
  --source-repository OWNER/REPOSITORY \
  --date 20261205 \
  --archive .github/LLAPI-Tool-20261205.zip
```

For a separately qualified 1.3 experimental build:

```bash
python3 .github/llapi_tool_package.py package \
  --artifacts /path/to/qualified/llapi13/artifacts \
  --source FULL_FINAL_COMMIT_SHA \
  --source-repository MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced \
  --date 20261205 \
  --channel llapi13_experimental \
  --archive .github/LLAPI-Tool-13-Experimental-20261205.zip
```

The command refuses an existing output package. It creates the ZIP and its
`.zip.sha256` checksum file only after validating the selected build. Publish
both files alongside the installer and the updater change. The ZIP contains
one RBF, the complete staged source archive, licenses, and the original build
and timing evidence. The source archive includes `BUILD.txt` with standalone
Quartus rebuild commands.

The required evidence includes clean source identity, the reviewed template
and released-driver pins, matching binary and source hashes, successful
compile and timing exits, and Quartus Lite 20.1.1 Build 720. The installer
independently parses the original timing report and requires all five timing
categories at every reported corner, at least three slow/fast corners, finite
measured paths, and no negative slack. It also checks that the stored timing
summary agrees with that report.

Compilation and timing acceptance do not establish controller behavior on
hardware. The package and installed evidence preserve the pending hardware
validation status, including rumble behavior.

## Prepare the manual-install ZIP

The updater ZIP has an internal `binary/`, `source/`, and `evidence/` layout.
For users extracting a download into their SD card, generate the separate
manual-install ZIP after the updater package has passed all checks:

```bash
python3 .github/llapi_tool_package.py sd-package \
  --archive .github/LLAPI-Tool-20261205.zip \
  --sha256-file .github/LLAPI-Tool-20261205.zip.sha256 \
  --output /path/to/release/LLAPI_Tool_MiSTer_20261205.zip
```

For the experimental channel:

```bash
python3 .github/llapi_tool_package.py sd-package \
  --archive .github/LLAPI-Tool-13-Experimental-20261205.zip \
  --sha256-file .github/LLAPI-Tool-13-Experimental-20261205.zip.sha256 \
  --output /path/to/release/LLAPI_Tool_13_Experimental_MiSTer_20261205.zip
```

This command runs the verified installer into a temporary staging directory
and applies the final Enhanced directory rename. It includes the resulting
SD-root files, `LLAPI_Tool_README.txt` with brief Portuguese/English
instructions, and `LLAPI_Tool_MANIFEST.json`. The manifest identifies the
source commit and updater package and lists the byte count and SHA-256 of
every other member. The command also writes a `.zip.sha256` sidecar and
refuses to overwrite a previously prepared release.

The experimental ZIP uses `LLAPI_Tool_13_Experimental_README.txt` and
`LLAPI_Tool_13_Experimental_MANIFEST.json`. Its sources and evidence are
under `docs/LLAPI-Tool/llapi13_experimental/20261205-<commit12>/`.
Consequently, extracting the two channels in either order preserves both
RBFs and both sets of documentation. The experimental README explicitly
says to keep the separate `LLAPI_Tool_AAAAMMDD.rbf` reference.

The RBF is at `_SNAC+LLAPI Enhanced/_Utilities/LLAPI_Tool_20261205.rbf`,
with sources, licenses, and build evidence under `docs/LLAPI-Tool/`.
Additional artifacts such as `simulation/diagnostic.log`,
`simulation/enhanced-regression.log`, and `simulation/validation.json`
are preserved in the evidence directory of both package formats.

The manual ZIP can be extracted directly into the MiSTer SD card root.
It does not delete older installations, so its instructions explain how to
remove only older dated copies of this utility if they create duplicate menu
entries. Physical hardware validation remains pending in both formats.

## Validate and install into the distribution staging tree

```bash
python3 .github/llapi_tool_package.py install \
  --archive .github/LLAPI-Tool-20261205.zip \
  --sha256-file .github/LLAPI-Tool-20261205.zip.sha256 \
  --target /path/to/distribution-staging \
  --check-only
```

Remove `--check-only` to install. The updater runs this command before its
existing final directory rename. Staging and final paths are:

| Stage | RBF path |
| --- | --- |
| Before rename | `_LLAPI Enhanced/_Utilities/LLAPI_Tool_20261205.rbf` |
| Final catalog | `_SNAC+LLAPI Enhanced/_Utilities/LLAPI_Laboratory_20261205.rbf` |

Matching sources, licenses, and evidence are retained under
`docs/LLAPI-Tool/20261205-<commit12>/`. Installation verifies every package
member and all destination conflicts before writing. It writes the RBF last,
accepts identical existing content, and removes only older dated copies of
the **same channel**. The channels may be installed in either order before
the existing Enhanced directory rename. Neither channel removes or rejects
the other channel's dated copies. Unrelated tools are preserved. Different bytes under the same
release name, newer existing versions, unsafe archive paths, duplicate
members, symlinks, and an already renamed destination cause failure.

## Offline tests

```bash
python3 -m unittest discover -s .github/tests -p 'test_llapi_tool_package.py'
bash -n .github/update_distribution.sh
```

The test fixtures are synthetic and live only in temporary directories. They
are never release packages. No test runs the complete distribution updater or
performs a network operation. Tests cover both channel installation orders,
same-channel upgrade/downgrade behavior, independent manual ZIP extraction,
the 1.3/Legacy receipt checks, rejected channel or path changes, pinned firmware
provenance, runtime/source equality and managed companion upgrades.
