#!/usr/bin/env python3
"""Verify console-refresh evidence and add experimental RBFs without replacing existing files."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile

from controller_profiles_experimental import (
    DESTINATION, STAGING_DESTINATION, LLAPI12_DRIVER_SHA256, MAX_ARCHIVE_BYTES,
    inventory_hashes, json_bytes, relative_path, require, sha256,
    tar_source_files, verify_artifact, zip_files,
)
import console_refresh_evidence as evidence
import console_refresh_quartus_runner as quartus_runner
import console_refresh_coleco as coleco
import console_refresh_astrocade as astrocade
import console_refresh_vectrex as vectrex
import console_refresh_gx4000_upstream as gx4000
import console_refresh_release as release_transport

PACKAGE = 'LLAPI12-Console-Refresh-Experimental'
DOCS = PurePosixPath('docs/' + PACKAGE)
ADAPTER_SHA256 = 'c049811ae75104598d4872e109aef84447cbd41024aec600795968194fb48e75'
VALIDATORS = {
    'SMS': {
        'repository': 'MiSTer-LLAPI/SMS_MiSTer', 'revision': 'SMS',
        'upstream_repository': 'MiSTer-devel/SMS_MiSTer', 'variant': 'normal',
        'validator': 'sms-build-v1', 'menu_prefix': 'SMS_LLAPI12',
        # Alternate MiST target only; not selected by the MiSTer SMS QSF/QIP.
        'source_gitlinks': {'mist/mist-modules': {
            'mode': '160000', 'git_commit_sha': '9bf1ea25deffe35159cec8762a4f689c1db74a8b'}},
        'functional_cases': {
            'cdc_inventory', 'llapi12_port_ack0', 'llapi12_port_ack1',
            'mailbox_20_half31', 'mailbox_20_half7', 'sms_decode', 'sms_native_routes',
            'sms_serial_half31001', 'sms_serial_half9311', 'unchanged_contracts_and_pin_mux',
        },
    },
    'ColecoVision': coleco.CONFIG,
    'Astrocade': astrocade.CONFIG,
    'Vectrex': vectrex.CONFIG,
    'GX4000': gx4000.CONFIG,
}
SPECIAL_VALIDATORS = {
    'coleco-build-v1': coleco, 'astrocade-build-v1': astrocade,
    'vectrex-hacc-seed2-build-v2': vectrex,
    'gx4000-upstream-build-v2': gx4000,
}
ROLES = {
    'build_archive': 'build.zip', 'functional_archive': 'functional.zip',
    'build_api': 'build-api.json', 'functional_api': 'functional-api.json',
    'run_api': 'run-api.json', 'jobs_api': 'jobs-api.json',
    'source_archive': 'source.tar.gz', 'source_inventory': 'SOURCE-INVENTORY.json',
    'source_commit_api': 'source-commit-api.json', 'source_tree_api': 'source-tree-api.json',
}
OUTCOME_KEYS = (
    'compile_returncode', 'compile_success', 'rbf_generated',
    'latest_upstream_passed', 'driver_verified', 'synthesis_driver_verified',
    'compiler_version_passed', 'compiler_version', 'version_returncode', 'image_pull_returncode',
    'reported_build_image', 'upstream_sdc_preserved', 'generated_inputs_sha256',
    'five_category_timing_passed', 'multicorner_sta_returncode', 'multicorner_sta_success',
    'multicorner_timing_passed', 'constraints_passed', 'compile_and_timing_passed',
    'candidate_accepted', 'stable_accepted', 'physical_cdc_passed', 'physical_cdc_status',
    'hardware_validation', 'runtime_clock_modes_sta', 'publication',
    'changed_tracked_sources', 'build_image', 'expected_build_image', 'errors',
)
PROVENANCE_KEYS = ('schema_version', 'upstream_repository', 'upstream_branch', 'upstream_commit',
                   'original_llapi_repository', 'original_llapi_commit')


def outcome_keys(config):
    return OUTCOME_KEYS + config.get('extra_outcome_keys', ())


def evidence_roles(config):
    return {**ROLES, **config.get('extra_roles', {})}


def artifact_kinds(config):
    return ('build', 'functional') + config.get('extra_artifacts', ())


def verify_mirrors(config, hashes):
    mirrors = config.get('mirrors', {
        'llapi/build_helpers/evidence.py': evidence,
        'llapi/build_helpers/quartus_runner.py': quartus_runner,
    })
    for name, module in mirrors.items():
        require(hashes.get(name) == sha256(Path(module.__file__).read_bytes()),
                'compiled helper differs from the reviewed distribution mirror: ' + name)


def encode_json(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True,
                       allow_nan=False) + '\n').encode()


def git_object(kind, data):
    return hashlib.sha1(kind.encode() + b' ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def source_tree_sha(records, gitlinks=None):
    """Reconstruct Git trees from a full tracked-file inventory, including omitted releases."""
    root = {}
    gitlinks = gitlinks or {}
    require(not (set(records) & set(gitlinks)), 'source file/gitlink collision')
    for path, record in {**records, **gitlinks}.items():
        parts = relative_path(path).parts
        allowed_modes = ('160000',) if path in gitlinks else ('100644', '100755')
        digest = record.get('git_commit_sha' if path in gitlinks else 'git_blob_sha', '')
        require(record.get('mode') in allowed_modes, 'unsupported source mode: ' + path)
        require(re.fullmatch('[0-9a-f]{40}', digest), 'invalid Git object: ' + path)
        current = root
        for part in parts[:-1]:
            current = current.setdefault(part, {})
            require(isinstance(current, dict), 'source file/directory collision')
        require(parts[-1] not in current, 'source path collision')
        current[parts[-1]] = (record['mode'], digest)

    def tree(node):
        rows = []
        for name, child in node.items():
            mode, digest = ('40000', tree(child)) if isinstance(child, dict) else child
            key = (name + ('/' if mode == '40000' else '')).encode()
            row = mode.encode() + b' ' + name.encode() + b'\0' + bytes.fromhex(digest)
            rows.append((key, row))
        return git_object('tree', b''.join(row for _, row in sorted(rows)))
    return tree(root)


def verify_source(entry, files, build, config):
    paths = entry['files']
    inventory = json_bytes(files[paths['source_inventory']])
    hashes = inventory_hashes(inventory)
    require(inventory.get('source_commit') == entry['source_commit'] and
            inventory.get('source_tree') == entry['source_tree'], 'source inventory identity mismatch')
    require(hashes == build['source_files_sha256'], 'source differs from the original build inventory')
    records = inventory['files']
    gitlinks = inventory.get('gitlinks', {})
    require(gitlinks == config.get('source_gitlinks', {}), 'unreviewed or changed source gitlink')
    require(source_tree_sha(records, gitlinks) == entry['source_tree'], 'source Git tree mismatch')
    commit = json_bytes(files[paths['source_commit_api']])
    tree = json_bytes(files[paths['source_tree_api']])
    require(commit.get('sha') == entry['source_commit'] and
            commit.get('tree', {}).get('sha') == entry['source_tree'] and
            tree.get('sha') == entry['source_tree'] and tree.get('truncated') is False,
            'original Git API commit/tree identity mismatch')
    require(all(item.get('type') in ('tree', 'blob', 'commit') for item in tree.get('tree', [])), 'unsupported Git API tree type')
    api_links = {item['path']: {'mode': item['mode'], 'git_commit_sha': item['sha']}
                 for item in tree.get('tree', []) if item.get('type') == 'commit'}
    require(api_links == gitlinks, 'source gitlink differs from the original recursive tree API')
    api_files = {item['path']: item for item in tree.get('tree', []) if item.get('type') == 'blob'}
    require(set(api_files) == set(records) and all(
        item.get('type') == 'blob' and item.get('mode') == records[path]['mode'] and
        item.get('sha') == records[path]['git_blob_sha'] and item.get('size') == records[path]['bytes']
        for path, item in api_files.items()), 'source inventory differs from the original recursive tree API')
    source = tar_source_files(files[paths['source_archive']])
    excluded = set(hashes) - source.keys()
    require(set(source).issubset(hashes) and sorted(excluded) == entry['excluded_source_paths'] and
            all(path.startswith('releases/') and path.endswith('.rbf') for path in excluded),
            'source snapshot omits files other than historical release RBFs')
    for path, data in source.items():
        require(sha256(data) == hashes[path] and git_object('blob', data) == records[path]['git_blob_sha'] and
                records[path]['bytes'] == len(data), 'source file hash/size mismatch: ' + path)
    require(hashes.get('llapi/rtl/llapi_protocol.sv') == LLAPI12_DRIVER_SHA256 and
            hashes.get('llapi/rtl/llapi_controller_port.sv') == ADAPTER_SHA256,
            'source does not select the canonical LLAPI 1.2 engine/adapter')
    verify_mirrors(config, hashes)
    return hashes, source


def verify_jobs(entry, files, config=None):
    run = json_bytes(files[entry['files']['run_api']])
    require(str(run.get('id')) == entry['run_id'] and run.get('head_sha') == entry['source_commit'] and
            str(run.get('run_attempt')) == entry['run_attempt'] and run.get('status') == 'completed' and
            run.get('repository', {}).get('full_name') == entry['repository'], 'run API identity/state mismatch')
    jobs = json_bytes(files[entry['files']['jobs_api']]).get('jobs', [])
    policy = SPECIAL_VALIDATORS.get((config or {}).get('validator'))
    if policy is not None:
        policy.verify_jobs(entry, run, jobs)
        return
    validate = [job for job in jobs if job.get('name') == 'validate']
    compile_jobs = [job for job in jobs if job.get('name') == 'compile']
    require(len(validate) == len(compile_jobs) == 1, 'missing/ambiguous validation or compilation job')
    require(validate[0].get('status') == 'completed' and validate[0].get('conclusion') == 'success',
            'remote functional/build-gate validation did not pass')
    require(compile_jobs[0].get('status') == 'completed' and
            compile_jobs[0].get('conclusion') in ('success', 'failure'), 'compilation job not complete')
    for job in (validate[0], compile_jobs[0]):
        require(str(job.get('run_id')) == entry['run_id'] and
                job.get('head_sha') == entry['source_commit'], 'job belongs to another run/source')


def verify_functional(config, entry, files, hashes):
    policy = SPECIAL_VALIDATORS.get(config.get('validator'))
    if policy is not None:
        return policy.verify_functional(entry, files, hashes)
    require('VALIDATION.json' in files, 'missing original functional validation')
    result = json_bytes(files['VALIDATION.json'])
    tests = result.get('tests', [])
    require(result.get('accepted_for_functional_review') is True and
            result.get('scope') == 'full_functional' and result.get('selected_scope_passed') is True and
            tests and all(test.get('passed') is True for test in tests) and
            config['functional_cases'].issubset({test.get('case') for test in tests}),
            'full functional validation is incomplete or failed')
    require(result.get('driver_version') == '1.2' and
            result.get('driver_sha256') == LLAPI12_DRIVER_SHA256 and
            result.get('upstream_reference') == entry['upstream_commit'], 'functional source contract mismatch')
    tested = result.get('sources_sha256', {})
    require(tested and tested.get('llapi/rtl/llapi_protocol.sv') == LLAPI12_DRIVER_SHA256 and
            tested.get('llapi/rtl/llapi_controller_port.sv') == ADAPTER_SHA256 and
            all(hashes.get(path) == digest for path, digest in tested.items()),
            'functional tests used different source bytes')
    require(result.get('hardware_tested') is False and result.get('physical_cdc_verified') is False,
            'functional receipt unexpectedly claims physical validation')


def require_generated_rbf(build):
    require(build.get('rbf_generated') is True and isinstance(build.get('generated_rbf'), dict),
            'no generated RBF: this run is evidence only and cannot be installed')


def verify_compiler(build, reports, config=None):
    runner = (config or {}).get('quartus_runner', quartus_runner)
    require(build.get('build_image') == build.get('expected_build_image') == runner.BUILD_IMAGE,
            'compiler image is not the reviewed Quartus 17.0.2 image')
    require(build.get('reported_build_image') in (None, runner.BUILD_IMAGE) and
            build.get('image_pull_returncode') == 0 and build.get('version_returncode') == 0,
            'compiler image pull/version probe failed or reported another image')
    calculated = runner.version_evidence(reports['quartus-version.log'].decode(errors='replace'))
    require(calculated['accepted'] is True and build.get('compiler_version_passed') is True and
            json_bytes(reports['COMPILER-VERSION.json']) == calculated == build.get('compiler_version'),
            'compiler version receipt differs from the original version log or native Quartus contract')


def verify_declared_provenance(latest, source_bytes, source_hash, config=None):
    keys = (config or {}).get('provenance_keys', PROVENANCE_KEYS)
    declared = latest.get('declared_provenance', {})
    manifest = json_bytes(source_bytes)
    require(latest.get('manifest_sha256') == source_hash == sha256(source_bytes) and
            set(declared) == set(keys) and
            declared == {key: manifest.get(key) for key in keys},
            'upstream manifest source/provenance changed')


def verify_latest_upstream(entry, latest, config=None):
    policy = SPECIAL_VALIDATORS.get((config or {}).get('validator'))
    if policy is not None and hasattr(policy, 'verify_latest_upstream'):
        return policy.verify_latest_upstream(entry, latest)
    require(latest.get('accepted') is True and
            latest.get('observed_upstream_commit') == latest.get('reviewed_upstream_commit') == entry['upstream_commit'] and
            latest.get('reviewed_legacy_commit') == entry['legacy_llapi_commit'] and
            latest.get('upstream_repository') == entry['upstream_repository'], 'latest-upstream receipt mismatch')


def combined_build_passed(build, config=None):
    keys = ('latest_upstream_passed', 'compiler_version_passed', 'compile_success',
            'five_category_timing_passed', 'multicorner_timing_passed', 'constraints_passed',
            'synthesis_driver_verified') + (config or {}).get('extra_acceptance_gates', ())
    return all(build[key] for key in keys) and not build['errors']


def experimental_disposition(build, native, multi):
    if build['compile_and_timing_passed'] is True:
        require(native.get('accepted') is True and multi.get('accepted') is True, 'accepted build has rejected timing')
        return 'timing_passed_hardware_pending'
    measured_negative = any(value < 0 for timing in (native, multi)
                            for value in timing.get('worst_slack_ns', {}).values()) or any(
        row['slack_ns'] < 0 or row['end_point_tns_ns'] < 0
        for categories in multi.get('corners', {}).values()
        for rows in categories.values() for row in rows)
    require(measured_negative and any(timing.get('accepted') is False and
            timing.get('error') == 'At least one reported slack or TNS is negative'
            for timing in (native, multi)),
            'rejected build has no measured negative timing; refusing to mislabel unrelated failure')
    return 'diagnostic_timing_failed'


def verify_build_reports(entry, reports, build, config=None):
    """Reparse immutable native/multicorner reports; timing failure remains failure."""
    parser_module = (config or {}).get('evidence', evidence)
    require_generated_rbf(build)
    require(build.get('latest_upstream_passed') is True and build.get('driver_verified') is True and
            build.get('upstream_sdc_preserved') is True, 'build provenance/driver preflight failed')
    require(build.get('changed_tracked_sources') == [], 'tracked source changed during compilation')
    for key in (config or {}).get('extra_acceptance_gates', ()):
        require(build.get(key) is True, 'required current-source build gate did not pass: ' + key)
    verify_compiler(build, reports, config)
    latest = json_bytes(reports['UPSTREAM-LATEST.json'])
    require(latest == build['latest_upstream'], 'latest-upstream receipt mismatch')
    verify_latest_upstream(entry, latest, config)
    report_hashes = build['report_files_sha256']
    require(report_hashes and set(reports) == set(report_hashes) | {'BUILD.json', 'experimental/BUILD.json'},
            'original build archive is incomplete or contains unrecorded members')
    for path, digest in report_hashes.items():
        require(sha256(reports[path]) == digest, 'original build member changed: ' + path)
    for phase in ('compile', 'multicorner'):
        originals = build[phase + '_reports']
        require(originals, 'missing original ' + phase + ' reports')
        for name, record in originals.items():
            path = phase + '-reports/' + str(relative_path(name))
            require(path in reports and record.get('fresh') is True and
                    str(record.get('archived_as', '')).endswith('/' + path) and
                    record.get('sha256') == sha256(reports[path]) and record.get('bytes') == len(reports[path]),
                    'missing/stale original report: ' + path)

    parsed = {}
    with tempfile.TemporaryDirectory(prefix='llapi-console-reports-') as temporary:
        root = Path(temporary)
        for label, phase, parser, kwargs in (
            ('TIMING-native', 'compile', parser_module.timing_evidence, {}),
            ('TIMING-multicorner', 'multicorner', parser_module.timing_evidence, {'multicorner': True}),
            ('CONSTRAINTS-native', 'compile', parser_module.constraints_evidence, {}),
            ('CONSTRAINTS-multicorner', 'multicorner', parser_module.constraints_evidence, {}),
            ('SYNTHESIS', 'compile', parser_module.synthesis_evidence, {}),
        ):
            suffix = '.map.rpt' if label == 'SYNTHESIS' else '.sta.rpt'
            member = phase + '-reports/output_files/' + entry['revision'] + suffix
            require(member in reports, 'missing archived native report: ' + member)
            path = root / (label + '.rpt')
            path.write_bytes(reports[member])
            calculated = json_bytes(encode_json(parser(path, 0, **kwargs)))
            original = json_bytes(reports[label + '.json'])
            require({k: v for k, v in calculated.items() if k != 'report'} ==
                    {k: v for k, v in original.items() if k != 'report'},
                    'summary differs from original report: ' + label)
            parsed[label] = original

    native, multi = parsed['TIMING-native'], parsed['TIMING-multicorner']
    for timing in (native, multi):
        require(timing['accepted'] is True or
                timing.get('error') == 'At least one reported slack or TNS is negative',
                'timing evidence is incomplete or invalid; it is not a measured timing failure')
    constraints = parsed['CONSTRAINTS-native']['accepted'] and parsed['CONSTRAINTS-multicorner']['accepted']
    require(build['five_category_timing_passed'] is native['accepted'] and
            build['multicorner_timing_passed'] is bool(build['multicorner_sta_success'] and multi['accepted']) and
            build['constraints_passed'] is constraints and
            build['synthesis_driver_verified'] is parsed['SYNTHESIS']['accepted'], 'original outcome flags contradict reports')
    require(constraints and parsed['SYNTHESIS']['accepted'], 'source/constraint integration is not verified')
    require(build['multicorner_sta_success'] is (build.get('multicorner_sta_returncode') == 0),
            'multicorner command result mismatch')
    require(build['compile_success'] is (build.get('compile_returncode') == 0), 'compile command result mismatch')
    passed = combined_build_passed(build, config)
    require(build['compile_and_timing_passed'] is passed, 'combined build acceptance was altered')
    require(json_bytes(reports['TIMING.json']) == {
        'accepted': native['accepted'] and build['multicorner_timing_passed'],
        'native': native, 'multicorner': multi}, 'aggregate timing receipt mismatch')
    return parsed


def verify_core(core, entry, files, date, extra_payloads=None):
    require(core in VALIDATORS, 'console validator has not been reviewed: ' + core)
    config = VALIDATORS[core]
    for key in ('repository', 'revision', 'upstream_repository', 'variant', 'validator'):
        require(entry.get(key) == config[key], 'unsupported core/variant identity: ' + key)
    for key in ('source_commit', 'source_tree', 'upstream_commit'):
        require(re.fullmatch('[0-9a-f]{40}', entry.get(key, '')), 'invalid ' + key)
    if config.get('no_legacy_llapi_parent'):
        require('legacy_llapi_commit' in entry and entry['legacy_llapi_commit'] is None,
                'new controller port must retain its explicit absent legacy parent')
    else:
        require(re.fullmatch('[0-9a-f]{40}', entry.get('legacy_llapi_commit', '')),
                'invalid legacy_llapi_commit')
    policy = SPECIAL_VALIDATORS.get(config.get('validator'))
    if policy is not None:
        policy.verify_identity(entry)
    for key in ('run_id', 'run_attempt'):
        require(re.fullmatch('[1-9][0-9]*', entry.get(key, '')), 'invalid ' + key)
    paths = entry['files']
    roles = evidence_roles(config)
    require(set(paths) == set(roles), 'missing/unknown console evidence role')
    for role, filename in roles.items():
        require(paths[role] == 'cores/' + core + '/' + filename and paths[role] in files,
                'missing/unsafe console evidence path')
    reports = verify_artifact(files[paths['build_archive']], files[paths['build_api']], entry['artifact_ids']['build'], entry)
    functional = verify_artifact(files[paths['functional_archive']], files[paths['functional_api']], entry['artifact_ids']['functional'], entry)
    extras = {kind: verify_artifact(files[paths[kind + '_archive']], files[paths[kind + '_api']],
                                   entry['artifact_ids'][kind], entry)
              for kind in config.get('extra_artifacts', ())}
    build = json_bytes(reports['BUILD.json'])
    require_generated_rbf(build)
    require(sha256(reports['BUILD.json']) == entry['build_json_sha256'], 'original BUILD receipt hash mismatch')
    require(build.get('schema_version') == 1 and build.get('revision') == entry['revision'] and
            build.get('source_repository') == entry['repository'] and
            build.get('source_commit') == build.get('trigger_sha') == entry['source_commit'] and
            build.get('source_tree') == entry['source_tree'] and
            str(build.get('run_id')) == entry['run_id'] and str(build.get('run_attempt')) == entry['run_attempt'],
            'original BUILD identity mismatch')
    require(build.get('driver_version') == '1.2' and build.get('driver_sha256') == LLAPI12_DRIVER_SHA256 and
            build.get('adapter_sha256') == ADAPTER_SHA256 and
            build.get('upstream_repository') == entry['upstream_repository'] and
            build.get('upstream_commit') == entry['upstream_commit'] and
            build.get('legacy_llapi_commit') == entry['legacy_llapi_commit'], 'original source/driver identity mismatch')
    for key in config.get('source_reference_fields', ()):
        require(key in build and build[key] == entry.get(key), 'original source reference mismatch: ' + key)
    require(entry['original_outcomes'] == {key: build.get(key) for key in outcome_keys(config)}, 'original outcome flags changed')
    require(build.get('candidate_accepted') is False and build.get('stable_accepted') is False and
            build.get('physical_cdc_passed') is False and build.get('hardware_validation') == 'pending' and
            build.get('publication') == 'not_performed', 'experimental-only physical acceptance policy changed')
    hashes, source = verify_source(entry, files, build, config)
    if policy is not None and hasattr(policy, 'verify_source_ancestry'):
        policy.verify_source_ancestry(entry, files)
    verify_jobs(entry, files, config)
    verify_functional(config, entry, functional, hashes)
    if policy is not None:
        before = policy.verify_build_binding(build, reports, functional, source)
        verify_latest_upstream(entry, before, config)
        verify_declared_provenance(before, source['llapi/UPSTREAM.json'], hashes.get('llapi/UPSTREAM.json'), config)
    if 'upstream' in extras:
        upstream = json_bytes(extras['upstream']['UPSTREAM-LATEST.json'])
        verify_latest_upstream(entry, upstream, config)
        verify_declared_provenance(upstream, source['llapi/UPSTREAM.json'], hashes.get('llapi/UPSTREAM.json'), config)
    if policy is not None and hasattr(policy, 'verify_extra_artifacts'):
        policy.verify_extra_artifacts(entry, extras, build, reports, functional, source, hashes)
    parsed = verify_build_reports(entry, reports, build, config)
    latest = build['latest_upstream']
    verify_declared_provenance(latest, source['llapi/UPSTREAM.json'], hashes.get('llapi/UPSTREAM.json'), config)
    binary = build['generated_rbf']
    member = 'experimental/' + entry['revision'] + '.rbf'
    require(binary.get('archived_as') == member and binary.get('name') == entry['revision'] + '.rbf' and
            reports.get('experimental/BUILD.json') == reports['BUILD.json'], 'original RBF/receipt copy missing')
    require(member in reports and type(binary.get('bytes')) is int and len(reports[member]) == binary['bytes'] > 0 and
            sha256(reports[member]) == binary['sha256'], 'RBF hash/size mismatch')
    expected_rbf = {'member': member, 'bytes': binary['bytes'], 'sha256': binary['sha256'],
                    'menu_name': config['menu_prefix'] + '_Experimental_' + date + '.rbf'}
    require(entry['rbf'] == expected_rbf, 'RBF menu identity mismatch')
    disposition = experimental_disposition(build, parsed['TIMING-native'], parsed['TIMING-multicorner'])
    require(entry.get('disposition') == disposition, 'experimental timing disposition mismatch')
    summary = {'core': core, 'variant': entry['variant'], 'source_commit': entry['source_commit'],
               'upstream_commit': entry['upstream_commit'], 'run_id': entry['run_id'], 'rbf': expected_rbf,
               'disposition': disposition, 'original_outcomes': entry['original_outcomes'],
               'native_worst_slack_ns': parsed['TIMING-native'].get('worst_slack_ns'),
               'multicorner_worst_slack_ns': parsed['TIMING-multicorner'].get('worst_slack_ns'),
               'source_files_verified': len(source), 'source_git_tree_verified': True,
               'unexpanded_alternate_target_gitlinks': config.get('source_gitlinks', {}),
               'original_actions_archives_preserved': True, 'limitations': build['limitations']}
    if policy is not None and hasattr(policy, 'additional_payloads'):
        additions, launcher = policy.additional_payloads(entry, source, date)
        summary['launcher'] = launcher
        if extra_payloads is not None:
            extra_payloads.update(additions)
    return reports[member], summary


def package_limit(transport):
    require(transport in ('local', release_transport.TRANSPORT), 'unsupported console package transport')
    return MAX_ARCHIVE_BYTES if transport == 'local' else release_transport.MAX_ARCHIVE_BYTES


def validate_package(data, expected_sha256, transport='local'):
    require(len(data) < package_limit(transport), 'package exceeds its reviewed ' + transport + ' transport limit')
    require(re.fullmatch('[0-9a-f]{64}', expected_sha256 or '') and sha256(data) == expected_sha256,
            'package SHA256 does not match the pinned catalog')
    files = zip_files(data)
    manifest = json_bytes(files['MANIFEST.json'])
    require(manifest.get('schema_version') == 1 and manifest.get('package') == PACKAGE and
            manifest.get('destination') == '_SNAC+LLAPI Enhanced/_Experimental' == DESTINATION and
            manifest.get('driver_version') == '1.2' and manifest.get('stable_accepted') is False and
            manifest.get('hardware_validation') == 'pending', 'unsupported console package identity/destination')
    require(re.fullmatch('[0-9]{8}', manifest.get('date', '')), 'invalid package date')
    require(manifest.get('cores') and set(manifest['cores']).issubset(VALIDATORS), 'unsupported/empty core list')
    require(manifest.get('transport', 'local') == transport,
            'package transport differs from its manifest')
    if transport == release_transport.TRANSPORT:
        require(set(manifest['cores']) == {'Vectrex'}, 'Release transport is reviewed only for this Vectrex bundle')
    require('README.pt.md' in files and set(manifest['files']) == set(files) - {'MANIFEST.json'}, 'outer package inventory mismatch')
    for path, record in manifest['files'].items():
        require(set(record) == {'bytes', 'sha256'} and type(record['bytes']) is int and
                record['bytes'] == len(files[path]) and record['sha256'] == sha256(files[path]),
                'package member hash/size mismatch: ' + path)
    package_id = '-'.join(sorted(manifest['cores'])) + '-' + manifest['date'] + '-' + expected_sha256[:12]
    docs = DOCS / package_id
    payloads = {docs / path: value for path, value in files.items()}
    summaries = []
    for core, entry in manifest['cores'].items():
        extra_payloads = {}
        rbf, summary = verify_core(core, entry, files, manifest['date'], extra_payloads)
        payloads[PurePosixPath(STAGING_DESTINATION) / summary['rbf']['menu_name']] = rbf
        for name, content in extra_payloads.items():
            require(len(relative_path(name).parts) == 1 and name.endswith('.mgl'),
                    'additional console payload is not an allowed launcher filename')
            payloads[PurePosixPath(STAGING_DESTINATION) / name] = content
        payloads[docs / 'cores' / core / 'VERIFIED-SUMMARY.json'] = encode_json(summary)
        summaries.append(summary)
    return manifest, payloads, summaries


def install_payloads(payloads, target):
    requested = Path(target)
    require(not requested.is_symlink(), 'target is a symlink')
    target = requested.resolve()
    # Validate every destination first. Existing entries are immutable; an exact rerun is safe.
    for name, data in payloads.items():
        relative_path(str(name))
        require(str(name).startswith(STAGING_DESTINATION + '/') or str(name).startswith(str(DOCS) + '/'),
                'payload escapes console-refresh destinations')
        destination = target / str(name)
        require(destination.resolve().is_relative_to(target), 'destination escapes target')
        require(not destination.is_symlink() and (not destination.exists() or destination.is_file()), 'unsafe destination')
        require(not destination.exists() or destination.read_bytes() == data, 'refusing to overwrite existing file: ' + str(name))
        for parent in destination.parents:
            if parent == target:
                break
            require(not parent.is_symlink() and (not parent.exists() or parent.is_dir()), 'unsafe destination parent')
    for name, data in payloads.items():
        destination = target / str(name)
        if destination.exists():
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=destination.parent, prefix='.console-refresh-', delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(data)
                output.flush()
                os.fchmod(output.fileno(), 0o644)
                os.replace(temporary, destination)
            finally:
                temporary.unlink(missing_ok=True)


def package_inputs(catalog):
    catalog = Path(catalog)
    config = json_bytes(catalog.read_bytes())
    require(config.get('schema_version') == 1 and config.get('destination') == DESTINATION and
            isinstance(config.get('packages'), list), 'invalid console-refresh catalog')
    seen = set()
    for item in config['packages']:
        path = relative_path(item['archive'])
        require(len(path.parts) == 1 and path.suffix == '.zip' and str(path) not in seen,
                'invalid/duplicate console package filename')
        seen.add(str(path))
        transport = item.get('transport', 'local')
        package_limit(transport)
        if transport == 'local':
            require(set(item) == {'archive', 'sha256'}, 'unknown local console package fields')
            data = (catalog.parent / str(path)).read_bytes()
        else:
            data = release_transport.download_package(item)
        yield data, item['sha256'], transport


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('verify', 'install'))
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archive', type=Path)
    source.add_argument('--catalog', type=Path)
    parser.add_argument('--sha256')
    parser.add_argument('--transport', choices=('local', release_transport.TRANSPORT))
    parser.add_argument('--target', type=Path)
    args = parser.parse_args()
    require(args.catalog is None or args.transport is None,
            '--transport is only valid with --archive; catalog records select their own transport')
    packages = package_inputs(args.catalog) if args.catalog else [
        (args.archive.read_bytes(), args.sha256, args.transport or 'local')]
    payloads, summaries = {}, []
    for data, digest, transport in packages:
        _, additions, cores = validate_package(data, digest, transport)
        for path, content in additions.items():
            require(path not in payloads or payloads[path] == content, 'conflicting console packages')
            payloads[path] = content
        summaries.extend(cores)
    if args.command == 'install':
        require(args.target is not None, '--target is required for install')
        install_payloads(payloads, args.target)
    print(encode_json({'cores': summaries, 'files': len(payloads), 'destination': DESTINATION,
                       'staging_destination': STAGING_DESTINATION, 'stable_accepted': False,
                       'hardware_validation': 'pending', 'existing_files_preserved': True}).decode(), end='')


if __name__ == '__main__':
    main()
