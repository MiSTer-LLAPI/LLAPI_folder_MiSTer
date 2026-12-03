#!/usr/bin/env python3
"""Package six reviewed Actions builds without modifying their original evidence."""
import argparse
from datetime import datetime
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from controller_profiles_experimental import (
    CORE_CONFIG, CONTROLLER_IDS, DESTINATION, MAX_ARCHIVE_BYTES, OUTCOME_KEYS,
    inventory_hashes, json_bytes, require, sha256,
    tar_source_files, validate_package, verify_core, zip_files,
)

ROLE_NAMES = {
    'build_archive': 'build.zip',
    'functional_archive': 'functional.zip',
    'build_api': 'build-api.json',
    'functional_api': 'functional-api.json',
    'source_archive': 'source.tar.gz',
    'source_inventory': 'SOURCE-INVENTORY.json',
    'verification': 'VERIFICATION.json',
    'source_package': 'SOURCE-PACKAGE.json',
}
LABELS = {'Intv': 'Intellivision', 'Atari7800': 'Atari 7800 / 2600', 'Atari5200': 'Atari 5200'}


def encode_json(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n').encode()


def build_zip(files):
    output = io.BytesIO()
    with ZipFile(output, 'w') as archive:
        for name, data in sorted(files.items()):
            member = ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            member.compress_type = ZIP_STORED if name.endswith(('.zip', '.gz')) else ZIP_DEFLATED
            archive.writestr(member, data, compresslevel=9)
    return output.getvalue()


def prepare_core(core, given, date):
    repository, revision, transport = CORE_CONFIG[core]
    require(given.get('ready_for_experimental_handoff') is True,
            core + ': final experimental handoff has not been approved by its verifier')
    files, paths = {}, {}
    for role, name in ROLE_NAMES.items():
        if role == 'source_package' and role not in given:
            continue
        source = Path(given[role])
        require(source.is_file(), core + ': missing ' + role + ': ' + str(source))
        destination = 'cores/' + core + '/' + name
        files[destination] = source.read_bytes()
        paths[role] = destination
    reports = zip_files(files[paths['build_archive']])
    require('BUILD.json' in reports, core + ': original BUILD.json missing')
    build = json_bytes(reports['BUILD.json'])
    require(build['source_commit'] == given['source_commit'] and
            build['source_tree'] == given['source_tree'] and
            str(build['run_id']) == str(given['run_id']), core + ': final handoff source/run mismatch')
    source_hashes = inventory_hashes(json_bytes(files[paths['source_inventory']]))
    source_files = tar_source_files(files[paths['source_archive']])
    generated = build['generated_rbf']
    entry = {
        'repository': 'MiSTer-LLAPI/' + repository,
        'revision': revision,
        'transport': transport,
        'source_commit': given['source_commit'],
        'source_tree': given['source_tree'],
        'run_id': str(given['run_id']),
        'run_attempt': str(build['run_attempt']),
        'artifact_ids': {'build': given['build_artifact_id'], 'functional': given['functional_artifact_id']},
        'files': paths,
        'build_json_sha256': sha256(reports['BUILD.json']),
        'excluded_source_paths': sorted(set(source_hashes) - set(source_files)),
        'original_outcomes': {key: build.get(key) for key in OUTCOME_KEYS},
        'rbf': {'member': 'experimental/' + revision + '.rbf',
                'bytes': generated['bytes'], 'sha256': generated['sha256'],
                'menu_name': core + '_LLAPI_Experimental_' + date + '.rbf'},
    }
    for role in ('compile_job_id', 'validation_job_id'):
        if role in given:
            require(type(given[role]) is int and given[role] > 0, 'invalid Actions job ID')
            entry[role] = given[role]
    _, _, summary = verify_core(core, entry, files, date)
    return entry, files, summary


def make_package(inputs, readme_template):
    require(set(inputs.get('cores', {})) == set(CORE_CONFIG), 'provide inputs for all six cores')
    date = inputs['date']
    require(datetime.strptime(date, '%Y%m%d').strftime('%Y%m%d') == date, 'invalid release date')
    files, cores, build_table = {}, {}, []
    for core in CORE_CONFIG:
        entry, core_files, summary = prepare_core(core, inputs['cores'][core], date)
        files.update(core_files)
        cores[core] = entry
        run_url = 'https://github.com/' + entry['repository'] + '/actions/runs/' + entry['run_id']
        source_url = 'https://github.com/' + entry['repository'] + '/commit/' + entry['source_commit']
        timing = 'passou' if entry['original_outcomes']['five_category_timing_passed'] else 'não passou'
        cdc = 'passou no build' if entry['original_outcomes']['physical_cdc_passed'] else 'incompleto'
        build_table.append('| ' + LABELS.get(core, core) + ' | ' + entry['transport'] + ' | '
                           + timing + ' | ' + cdc + ' | [' + entry['source_commit'][:8] + ']('
                           + source_url + ') | [' + entry['run_id'] + '](' + run_url + ') |')
    files['README.pt.md'] = readme_template.replace('{{DATE}}', date).replace(
        '{{BUILD_TABLE}}', '\n'.join(build_table)).encode()
    manifest = {
        'schema_version': 1,
        'package': 'LLAPI-Controller-Profiles-Experimental',
        'date': date,
        'destination': DESTINATION,
        'stable_accepted': False,
        'hardware_validation': 'pending',
        'controller_guide': 'not_included',
        'controller_type_ids': CONTROLLER_IDS,
        'cores': cores,
        'files': {name: {'bytes': len(data), 'sha256': sha256(data)} for name, data in files.items()},
    }
    files['MANIFEST.json'] = encode_json(manifest)
    data = build_zip(files)
    require(len(data) < MAX_ARCHIVE_BYTES, 'package is too large; retain originals and split approved uploads')
    _, payloads, summaries = validate_package(data, sha256(data))
    receipt = {'archive_bytes': len(data), 'archive_sha256': sha256(data), 'date': date,
               'destination': DESTINATION, 'source_files_unmodified': True,
               'original_actions_archives_unmodified': True, 'stable_accepted': False,
               'files_to_install': len(payloads), 'cores': summaries}
    return data, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--readme', type=Path,
                        default=Path(__file__).with_name('controller_profiles_README.pt.md'))
    args = parser.parse_args()
    data, receipt = make_package(json_bytes(args.inputs.read_bytes()), args.readme.read_text())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    receipt['archive'] = str(args.output.resolve())
    args.receipt.write_bytes(encode_json(receipt))
    print(json.dumps(receipt, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
