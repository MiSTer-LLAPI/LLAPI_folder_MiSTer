#!/usr/bin/env python3
"""Apply reviewed menu names after installing the original controller packages."""
import argparse
import json
from pathlib import Path

from controller_profiles_experimental import DESTINATION, STAGING_DESTINATION, require, sha256

DOCS = Path('docs/LLAPI-Controller-Profiles-Catalog')
RENAMES = (
    {
        'archived_name': 'SNES_LLAPI_Experimental_20261203.rbf',
        'catalog_name': 'SNES NTT_LLAPI_Experimental_20261203.rbf',
        'bytes': 4456776,
        'sha256': '866a2ee18171a15e4737233b58766bda1ea18d71960ddafa54307ee7aec912ab',
        'source_commit': 'b6c987d8ddee81c3188d8ec08baf7f9cd0b07f9f',
        'source_run_id': '47191531939',
        'transport': 'legacy',
        'original_package': 'LLAPI-Controller-Profiles-Experimental-20261203.zip',
        'original_package_sha256': 'fa74183bad49a3c34274b72e8a3d5291c91e146388832b793b4bd4639e029703',
    },
    {
        'archived_name': 'SNES_LLAPI12_Experimental_20261204.rbf',
        'catalog_name': 'SNES NTT_LLAPI12_Experimental_20261204.rbf',
        'bytes': 4461804,
        'sha256': 'd2c67d199150f87fed30f1131437f64d7495f5507bcd6fb67749e022a6114dce',
        'source_commit': '5ab70f6d6a86ef5614d9fa6147847639dc31c4d0',
        'source_run_id': '47301782918',
        'transport': '1.2',
        'original_package': 'LLAPI12-Controller-Profiles-Experimental-20261204.zip',
        'original_package_sha256': '3961500445820655dcf2423afebed31805d43f7b7d5f0748b973d9a51c29718c',
    },
)


def checked_file(path, record):
    require(path.is_file() and not path.is_symlink(), 'missing or unsafe RBF: ' + str(path))
    data = path.read_bytes()
    require(len(data) == record['bytes'] and sha256(data) == record['sha256'],
            'unexpected RBF contents: ' + str(path))


def apply_catalog_names(target):
    target = Path(target).resolve()
    staging = target / STAGING_DESTINATION
    require(staging.is_dir(), 'experimental staging directory is missing')
    for path in (staging, *staging.parents):
        if path == target:
            break
        require(not path.is_symlink(), 'unsafe staging directory: ' + str(path))

    # Validate both pairs before moving either file. A repeated application is safe.
    moves = []
    for record in RENAMES:
        source, destination = staging / record['archived_name'], staging / record['catalog_name']
        if source.exists() or source.is_symlink():
            checked_file(source, record)
            if destination.exists() or destination.is_symlink():
                checked_file(destination, record)
            moves.append((source, destination))
        else:
            checked_file(destination, record)

    readme = Path(__file__).with_name('controller_profiles_catalog_README.pt.md').read_bytes()
    documents = target / DOCS
    for path in (documents, *documents.parents):
        if path == target:
            break
        require(not path.is_symlink() and (not path.exists() or path.is_dir()),
                'unsafe documentation directory: ' + str(path))
    for name in ('README.pt.md', 'CATALOG-NAMES.json'):
        path = documents / name
        require(not path.is_symlink() and (not path.exists() or path.is_file()),
                'unsafe documentation file: ' + str(path))

    receipt = {
        'schema_version': 1,
        'date': '20261204',
        'destination': DESTINATION,
        'renamed_variants': list(RENAMES),
        'rbf_contents_changed': False,
        'original_packages_and_evidence_changed': False,
        'nes_preserved': True,
        'nes_ntt_support': 'A/B/Select/Start/directions; no native numeric keypad',
        'hardware_validation': 'pending',
        'original_timing_results_preserved': True,
    }
    for source, destination in moves:
        source.replace(destination)
    documents.mkdir(parents=True, exist_ok=True)
    (documents / 'README.pt.md').write_bytes(readme)
    (documents / 'CATALOG-NAMES.json').write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(apply_catalog_names(args.target), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
