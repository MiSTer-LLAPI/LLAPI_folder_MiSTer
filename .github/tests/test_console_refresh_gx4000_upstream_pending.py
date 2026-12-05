"""Inactive GX4000 refresh checks; synthetic fixtures cannot publish a package."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import console_refresh_gx4000_upstream as gx
import package_console_refresh as packager

ENTRY = {'upstream_commit': gx.latest_upstream.UPSTREAM_SHA, 'legacy_llapi_commit': None}
PYTHON_FIXTURE = '/usr/bin/python3'


def functional_fixture():
    hashes = {name: installer.sha256(('synthetic source: ' + name).encode()) for name in gx.FUNCTIONAL_SOURCES}
    hashes['llapi/rtl/llapi_protocol.sv'] = installer.LLAPI12_DRIVER_SHA256
    hashes['llapi/rtl/llapi_controller_port.sv'] = installer.ADAPTER_SHA256
    hashes['llapi/rtl/llapi_snapshot_cdc.sv'] = gx.MAILBOX_SHA256
    receipt = {
        'accepted_for_functional_review': True, 'scope': 'full_functional', 'selected_scope_passed': True,
        'driver_version': '1.2', 'upstream_reference': ENTRY['upstream_commit'], 'legacy_llapi_reference': None,
        'default_on': True, 'osd_banner': gx.OSD_BANNER, 'full_machine_simulated': False,
        'tests': [{'case': case, 'passed': True} for case in sorted(gx.functional.REQUIRED_CASES)],
        'sources_sha256': hashes, 'publication': 'not_performed',
        **{key: False for key in ('quartus_compiled', 'rbf_generated', 'timing_accepted',
                                 'physical_cdc_verified', 'hardware_tested', 'stable_accepted')},
    }
    return receipt, dict(hashes)


def latest_fixture():
    return {
        'schema_version': 1, 'accepted': True,
        'observed_upstream_commit': gx.latest_upstream.UPSTREAM_SHA,
        'reviewed_upstream_commit': gx.latest_upstream.UPSTREAM_SHA,
        'reviewed_legacy_commit': None, 'upstream_repository': gx.CONFIG['upstream_repository'],
        'ref': gx.latest_upstream.UPSTREAM_REF, 'remote': gx.latest_upstream.REMOTE_URL,
        'command': ['git', 'ls-remote', '--exit-code', '--refs', gx.latest_upstream.REMOTE_URL, gx.latest_upstream.UPSTREAM_REF],
        'returncode': 0, 'stdout': gx.latest_upstream.UPSTREAM_SHA + '\t' + gx.latest_upstream.UPSTREAM_REF + '\n',
        'checked_at': '2026-12-05T07:28:02+00:00', 'finished_at': '2026-12-05T07:28:06+00:00',
    }


def native_fixture():
    _, hashes = functional_fixture()
    commands = {
        'version_check': ['verilator', '--version'],
        'pin_check': ['bash', 'scripts/ci/install-verilator.sh', '--check'],
        'index_check': [PYTHON_FIXTURE, 'sim/select_tests.py', '--check'],
        'selected_tests': [PYTHON_FIXTURE, 'sim/select_tests.py', '--base', gx.latest_upstream.UPSTREAM_SHA, '--run'],
    }
    version = 'Verilator ' + gx.native.VERILATOR_VERSION + ' synthetic unit fixture'
    selected = sorted(gx.native.REQUIRED_BENCHES)
    logs = {
        'version_check.log': (version + '\n').encode(),
        'pin_check.log': ('Verilator ' + gx.native.VERILATOR_VERSION + ' already installed under /synthetic/test\n').encode(),
        'index_check.log': b'select_tests: index OK (90 rows)\n',
        'selected_tests.log': ('Selected:\n' + '\n'.join('  ' + name + '  reason' for name in selected) +
                               '\nRelevant slow benches (not selected):\n').encode(),
    }
    receipt = {
        'schema_version': 1, 'accepted': True, 'upstream_reference': ENTRY['upstream_commit'],
        'verilator_expected_commit': gx.native.VERILATOR_COMMIT, 'verilator_version': version,
        'hardware_tested': False, 'selected_benches': selected, 'sources_sha256': hashes,
        'commands': [{'case': name, 'command': command, 'returncode': 0, 'log': name + '.log',
                      'sha256': installer.sha256(logs[name + '.log'])} for name, command in commands.items()],
    }
    return receipt, {**logs, 'NATIVE-VALIDATION.json': installer.encode_json(receipt)}, dict(hashes)


def source_fixture():
    # These bytes and temporary hash overrides are restricted to unit fixtures.
    native_top = (b"assign USER_OUT = '1;\n.joystick_0(joy1_usb)\n.joystick_1(joy2_usb)\n"
                  b'.status_menumask(status_menumask)\n// native machine pipeline\n')
    upstream = {name: ('synthetic native: ' + name + '\n').encode() for name in gx.UPSTREAM_NATIVE_SHA256}
    upstream['Amstrad.sv'] = native_top
    upstream['Amstrad.qsf'] = b'LAST_QUARTUS_VERSION "17.0.2 Standard Edition"\r\nSEED 2\r\n'
    source = dict(upstream)
    top = native_top.replace(b"assign USER_OUT = '1;", b"assign USER_OUT = llapi_selected ? llapi_user_out : 7'h7f;")
    top = top.replace(b'.joystick_0(joy1_usb)', b'.joystick_0(joy1_host)').replace(b'.joystick_1(joy2_usb)', b'.joystick_1(joy2_host)')
    top = top.replace(b'.status_menumask(status_menumask)', b'.status_menumask(native_status_menumask)')
    for block in ('banner', 'menu', 'declarations', 'bridge'):
        top += ('// LLAPI12 BEGIN ' + block + '\n// synthetic addition\n// LLAPI12 END ' + block + '\n').encode()
    source['Amstrad.sv'] = top
    source['Amstrad.qsf'] = upstream['Amstrad.qsf'].replace(b'Standard Edition', b'Lite Edition')
    for name in gx.INTEGRATION_SHA256:
        source.setdefault(name, ('synthetic integration: ' + name + '\n').encode())
    manifest = {
        'schema_version': 1, 'upstream_repository': gx.CONFIG['upstream_repository'], 'upstream_branch': 'master',
        'upstream_commit': gx.latest_upstream.UPSTREAM_SHA, 'driver_version': '1.2', 'llapi_parent_commit': None,
        'source_repository': gx.CONFIG['repository'], 'source_branch': gx.SOURCE_BRANCH,
        'previous_candidate_commit': gx.PREVIOUS_CANDIDATE_COMMIT,
        'previous_upstream_commit': gx.PREVIOUS_UPSTREAM_COMMIT, 'upstream_commits_integrated': 40,
        'profile_status_fields': {'port_1': [46, 45], 'port_2': [48, 47]},
        'guide_menu_mask_bits': {'port_1': [10, 11, 13], 'port_2': [0, 14, 15]},
        'native_plus_display_status_field': [58, 56], 'llapi_menu_pages': [7, 8],
        'physical_button_order_verified': False, 'default_on': True, 'guide_identity_changes_profile': False,
    }
    source['llapi/UPSTREAM.json'] = installer.encode_json(manifest)
    source[gx.LAUNCHER_SOURCE] = gx.LAUNCHER_TEMPLATE
    native_pins = {name: installer.sha256(data) for name, data in upstream.items()}
    integration_pins = {name: installer.sha256(source[name]) for name in gx.INTEGRATION_SHA256}
    return source, native_pins, integration_pins


def binding_fixture():
    receipt, _ = functional_fixture(); original = installer.encode_json(receipt)
    source, native_pins, integration_pins = source_fixture()
    settings = {name: installer.sha256(data) for name, data in source.items()
                if Path(name).suffix in ('.qsf', '.qpf', '.qip', '.sdc', '.tcl', '.qdf')}
    before = latest_fixture()
    reports = {'functional/VALIDATION.json': original, 'UPSTREAM-BEFORE-PULL.json': installer.encode_json(before)}
    reports.update({phase + '-settings/' + name: source[name] for phase in ('original', 'compiled') for name in settings})
    build = {
        'core': 'GX4000', 'functional_passed': True,
        'functional_evidence': {'accepted': True, 'mismatched_sources': [], 'receipt_sha256': installer.sha256(original),
            'archived_as': 'functional/VALIDATION.json', 'passed_cases': 11,
            'verified_source_files': len(gx.FUNCTIONAL_SOURCES), 'required_cases': sorted(gx.functional.REQUIRED_CASES)},
        'cdc_scoped_net_bounds': deepcopy(gx.CDC_BOUNDS), 'default_on': True, 'osd_banner': gx.OSD_BANNER,
        'controller_profile_selection': 'manual', 'guide_identity_changes_profile': False,
        'native_controller_button_order_verified': False,
        'fork_compatibility': 'incomplete upstream; this controller port does not resolve it',
        'reviewed_source_candidate': 'new GX4000 port on selected experimental fork', 'reviewed_qsf_change': gx.QSF_CHANGE,
        'native_regressions_passed': True, 'compile_success': True, 'five_category_timing_passed': True,
        'multicorner_timing_passed': True, 'compile_and_timing_passed': True,
        'destination': gx.DESTINATION, 'distribution_filename_prefix': gx.CONFIG['menu_prefix'],
        'launcher_path': gx.LAUNCHER_SOURCE, 'launcher_model': 'GX4000', 'launcher_sha256': gx.LAUNCHER_SOURCE_SHA256,
        'direct_rbf_machine_default': 'native CPC; use the supplied MGL for GX4000',
        'original_settings_sha256': settings, 'compiled_settings_sha256': settings, 'upstream_before_image_pull': before,
    }
    return build, reports, {'VALIDATION.json': original}, source, native_pins, integration_pins


def timing_fixture(multicorner):
    text = ''.join('Info (332146): Worst-case ' + category + ' slack is 0.100\n' for category in sorted(gx.evidence.TIMING_CATEGORIES))
    if multicorner:
        for corner in sorted(gx.evidence.EXPECTED_CORNERS):
            for category in sorted(gx.evidence.TIMING_CATEGORIES):
                text += '\n; ' + corner + ' ' + category.title() + ' Summary ;\n; Clock ; Slack ; End Point TNS ;\n; synthetic_clock ; 0.100 ; 0.000 ;\n\n'
    return text


class GX4000UpstreamPendingChecks(unittest.TestCase):
    def test_publication_metadata_and_catalog_remain_pending(self):
        self.assertEqual(gx.REVIEWED_PUBLICATIONS, {})
        self.assertNotIn('GX4000', installer.VALIDATORS)
        self.assertNotIn(gx.CONFIG['validator'], installer.SPECIAL_VALIDATORS)
        directory = Path(__file__).resolve().parents[1]
        handoff = json.loads((directory / 'console_refresh_inputs_GX4000.upstream.pending.json').read_text())
        given = handoff['cores']['GX4000']
        self.assertIs(given['ready_for_experimental_handoff'], False)
        self.assertIsNone(given['published_source_commit']); self.assertIsNone(given['published_run_id'])
        self.assertNotIn('rbf', given); self.assertFalse(any(k.endswith('_artifact_id') for k in given))
        self.assertNotIn('GX4000', (directory / 'console_refresh_packages.json').read_text())
        with self.assertRaisesRegex(ValueError, 'unsupported/empty'): packager.make_package(handoff)
        with mock.patch.dict(installer.VALIDATORS, {'GX4000': gx.CONFIG}):
            with self.assertRaisesRegex(ValueError, 'handoff is pending'): packager.make_package(handoff)
        for source in (None, gx.REVIEWED_LOCAL_SOURCE_COMMIT, gx.PREVIOUS_CANDIDATE_COMMIT):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'pending or unreviewed'):
                gx.verify_identity(dict(ENTRY, source_commit=source))

    def test_actual_historical_compare_demonstrates_transitive_ancestry_only(self):
        data = json.loads((Path(__file__).parent / 'fixtures/gx4000_historical_ancestry.json').read_text())
        ancestor, head = data['base_commit']['sha'], data['commits'][-1]['sha']
        tree = data['commits'][-1]['commit']['tree']['sha']
        self.assertNotIn(ancestor, [p['sha'] for p in data['commits'][-1]['parents']])
        gx.verify_ancestor_compare(data, ancestor, head, tree)
        for action in ('repo', 'base', 'merge_base', 'diverged', 'behind', 'truncated', 'duplicate', 'head_tree', 'no_parent_chain'):
            bad = deepcopy(data)
            if action == 'repo': bad['url'] = bad['url'].replace('MiSTer-LLAPI/', 'another-owner/')
            if action == 'base': bad['base_commit']['sha'] = head
            if action == 'merge_base': bad['merge_base_commit']['sha'] = head
            if action == 'diverged': bad['status'] = 'diverged'
            if action == 'behind': bad['behind_by'] = 1
            if action == 'truncated': bad['commits'].pop(0)
            if action == 'duplicate': bad['commits'][0] = bad['commits'][1]
            if action == 'head_tree': bad['commits'][-1]['commit']['tree']['sha'] = '0' * 40
            if action == 'no_parent_chain': bad['commits'][-1]['parents'] = []
            with self.subTest(action=action), self.assertRaises(ValueError):
                gx.verify_ancestor_compare(bad, ancestor, head, tree)

    def test_functional_receipt_requires_complete_current_inputs_and_no_physical_claims(self):
        receipt, hashes = functional_fixture()
        self.assertEqual(len(gx.functional.REQUIRED_CASES), 11)
        self.assertEqual(len(gx.FUNCTIONAL_SOURCES), 43)
        gx.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(receipt)}, hashes)
        for action in ('missing_case', 'duplicate', 'failed', 'missing_source', 'extra_source', 'old_upstream', 'default_off', 'physical', 'mailbox'):
            bad, supplied = deepcopy(receipt), dict(hashes)
            if action == 'missing_case': bad['tests'].pop()
            if action == 'duplicate': bad['tests'][0] = bad['tests'][1]
            if action == 'failed': bad['tests'][0]['passed'] = False
            if action == 'missing_source': bad['sources_sha256'].pop('.github/workflows/build.yml')
            if action == 'extra_source': bad['sources_sha256']['unexpected.sv'] = '0' * 64
            if action == 'old_upstream': bad['upstream_reference'] = gx.PREVIOUS_UPSTREAM_COMMIT
            if action == 'default_off': bad['default_on'] = False
            if action == 'physical': bad['hardware_tested'] = True
            if action == 'mailbox':
                bad['sources_sha256']['llapi/rtl/llapi_snapshot_cdc.sv'] = '0' * 64
                supplied['llapi/rtl/llapi_snapshot_cdc.sv'] = '0' * 64
            with self.subTest(action=action), self.assertRaises(ValueError):
                gx.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(bad)}, supplied)

    def test_latest_upstream_requires_exact_live_query_receipt(self):
        good = latest_fixture(); gx.verify_latest_upstream(ENTRY, good)
        for action in ('old', 'ref', 'remote', 'command', 'stdout', 'missing_legacy', 'failed', 'reversed_time', 'naive_time'):
            bad = deepcopy(good)
            if action == 'old': bad['observed_upstream_commit'] = gx.PREVIOUS_UPSTREAM_COMMIT
            if action in ('ref', 'remote', 'stdout'): bad[action] += 'changed'
            if action == 'command': bad['command'][-1] = 'refs/heads/another'
            if action == 'missing_legacy': del bad['reviewed_legacy_commit']
            if action == 'failed': bad['returncode'] = 1
            if action == 'reversed_time': bad['finished_at'] = '2026-12-05T07:28:00+00:00'
            if action == 'naive_time': bad['checked_at'] = '2026-12-05T07:28:02'
            with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_latest_upstream(ENTRY, bad)

    def test_native_receipt_binds_six_benches_plus_llapi_and_all_original_logs(self):
        receipt, files, hashes = native_fixture()
        self.assertIn('sim/plus run/classic_rom_loader_tests', gx.native.REQUIRED_BENCHES)
        self.assertEqual(len(gx.native.REQUIRED_BENCHES), 7)
        self.assertEqual(gx.verify_native_receipt(ENTRY, files, hashes, PYTHON_FIXTURE), receipt)
        for action in ('missing', 'reordered', 'failed', 'bool_returncode', 'log', 'log_hash', 'pin', 'source', 'compiled_source', 'bench', 'extra_bench', 'physical', 'python', 'extra_log'):
            r, f, h = native_fixture()
            if action == 'missing': r['commands'].pop()
            if action == 'reordered': r['commands'].reverse()
            if action == 'failed': r['commands'][0]['returncode'] = 1
            if action == 'bool_returncode': r['commands'][0]['returncode'] = False
            if action == 'log': f['pin_check.log'] += b'changed\n'
            if action == 'log_hash': r['commands'][0]['sha256'] = '0' * 64
            if action == 'pin': r['verilator_expected_commit'] = '0' * 40
            if action == 'source': r['sources_sha256'].pop('Amstrad.sv')
            if action == 'compiled_source': h.pop('Amstrad.sv')
            if action == 'bench': r['selected_benches'].remove('sim/plus run/classic_rom_loader_tests')
            if action == 'extra_bench': r['selected_benches'].append('sim invented_test')
            if action == 'physical': r['hardware_tested'] = True
            if action == 'python': r['commands'][2]['command'][0] = '/tmp/unreviewed-python'
            if action == 'extra_log': f['unreviewed.log'] = b'extra'
            f['NATIVE-VALIDATION.json'] = installer.encode_json(r)
            with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_native_receipt(ENTRY, f, h, PYTHON_FIXTURE)

    def test_native_version_index_and_selection_are_not_just_success_flags(self):
        for name, content in (('version_check.log', b'Verilator 5.032 wrong\n'),
                              ('pin_check.log', b'no pin proof\n'),
                              ('index_check.log', b'select_tests: index OK (89 rows)\n'),
                              ('selected_tests.log', b'Selected:\nRelevant slow benches\n')):
            receipt, files, hashes = native_fixture(); files[name] = content
            for command in receipt['commands']:
                if command['log'] == name: command['sha256'] = installer.sha256(content)
            files['NATIVE-VALIDATION.json'] = installer.encode_json(receipt)
            with self.subTest(log=name), self.assertRaises(ValueError): gx.verify_native_receipt(ENTRY, files, hashes, PYTHON_FIXTURE)

    def test_native_build_copy_and_hash_cannot_be_substituted(self):
        receipt, files, _ = native_fixture(); original = files['NATIVE-VALIDATION.json']
        metadata = {'accepted': True, 'archived_as': 'native/NATIVE-VALIDATION.json',
                    'receipt_sha256': installer.sha256(original), 'selected_benches': receipt['selected_benches']}
        build = {'native_evidence': metadata}; reports = {'native/NATIVE-VALIDATION.json': original}
        gx.verify_native_binding(build, reports, original, receipt)
        for action in ('copy', 'hash', 'selection'):
            b, r = deepcopy(build), dict(reports)
            if action == 'copy': r['native/NATIVE-VALIDATION.json'] += b'\n'
            if action == 'hash': b['native_evidence']['receipt_sha256'] = '0' * 64
            if action == 'selection': b['native_evidence']['selected_benches'] = []
            with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_native_binding(b, r, original, receipt)

    def test_native_source_only_allows_the_reviewed_top_and_qsf_transformations(self):
        source, natives, integration = source_fixture()
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            gx.verify_reviewed_source(source)
            for path in ('Amstrad.sdc', 'sys/sys_top.sdc', 'rtl/plus/plus_load_model.v', 'Amstrad.qsf',
                         'scripts/ci/install-verilator.sh', '.github/workflows/build.yml',
                         'llapi/tests/extract_native_routes.py'):
                bad = dict(source); bad[path] += b'changed'
                with self.subTest(path=path), self.assertRaises(ValueError): gx.verify_reviewed_source(bad)
            bad = dict(source); bad['Amstrad.sv'] += b'new native state\n'
            with mock.patch.dict(gx.INTEGRATION_SHA256, {'Amstrad.sv': installer.sha256(bad['Amstrad.sv'])}):
                with self.assertRaisesRegex(ValueError, 'native top'): gx.verify_reviewed_source(bad)

    def test_build_rejects_stale_receipts_physical_claims_and_failed_timing(self):
        build, reports, functional, source, natives, integration = binding_fixture()
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            self.assertEqual(gx.verify_build_binding(build, reports, functional, source), latest_fixture())
            for action in ('functional_copy', 'source_count', 'before_pull', 'compiled_sdc', 'default_off', 'buttons_verified',
                           'native_failed', 'native_timing', 'corner_timing', 'combined_timing', 'launcher_model'):
                b, r = deepcopy(build), dict(reports)
                if action == 'functional_copy': r['functional/VALIDATION.json'] += b'\n'
                if action == 'source_count': b['functional_evidence']['verified_source_files'] -= 1
                if action == 'before_pull': r['UPSTREAM-BEFORE-PULL.json'] = b'{}'
                if action == 'compiled_sdc': r['compiled-settings/Amstrad.sdc'] += b'changed'
                if action == 'default_off': b['default_on'] = False
                if action == 'buttons_verified': b['native_controller_button_order_verified'] = True
                if action == 'native_failed': b['native_regressions_passed'] = False
                if action == 'native_timing': b['five_category_timing_passed'] = False
                if action == 'corner_timing': b['multicorner_timing_passed'] = False
                if action == 'combined_timing': b['compile_and_timing_passed'] = False
                if action == 'launcher_model': b['launcher_model'] = 'CPC'
                with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_build_binding(b, r, functional, source)

    def test_launcher_changes_only_the_dated_rbf_target(self):
        entry = {'rbf': {'menu_name': 'GX4000_LLAPI12_Experimental_20261205.rbf'}}
        entry['launcher'] = gx.prepare_launcher(entry, '20261205')
        payloads, _ = gx.additional_payloads(entry, {gx.LAUNCHER_SOURCE: gx.LAUNCHER_TEMPLATE}, '20261205')
        data = payloads['GX4000_LLAPI12_Experimental_20261205.mgl']
        xml = ET.fromstring(data)
        self.assertEqual(xml.findtext('rbf'), gx.DESTINATION + '/GX4000_LLAPI12_Experimental_20261205')
        self.assertEqual(xml.find('option').attrib, {'page': 'Hardware', 'name': 'Plus model', 'value': 'GX4000'})
        self.assertEqual(xml.find('setname').attrib, {'same_dir': '1'})
        self.assertEqual(xml.findtext('setname'), 'GX4000_LLAPI12_Experimental')
        self.assertEqual(data.replace(b'_20261205</rbf>', b'</rbf>'), gx.LAUNCHER_TEMPLATE)
        for action in ('name', 'hash', 'source', 'date'):
            changed, source, date = deepcopy(entry), {gx.LAUNCHER_SOURCE: gx.LAUNCHER_TEMPLATE}, '20261205'
            if action == 'name': changed['rbf']['menu_name'] = 'another.rbf'
            if action == 'hash': changed['launcher']['sha256'] = '0' * 64
            if action == 'source': source[gx.LAUNCHER_SOURCE] += b'\n'
            if action == 'date': date = '../20261205'
            with self.subTest(action=action), self.assertRaises(ValueError): gx.additional_payloads(changed, source, date)

    def test_five_timing_categories_and_four_corners_are_required(self):
        self.assertEqual(gx.evidence.TIMING_CATEGORIES, {'setup', 'hold', 'recovery', 'removal', 'minimum pulse width'})
        self.assertEqual(len(gx.evidence.EXPECTED_CORNERS), 4)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'timing.rpt'
            for multicorner in (False, True):
                good = timing_fixture(multicorner); path.write_text(good)
                self.assertTrue(gx.evidence.timing_evidence(path, 0, multicorner)['accepted'])
                for category in gx.evidence.TIMING_CATEGORIES:
                    row = 'Worst-case ' + category + ' slack is 0.100'
                    for replacement in ('omitted category', row.replace('0.100', '-0.001')):
                        path.write_text(good.replace(row, replacement))
                        self.assertFalse(gx.evidence.timing_evidence(path, 0, multicorner)['accepted'])
            good = timing_fixture(True)
            for corner in gx.evidence.EXPECTED_CORNERS:
                path.write_text(good.replace(corner, 'unreviewed corner'))
                self.assertFalse(gx.evidence.timing_evidence(path, 0, True)['accepted'])
            for invalid in ('-0.001', 'nan', 'inf'):
                path.write_text(good.replace('; 0.000 ;', '; ' + invalid + ' ;', 1))
                self.assertFalse(gx.evidence.timing_evidence(path, 0, True)['accepted'])

    def test_all_original_artifacts_and_two_ancestry_receipts_are_required(self):
        self.assertEqual(installer.artifact_kinds(gx.CONFIG), ('build', 'functional', 'upstream', 'native'))
        roles = installer.evidence_roles(gx.CONFIG)
        self.assertEqual(set(gx.ANCESTRY_ROLES), {'upstream_ancestry_api', 'previous_candidate_ancestry_api'})
        for role in gx.ANCESTRY_ROLES: self.assertIn(role, roles)
        self.assertIn('five_category_timing_passed', gx.CONFIG['extra_acceptance_gates'])
        self.assertIn('multicorner_timing_passed', gx.CONFIG['extra_acceptance_gates'])

    def test_five_mirrors_are_pinned_to_the_reviewed_latest_source(self):
        expected = {
            'llapi/build_helpers/evidence.py': '9a3d2c3ee4560130fa1aac3cf348595ae375f43c365f8d114cf7cc3cdd7de7ef',
            'llapi/build_helpers/functional.py': '0249154ac37de7023c4b26d48633567ec50f9e2f458b4ca96eb3512fa2d20d90',
            'llapi/build_helpers/latest_upstream.py': 'b3f9722eac1439b49547cd8ae40cc58cec81b0f78d4857ba88578b8a5e40e718',
            'llapi/build_helpers/native.py': '430d2ea6cf58fc1b83cbb9f030c91173614e1eed4cf8ae2a47cfecca1436ba42',
            'llapi/build_helpers/quartus_runner.py': 'c4d22f784abe6cb19c93f3907d97d96d1f0137a0293280b18a196d773c1eb57e',
        }
        self.assertEqual(set(gx.CONFIG['mirrors']), set(expected))
        installer.verify_mirrors(gx.CONFIG, expected)
        for name in expected:
            changed = dict(expected); changed[name] = '0' * 64
            with self.subTest(name=name), self.assertRaises(ValueError): installer.verify_mirrors(gx.CONFIG, changed)


if __name__ == '__main__':
    unittest.main()
