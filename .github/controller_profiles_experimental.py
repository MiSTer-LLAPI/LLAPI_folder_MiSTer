#!/usr/bin/env python3
"""Validate original six-core build evidence before installing experimental RBFs."""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tempfile
from zipfile import ZipFile

CORE_CONFIG = {
    'ColecoVision': ('ColecoVision_MiSTer', 'ColecoVision', 'legacy'),
    'Atari7800': ('Atari7800_MiSTer', 'Atari7800', 'legacy'),
    'SNES': ('SNES_MiSTer', 'SNES', 'legacy'),
    'NES': ('NES_MiSTer', 'NES', 'legacy'),
    'Intv': ('Intv_MiSTer', 'Intv_LLAPI', '1.2'),
    'Atari5200': ('Atari800_MiSTer', 'Atari5200_LLAPI', '1.2'),
}
NATIVE_CORES = {'Intv', 'Atari5200'}
LLAPI12_CORES = ('ColecoVision', 'Atari7800', 'SNES', 'NES')
LEGACY_PACKAGE = 'LLAPI-Controller-Profiles-Experimental'
LLAPI12_PACKAGE = 'LLAPI12-Controller-Profiles-Experimental'
LLAPI12_DRIVER = 'llapi/rtl/llapi_protocol.sv'
LLAPI12_DRIVER_SHA256 = 'e25b23648bab350b452ddf95bc0c02bc0d53407a7751d3ca95de125f6c5de88a'
PREVIOUS_VARIANTS = {
    'ColecoVision': {'menu_name': 'ColecoVision_LLAPI_Experimental_20261203.rbf',
                    'sha256': 'a6003be74aa75ec9a444f6b03a37e9fef7a478737324f743d3d1292df791a32a'},
    'Atari7800': {'menu_name': 'Atari7800_LLAPI_Experimental_20261203.rbf',
                 'sha256': 'feee4f8b0571c35ffb4a622156ce75d1cadc26435bbfaaae0db574db2e4214ad'},
    'SNES': {'menu_name': 'SNES_LLAPI_Experimental_20261203.rbf',
             'sha256': '866a2ee18171a15e4737233b58766bda1ea18d71960ddafa54307ee7aec912ab'},
    'NES': {'menu_name': 'NES_LLAPI_Experimental_20261203.rbf',
            'sha256': '8bdeee0f89c86973ff3d56b947cb6549b84c5bcbbdf9f9c0283e035c58b0623e'},
}
CONTROLLER_IDS = [1, 4, 6, 11, 14, 34, 43, 47]
DESTINATION = '_SNAC+LLAPI Enhanced/_Experimental'
STAGING_DESTINATION = '_LLAPI Enhanced/_Experimental'
DOCS = PurePosixPath('docs/LLAPI-Controller-Profiles-Experimental')
LLAPI12_DOCS = PurePosixPath('docs/LLAPI12-Controller-Profiles-Experimental')
MAX_ARCHIVE_BYTES = 25_000_000
MAX_MEMBER_BYTES = 64 * 1024 * 1024
MAX_EXPANDED_BYTES = 512 * 1024 * 1024
TIMING_CATEGORIES = {'setup', 'hold', 'recovery', 'removal', 'minimum pulse width'}
OUTCOME_KEYS = (
    'compile_returncode', 'compile_success', 'rbf_generated',
    'five_category_timing_passed', 'physical_cdc_passed',
    'compile_and_timing_passed', 'candidate_accepted', 'nominal_candidate_accepted',
    'stable_accepted', 'physical_cdc_status', 'hardware_validation',
    'runtime_clock_modes_sta', 'publication', 'error',
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def relative_path(value):
    require(isinstance(value, str) and value and '\\' not in value and '\0' not in value,
            'invalid relative path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and '..' not in path.parts and
            path.as_posix() == value and value != '.', 'unsafe relative path: ' + value)
    return path


def json_bytes(data):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'duplicate JSON key: ' + key)
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError('non-finite JSON number: ' + value)

    result = json.loads(data, object_pairs_hook=unique_pairs, parse_constant=invalid_constant)
    require(isinstance(result, dict), 'JSON document must be an object')
    return result


