# Publishing the N64 LLAPI 1.2 rumble experiment

Persistent inputs belong on `develop`. The distribution workflow regenerates
`main` and its downloader database; editing only generated files is temporary.

The new generator hook installs both N64 variants under the staging directory
`_LLAPI Enhanced/_Experimental`. The existing final rename produces the user
directory `_SNAC+LLAPI Enhanced/_Experimental`.

## Prepare the package from real build artifacts

Obtain each variant's original build-reports artifact from its reviewed Actions
run. For a passing candidate, obtain the separate candidate artifact as well;
for a rejected candidate, the actual RBF is in the reports' `experimental/`
directory. Supply the original filename without renaming it.

```sh
python3 .github/n64_experimental.py package \
  --normal /absolute/path/to/normal-reports \
  --normal-rbf /absolute/path/to/normal-candidate/original-name.rbf \
  --normal-source FULL_NORMAL_COMMIT --normal-run NORMAL_RUN_ID \
  --normal-attempt 1 \
  --turbo /absolute/path/to/turbo-reports \
  --turbo-rbf /absolute/path/to/turbo-candidate/original-name.rbf \
  --turbo-source FULL_TURBO_COMMIT --turbo-run TURBO_RUN_ID \
  --turbo-attempt 1 \
  --license /absolute/path/to/compiled-source/LICENSE \
  --driver-license /absolute/path/to/compiled-source/llapi/DRIVER_LICENSE.txt \
  --date 20261203 \
  --archive .github/N64-LLAPI12-Rumble-Experimental-20261203.zip
```

Both full source SHAs, run IDs and attempt numbers must be independently
confirmed against Actions before packaging. The helper requires successful
compilation and exact RBF identity, verifies the pinned 1.2 driver and licenses,
and checks every included report against its original BUILD receipt. Normal
and Turbo retain their separate source and CI identities.

A rejected timing result is permitted only as an explicitly experimental
publication, with the original rejection and measured slacks retained. Neither
the package nor installation changes `candidate_accepted`, `TIMING.accepted`
or the pending hardware status. Incomplete evidence is described as incomplete.

The generated archive includes a manifest with every file's size and SHA-256,
both RBFs, raw compiler/timing reports, project settings, licenses and a README
derived from the original receipts. No archive is made until both real builds
are available. The archive helper refuses to overwrite an existing package.

## Validate and install

```sh
python3 .github/n64_experimental.py install \
  --archive .github/N64-LLAPI12-Rumble-Experimental-20261203.zip --check-only
```

For a local installation check, pass `--target` with a fresh temporary
directory. The helper runs before the existing Enhanced rename. It verifies
all content before writing files and creates:

- `_LLAPI Enhanced/_Experimental/N64_LLAPI12_Rumble_Experimental_20261203.rbf`
- `_LLAPI Enhanced/_Experimental/N64_80MHz_LLAPI12_Rumble_Experimental_20261203.rbf`
- `docs/N64-LLAPI12-Rumble-Experimental/` with the manifest, README, licenses,
  and complete original evidence for each variant.

After generating the real archive, pin its printed SHA-256 in a `sha256sum -c`
check immediately before the installer call in `update_distribution.sh`, as
with the other reviewed distribution assets. Commit that check, the package,
helper and generator hook together after reviewing the outputs. Do not publish
the hook without its real verified archive: missing inputs deliberately fail
the distribution job.

After regeneration, verify both RBFs and documentation on `main`, and compare
their size and hash with the package. Verify the two generated downloader
database entries and confirm the existing classic N64 entries remain intact.
No manual edit of `llapidb.json.zip` is required.
