# LLAPI Tool distribution package

This CLI prepares and verifies one LLAPI Tool package locally. It does not
download, build, publish, or modify the distribution index.

## Prepare a release

Use the completed artifact directory from `build.py`, and explicitly select
the full commit of the final source. Do not select an earlier build made
before USB support or other final changes were committed.

```bash
python3 .github/llapi_tool_package.py package \
  --artifacts /path/to/final/artifacts \
  --source FULL_FINAL_COMMIT_SHA \
  --source-repository OWNER/REPOSITORY \
  --date 20261205 \
  --archive .github/LLAPI-Tool-20261205.zip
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

This command runs the verified installer into a temporary staging directory
and applies the final Enhanced directory rename. It includes the resulting
SD-root files, `LLAPI_Tool_README.txt` with brief Portuguese/English
instructions, and `LLAPI_Tool_MANIFEST.json`. The manifest identifies the
source commit and updater package and lists the byte count and SHA-256 of
every other member. The command also writes a `.zip.sha256` sidecar and
refuses to overwrite a previously prepared release.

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
| Final catalog | `_SNAC+LLAPI Enhanced/_Utilities/LLAPI_Tool_20261205.rbf` |

Matching sources, licenses, and evidence are retained under
`docs/LLAPI-Tool/20261205-<commit12>/`. Installation verifies every package
member and all destination conflicts before writing. It writes the RBF last,
accepts identical existing content, and removes only older dated copies of
this utility. Unrelated tools are preserved. Different bytes under the same
release name, newer existing versions, unsafe archive paths, duplicate
members, symlinks, and an already renamed destination cause failure.

## Offline tests

```bash
python3 -m unittest discover -s .github/tests -p 'test_llapi_tool_package.py'
bash -n .github/update_distribution.sh
```

The test fixtures are synthetic and live only in temporary directories. They
are never release packages. No test runs the complete distribution updater or
performs a network operation.