def zip_files(data):
    files, seen, expanded = {}, set(), 0
    with ZipFile(io.BytesIO(data)) as archive:
        for member in archive.infolist():
            name = member.filename[:-1] if member.is_dir() else member.filename
            relative_path(name)
            require(name not in seen, 'duplicate ZIP member: ' + name)
            seen.add(name)
            mode = (member.external_attr >> 16) & 0o170000
            require(mode in (0, stat.S_IFREG, stat.S_IFDIR), 'non-regular ZIP member: ' + name)
            require(not (member.flag_bits & 1), 'encrypted ZIP member: ' + name)
            require(member.file_size <= MAX_MEMBER_BYTES, 'oversized ZIP member: ' + name)
            expanded += member.file_size
            require(expanded <= MAX_EXPANDED_BYTES, 'expanded ZIP is too large')
            if not member.is_dir():
                files[name] = archive.read(member)
    return files


def tar_source_files(data):
    files, seen, expanded = {}, set(), 0
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        for member in archive:
            name = member.name.rstrip('/') if member.isdir() else member.name
            relative_path(name)
            require(name not in seen, 'duplicate source TAR member: ' + name)
            seen.add(name)
            require(member.isdir() or member.isfile(), 'non-regular source TAR member: ' + name)
            require(member.size <= MAX_MEMBER_BYTES, 'oversized source TAR member: ' + name)
            expanded += member.size
            require(expanded <= MAX_EXPANDED_BYTES, 'expanded source TAR is too large')
            if member.isfile():
                files[name] = archive.extractfile(member).read()
    require(files, 'empty source archive')
    roots = {PurePosixPath(name).parts[0] for name in files}
    require(len(roots) == 1 and all(len(PurePosixPath(name).parts) > 1 for name in files),
            'source archive must have exactly one top-level directory')
    return {str(PurePosixPath(name).relative_to(next(iter(roots)))): data
            for name, data in files.items()}


def inventory_hashes(document):
    entries = document.get('tracked_files_sha256', document.get('files', document))
    require(isinstance(entries, dict) and entries, 'empty source inventory')
    hashes = {}
    for name, entry in entries.items():
        relative_path(name)
        value = entry.get('sha256') if isinstance(entry, dict) else entry
        require(isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value),
                'invalid source hash: ' + name)
        hashes[name] = value
    return hashes


def api_artifact(document, artifact_id):
    artifacts = document.get('artifacts', [document])
    matches = [item for item in artifacts if item.get('id') == artifact_id]
    require(len(matches) == 1, 'artifact ID missing or duplicated in original API receipt')
    return matches[0]


def verify_artifact(data, api_data, artifact_id, entry):
    api = api_artifact(json_bytes(api_data), artifact_id)
    require(api['digest'] == 'sha256:' + sha256(data), 'original Actions ZIP digest mismatch')
    require(api['size_in_bytes'] == len(data), 'original Actions ZIP size mismatch')
    require(str(api['workflow_run']['id']) == entry['run_id'] and
            api['workflow_run']['head_sha'] == entry['source_commit'],
            'Actions artifact belongs to another source/run')
    return zip_files(data)


def verify_functional(core, files, source_hashes, source_commit):
    native = core in NATIVE_CORES
    names = (['transport/TRANSPORT_VALIDATION.json',
              'native/' + ('INTV' if core == 'Intv' else 'ATARI5200') + '_VALIDATION.json']
             if native else ['functional/VALIDATION.json'])
    for name in names:
        require(name in files, 'missing functional receipt: ' + name)
        receipt = json_bytes(files[name])
        if native:
            require(str(receipt.get('status', '')).startswith('PASS'), 'functional check failed')
            require(receipt.get('tests') and all(test.get('status') == 'PASS'
                    for test in receipt['tests']), 'native functional tests incomplete/failed')
            hashes = receipt.get('source_files_sha256')
            if hashes is None:
                hashes = {'llapi/rtl/' + path: digest
                          for path, digest in receipt['rtl_sha256'].items()}
        elif core in ('ColecoVision', 'SNES'):
            require(receipt.get('accepted_for_functional_review') is True and
                    receipt.get('tests') and all(test.get('passed') is True
                    for test in receipt['tests']), 'functional tests incomplete/failed')
            hashes = receipt['sources_sha256']
        else:
            require(receipt.get('accepted') is True and receipt.get('cases') and
                    all(test.get('result') == 'PASS' for test in receipt['cases']),
                    'functional tests incomplete/failed')
            require(receipt.get('source') == source_commit, 'functional source commit mismatch')
            require(receipt.get('constraint_selection', {}).get('result') == 'PASS',
                    'functional constraint-selection regression failed')
            hashes = receipt['source_sha256']
        require(hashes and all(source_hashes.get(path) == digest for path, digest in hashes.items()),
                'functional HDL does not match the compiled source')


def verify_timing(build, reports):
    revision = build['revision']
    timing = json_bytes(reports['TIMING.json'])
    sta_name = 'original-reports/output_files/' + revision + '.sta.rpt'
    require(sta_name in reports, 'missing original STA report')
    require(timing.get('report_sha256') == sha256(reports[sta_name]), 'STA receipt hash mismatch')
    rows = [(kind.strip(), float(number)) for kind, number in re.findall(
        r'Worst-case ([A-Za-z ]+?) slack is\s+(\S+)', reports[sta_name].decode(errors='replace'))]
    require(rows and TIMING_CATEGORIES.issubset({kind for kind, _ in rows}) and
            all(math.isfinite(value) for _, value in rows), 'incomplete/non-finite STA categories')
    passed = all(value >= 0 for _, value in rows)
    worst = {kind: min(value for category, value in rows if category == kind)
             for kind in TIMING_CATEGORIES}
    require(timing.get('accepted') is passed and build['five_category_timing_passed'] is passed,
            'timing gate differs from original STA report')
    require(timing.get('worst_slack_ns') == worst, 'timing summary differs from original STA report')
    return timing


def verify_driver12(core, source_hashes, functional, reports, revision):
    require(source_hashes.get(LLAPI12_DRIVER) == LLAPI12_DRIVER_SHA256,
            'compiled source is not the exact Enhanced 1.2 driver')
    receipt = json_bytes(functional['functional/VALIDATION.json'])
    functional_hashes = receipt.get('sources_sha256', receipt.get('source_sha256', {}))
    require(functional_hashes.get(LLAPI12_DRIVER) == LLAPI12_DRIVER_SHA256,
            'functional tests did not use the exact Enhanced 1.2 driver')
    require('llapi/rtl/llapi_controller_port.sv' in functional_hashes,
            'functional tests omit the actual LLAPI 1.2 port adapter')
    map_path = 'original-reports/output_files/' + revision + '.map.rpt'
    require(map_path in reports, 'missing original map report for Enhanced 1.2')
    mapping = reports[map_path].decode(errors='replace')
    require(re.search(r'^\s*;\s*(?:\./)?' + re.escape(LLAPI12_DRIVER)
                      + r'\s*;\s*yes\s*;', mapping, re.M),
            'Enhanced 1.2 driver was not used in the synthesized netlist')
    # These are actual resource-table rows, not parser messages for unused entities.
    nodes = set()
    for line in mapping.splitlines():
        columns = [column.strip() for column in line.split(';')]
        if len(columns) >= 11 and columns[-3] == 'LLAPI_Enhanced':
            nodes.add(columns[-4])
    require(len(nodes) == 2, 'expected exactly two synthesized Enhanced 1.2 port instances')


def verify_core(core, entry, files, date, enhanced=False):
    repository, revision, transport = CORE_CONFIG[core]
    if enhanced:
        require(core in LLAPI12_CORES, 'unsupported Enhanced 1.2 migration core')
        transport = '1.2'
    require(entry['repository'] == 'MiSTer-LLAPI/' + repository and
            entry['revision'] == revision and entry['transport'] == transport,
            'incorrect core/repository/transport identity: ' + core)
    require(re.fullmatch('[0-9a-f]{40}', entry['source_commit']) and
            re.fullmatch('[0-9a-f]{40}', entry['source_tree']) and
            re.fullmatch('[1-9][0-9]*', entry['run_id']) and
            re.fullmatch('[1-9][0-9]*', entry['run_attempt']), 'invalid source/build identity')
    paths = entry['files']
    required = {'build_archive', 'functional_archive', 'build_api', 'functional_api',
                'source_archive', 'source_inventory', 'verification'}
    require(required.issubset(paths) and set(paths).issubset(required | {'source_package'}),
            'missing/unknown core package roles')
    require(all(relative_path(path).parts[:2] == ('cores', core) and path in files
                for path in paths.values()), 'unsafe/missing core package file')
    reports = verify_artifact(files[paths['build_archive']], files[paths['build_api']],
                              entry['artifact_ids']['build'], entry)
    functional = verify_artifact(files[paths['functional_archive']], files[paths['functional_api']],
                                 entry['artifact_ids']['functional'], entry)
    require('BUILD.json' in reports, 'missing original BUILD.json')
    build = json_bytes(reports['BUILD.json'])
    require(sha256(reports['BUILD.json']) == entry['build_json_sha256'], 'BUILD receipt mismatch')
    require(build['schema_version'] == 1 and build['revision'] == revision and
            build['source_commit'] == build['trigger_sha'] == entry['source_commit'] and
            build['source_tree'] == entry['source_tree'] and
            str(build['run_id']) == entry['run_id'] and str(build['run_attempt']) == entry['run_attempt'],
            'original BUILD identity mismatch')
    expected_driver = '1.2' if transport == '1.2' else 'legacy complete-report extension; protocol constants unchanged'
    require(build['driver_version'] == expected_driver and build['controller_type_ids'] == CONTROLLER_IDS,
            'controller transport/profile inventory mismatch')
    require(build['stable_accepted'] is False and build['hardware_validation'] == 'pending' and
            build['publication'] == 'not_performed', 'original experimental-only receipt changed')
    require(build['compile_success'] is True and build['compile_returncode'] == 0 and
            build['rbf_generated'] is True, 'build did not complete successfully')
    require(entry['original_outcomes'] == {key: build.get(key) for key in OUTCOME_KEYS},
            'original outcome flags changed')
    log = reports.get('compile.log', b'').decode(errors='replace')
    require(re.search(r'Quartus (?:Prime|II) Timing Analyzer was successful', log) and
            not re.search(r'^\s*Error\b', log, re.M) and 'Read_sdc failed' not in log,
            'original compilation or SDC flow did not finish cleanly')
    binary = build['generated_rbf']
    rbf_name = 'experimental/' + revision + '.rbf'
    require(binary['name'] == revision + '.rbf' and rbf_name in reports and
            reports.get('experimental/BUILD.json') == reports['BUILD.json'],
            'generated RBF/original receipt copy missing')
    require(len(reports[rbf_name]) == binary['bytes'] > 0 and
            sha256(reports[rbf_name]) == binary['sha256'], 'generated RBF hash/size mismatch')
    expected_rbf = {'member': rbf_name, 'bytes': binary['bytes'], 'sha256': binary['sha256'],
                    'menu_name': core + ('_LLAPI12_' if enhanced else '_LLAPI_')
                                 + 'Experimental_' + date + '.rbf'}
    require(entry['rbf'] == expected_rbf, 'RBF output identity mismatch')
    report_hashes = build['report_files_sha256']
    require(report_hashes and set(reports) == set(report_hashes) |
            {'BUILD.json', 'experimental/BUILD.json', rbf_name}, 'incomplete original report inventory')
    for name, digest in report_hashes.items():
        require(sha256(reports[name]) == digest, 'original report changed: ' + name)
    require(build['original_reports'], 'missing native report provenance')
    for original in build['original_reports'].values():
        require(original['fresh'] is True and original['archived_as'] in reports and
                sha256(reports[original['archived_as']]) == original['sha256'],
                'missing/stale original compiler report')
    source_inventory = json_bytes(files[paths['source_inventory']])
    source_hashes = inventory_hashes(source_inventory)
    require(build['source_files_sha256'] == source_hashes, 'compiled source inventory mismatch')
    for key in ('source_commit', 'source_tree'):
        require(key not in source_inventory or source_inventory[key] == entry[key],
                'source snapshot identity mismatch')
    source = tar_source_files(files[paths['source_archive']])
    excluded = set(source_hashes) - set(source)
    require(set(source).issubset(source_hashes) and
            sorted(excluded) == entry['excluded_source_paths'] and
            all(path.startswith('releases/') for path in excluded),
            'source snapshot excludes files outside historical releases')
    require(all(sha256(data) == source_hashes[path] for path, data in source.items()),
            'source snapshot file hash mismatch')
    verify_functional(core, functional, source_hashes, entry['source_commit'])
    if enhanced:
        verify_driver12(core, source_hashes, functional, reports, revision)
    timing = verify_timing(build, reports)
    if core not in NATIVE_CORES:
        require(build['candidate_accepted'] is False and build['physical_cdc_passed'] is False and
                build['compile_and_timing_passed'] == build['five_category_timing_passed'],
                'controller-profile acceptance flags changed')
    else:
        require(build['nominal_candidate_accepted'] == bool(build['five_category_timing_passed']
                and build['physical_cdc_passed']), 'native acceptance flags inconsistent')
        if build['physical_cdc_passed']:
            cdc = json_bytes(reports['cdc/CDC.json'])
            require(cdc['accepted'] is True and cdc['revision'] == revision and
                    cdc['total_data_paths'] == 210 and cdc['bound_ns'] == 8.0 and
                    0 <= cdc['max_data_path_delay_ns'] <= 8.0,
                    'native CDC acceptance differs from original receipt')
            require(all(source_hashes.get('llapi/rtl/' + name) == digest
                        for name, digest in cdc['source_contract_sha256'].items()),
                    'CDC source contract mismatch')
    proof = json_bytes(files[paths['verification']])
    require(proof.get('source_commit') == entry['source_commit'] and
            proof.get('source_tree') == entry['source_tree'] and
            str(proof.get('run_id')) == entry['run_id'], 'external verification identity mismatch')
    summary = {'core': core, 'repository': entry['repository'], 'revision': revision,
               'source_commit': entry['source_commit'], 'run_id': entry['run_id'],
               'transport': transport, 'rbf': expected_rbf,
               'original_outcomes': entry['original_outcomes'],
               'timing_worst_slack_ns': timing['worst_slack_ns'],
               'source_files_verified': len(source), 'historical_source_paths_omitted': len(excluded),
               'original_report_hashes_verified': len(report_hashes), 'limitations': build['limitations']}
    summaries = {'BUILD.json': reports['BUILD.json'], 'TIMING.json': reports['TIMING.json']}
    if 'cdc/CDC.json' in reports:
        summaries['CDC.json'] = reports['cdc/CDC.json']
    return reports[rbf_name], summaries, summary


def validate_package(data, expected_sha256):
    require(len(data) < MAX_ARCHIVE_BYTES, 'package exceeds the 25 MB browser-upload limit')
    require(isinstance(expected_sha256, str) and re.fullmatch('[0-9a-f]{64}', expected_sha256) and
            sha256(data) == expected_sha256, 'package SHA256 does not match the pinned installer')
    files = zip_files(data)
    require('MANIFEST.json' in files and 'README.pt.md' in files, 'missing package manifest/README')
    manifest = json_bytes(files['MANIFEST.json'])
    package = manifest.get('package')
    enhanced = package == LLAPI12_PACKAGE
    core_names = LLAPI12_CORES if enhanced else tuple(CORE_CONFIG)
    docs = LLAPI12_DOCS if enhanced else DOCS
    require(manifest.get('schema_version') == 1 and
            package in (LEGACY_PACKAGE, LLAPI12_PACKAGE) and
            manifest.get('destination') == DESTINATION and
            manifest.get('stable_accepted') is False and manifest.get('hardware_validation') == 'pending' and
            manifest.get('controller_guide') == 'not_included' and
            manifest.get('controller_type_ids') == CONTROLLER_IDS, 'unsupported package identity/policy')
    require(isinstance(manifest.get('date'), str) and re.fullmatch('[0-9]{8}', manifest['date']),
            'invalid package date')
    require(set(manifest['cores']) == set(core_names), 'package must contain exactly the requested cores')
    if enhanced:
        require(manifest.get('driver_version') == '1.2' and
                manifest.get('driver_sha256') == LLAPI12_DRIVER_SHA256 and
                manifest.get('preserved_previous_variants') == PREVIOUS_VARIANTS,
                'Enhanced 1.2 package must preserve the previous experimental variants')
    require(set(manifest['files']) == set(files) - {'MANIFEST.json'}, 'outer file inventory mismatch')
    for name, receipt in manifest['files'].items():
        require(set(receipt) == {'bytes', 'sha256'} and type(receipt['bytes']) is int and
                len(files[name]) == receipt['bytes'] and sha256(files[name]) == receipt['sha256'],
                'package member hash/size mismatch: ' + name)
    payloads = {docs / name: contents for name, contents in files.items()}
    summaries = []
    for core in core_names:
        try:
            rbf, receipts, summary = verify_core(core, manifest['cores'][core], files,
                                                manifest['date'], enhanced=enhanced)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(core + ': ' + str(error)) from error
        payloads[PurePosixPath(STAGING_DESTINATION) / summary['rbf']['menu_name']] = rbf
        for name, contents in receipts.items():
            payloads[docs / 'cores' / core / name] = contents
        summaries.append(summary)
    return manifest, payloads, summaries


def install_package(data, expected_sha256, target):
    manifest, payloads, summaries = validate_package(data, expected_sha256)
    target = Path(target).resolve()
    # Finish validation and check every destination before producing any files.
    for name in payloads:
        destination = target / str(name)
        require(destination.resolve().is_relative_to(target), 'destination escapes target')
        require(not destination.is_symlink() and (not destination.exists() or destination.is_file()),
                'unsafe destination: ' + str(name))
        for parent in destination.parents:
            if parent == target:
                break
            require(not parent.is_symlink() and (not parent.exists() or parent.is_dir()),
                    'unsafe destination parent: ' + str(parent))
    previous = manifest.get('preserved_previous_variants', {})
    for core, record in previous.items():
        existing = target / STAGING_DESTINATION / record['menu_name']
        require(existing.is_file() and not existing.is_symlink() and
                sha256(existing.read_bytes()) == record['sha256'],
                'previous experimental RBF missing or changed: ' + core)
    for name, contents in payloads.items():
        destination = target / str(name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=destination.parent, prefix='.llapi-install-', delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(contents)
                output.flush()
                os.fchmod(output.fileno(), 0o644)
                os.replace(temporary, destination)
            finally:
                temporary.unlink(missing_ok=True)
    return {'package_sha256': sha256(data), 'date': manifest['date'], 'files_installed': len(payloads),
            'staging_destination': STAGING_DESTINATION, 'final_destination': DESTINATION,
            'stable_accepted': False, 'hardware_validation': 'pending', 'cores': summaries,
            'preserved_previous_variants': previous}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('verify', 'install'))
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    data = args.archive.read_bytes()
    if args.command == 'install':
        require(args.target is not None, '--target is required for install')
        result = install_package(data, args.sha256, args.target)
    else:
        manifest, payloads, cores = validate_package(data, args.sha256)
        result = {'package_sha256': sha256(data), 'date': manifest['date'],
                  'files_to_install': len(payloads), 'cores': cores}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
