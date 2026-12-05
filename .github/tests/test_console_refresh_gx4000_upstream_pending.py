"""Pinned GX4000 refresh checks; synthetic fixtures cannot publish a package."""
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
SYNTHETIC_PUBLICATION_IDENTITY = {
    'source_commit': 'f' * 40, 'source_tree': gx.REVIEWED_SOURCE_TREE,
    'run_id': '12345', 'run_attempt': '1', 'workflow_id': 67890, 'job_id': 123456,
}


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
    upstream['Amstrad.qsf'] = (b'LAST_QUARTUS_VERSION "17.0.2 Standard Edition"\r\n'
                               b'set_global_assignment -name SEED 1\r\n')
    upstream['rtl/amstrad_video_color.sv'] = b'// synthetic native colour\n' + gx.native.COLOR_ORIGINAL_LUMA + b'\n'
    upstream['sys/ascal.vhd'] = b'-- synthetic native scaler\n' + gx.native.ASCAL_ORIGINAL_GUARD + b'\n'
    source = dict(upstream)
    source['rtl/amstrad_video_color.sv'] = gx.native.reviewed_color_source(upstream['rtl/amstrad_video_color.sv'])
    source['sys/ascal.vhd'] = gx.native.reviewed_ascal_source(upstream['sys/ascal.vhd'])
    top = native_top.replace(b"assign USER_OUT = '1;", b"assign USER_OUT = llapi_selected ? llapi_user_out : 7'h7f;")
    top = top.replace(b'.joystick_0(joy1_usb)', b'.joystick_0(joy1_host)').replace(b'.joystick_1(joy2_usb)', b'.joystick_1(joy2_host)')
    top = top.replace(b'.status_menumask(status_menumask)', b'.status_menumask(native_status_menumask)')
    for block in ('banner', 'menu', 'declarations', 'bridge'):
        top += ('// LLAPI12 BEGIN ' + block + '\n// synthetic addition\n// LLAPI12 END ' + block + '\n').encode()
    source['Amstrad.sv'] = top
    source['Amstrad.qsf'] = (upstream['Amstrad.qsf'].replace(b'Standard Edition', b'Lite Edition')
                             .replace(b'SEED 1\r\n', b'SEED 2\r\n'))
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
        'placement_seed': 2, 'placement_retry': deepcopy(gx.PLACEMENT_RETRY),
        'logic_timing_candidate': deepcopy(gx.native.LOGIC_TIMING_CANDIDATE),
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
            'archived_as': 'functional/VALIDATION.json', 'passed_cases': 13,
            'verified_source_files': len(gx.FUNCTIONAL_SOURCES), 'required_cases': sorted(gx.functional.REQUIRED_CASES)},
        'cdc_scoped_net_bounds': deepcopy(gx.CDC_BOUNDS), 'default_on': True, 'osd_banner': gx.OSD_BANNER,
        'controller_profile_selection': 'manual', 'guide_identity_changes_profile': False,
        'native_controller_button_order_verified': False,
        'fork_compatibility': 'incomplete upstream; this controller port does not resolve it',
        'reviewed_source_candidate': 'new GX4000 port on selected experimental fork', 'reviewed_qsf_change': gx.QSF_CHANGE,
        'placement_seed': 2, 'placement_retry_from_seed': 1,
        'placement_retry_diagnostic_run_id': gx.PLACEMENT_RETRY['diagnostic_native_pr_run_id'],
        'logic_timing_candidate': deepcopy(gx.native.LOGIC_TIMING_CANDIDATE),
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


class GX4000UpstreamContractChecks(unittest.TestCase):
    def test_reviewed_registration_keeps_an_incomplete_handoff_disabled(self):
        self.assertEqual(gx.REVIEWED_PUBLICATIONS, {gx.SOURCE_COMMIT: gx.PUBLICATION_IDENTITY})
        self.assertIs(installer.VALIDATORS['GX4000'], gx.CONFIG)
        self.assertIs(installer.SPECIAL_VALIDATORS[gx.CONFIG['validator']], gx)
        directory = Path(__file__).resolve().parents[1]
        handoff = json.loads((directory / 'console_refresh_inputs_GX4000.upstream.pending.json').read_text())
        given = handoff['cores']['GX4000']
        self.assertIs(given['ready_for_experimental_handoff'], False)
        for field in ('source_commit', 'run_id', 'run_attempt', 'workflow_id', 'job_id'):
            self.assertEqual(given['published_' + field], gx.OBSERVED_PUBLICATION_IDENTITY[field])
        self.assertEqual(given['failed_parent_publication'], gx.FAILED_PARENT_PUBLICATION_IDENTITY)
        self.assertEqual(given['prepared_local_source_commit'], gx.REVIEWED_LOCAL_SOURCE_COMMIT)
        self.assertEqual(given['reviewed_source_tree'], gx.REVIEWED_SOURCE_TREE)
        self.assertEqual(given['logic_timing_candidate'], gx.native.LOGIC_TIMING_CANDIDATE)
        self.assertEqual(given['published_python_executable'], '/usr/bin/python3')
        self.assertIs(given['current_latest'], False)
        self.assertEqual(given['current_upstream_head'], 'c35123770dce84742f628c3f91260860098c8e2d')
        self.assertEqual(given['previous_seed2_native_pr'], {
            'source_commit': 'bf4de1c222c1254f6faaf8394dd958cb0f3b7ed5',
            'run_id': '47506917049', 'conclusion': 'success', 'validates_this_source': False,
        })
        for field in ('original_artifacts_audited', 'quartus_compiled', 'rbf_generated', 'timing_accepted'):
            self.assertIs(given[field], True)
        for field in ('physical_cdc_verified', 'hardware_tested', 'stable_accepted'):
            self.assertIs(given[field], False)
        self.assertNotIn('rbf', given)
        self.assertEqual({role: given[role + '_artifact_id'] for role in installer.artifact_kinds(gx.CONFIG)},
                         {'build': 15934476794, 'functional': 15934726343,
                          'upstream': 15934746496, 'native': 15934461736})
        packages = json.loads((directory / 'console_refresh_packages.json').read_text())['packages']
        self.assertEqual([item for item in packages if 'GX4000' in item['archive']], [{
            'archive': 'LLAPI12-Console-Refresh-GX4000-Experimental-20261205.zip',
            'sha256': 'aef176024bf86e4dd72858aeb7356370a3d464990201dc50a85e22e465081a37',
        }])
        with self.assertRaisesRegex(ValueError, 'handoff is pending'): packager.make_package(handoff)
        for source in (None, gx.REVIEWED_LOCAL_SOURCE_COMMIT, gx.PREVIOUS_CANDIDATE_COMMIT,
                       '4f227679cda0b27670e0531387d144200280d723',
                       gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_commit']):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'pending or unreviewed'):
                gx.verify_identity(dict(ENTRY, source_commit=source))

        entry = dict(ENTRY, source_commit=gx.SOURCE_COMMIT, source_tree=gx.REVIEWED_SOURCE_TREE,
                     run_id='47522102254', run_attempt='1')
        gx.verify_identity(entry)
        for field in ('source_tree', 'upstream_commit', 'legacy_llapi_commit', 'run_id', 'run_attempt'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                gx.verify_identity(dict(entry, **{field: 'unreviewed'}))

    def test_observed_merge_ancestry_rejects_the_failed_parent_and_pr_binary(self):
        data = json.loads((Path(__file__).parent / 'fixtures/gx4000_seed2_ancestry.json').read_text())
        self.assertEqual(data['source_commit'], gx.OBSERVED_PUBLICATION_IDENTITY['source_commit'])
        self.assertEqual(data['source_tree'], gx.REVIEWED_SOURCE_TREE)
        self.assertNotEqual(data['source_tree'], gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_tree'])
        self.assertEqual(data['source_parents'], [gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_commit'],
                                                '4f227679cda0b27670e0531387d144200280d723'])
        self.assertEqual(set(data['comparisons']), set(gx.ANCESTRY_ROLES))
        for role, ancestor in gx.ANCESTRY_ROLES.items():
            comparison = data['comparisons'][role]
            gx.verify_ancestor_compare(comparison, ancestor, data['source_commit'], data['source_tree'])
            with self.assertRaisesRegex(ValueError, 'exact reviewed source/tree'):
                gx.verify_ancestor_compare(comparison, ancestor, data['source_commit'], gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_tree'])
            for action in ('truncated', 'video_pr_head', 'failed_parent', 'wrong_tree', 'missing_chain'):
                changed = deepcopy(comparison)
                if action == 'truncated': changed['commits'].pop(0)
                if action == 'video_pr_head': changed['commits'][-1]['sha'] = '4f227679cda0b27670e0531387d144200280d723'
                if action == 'failed_parent':
                    changed['commits'][-1]['sha'] = gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_commit']
                    changed['commits'][-1]['commit']['tree']['sha'] = gx.FAILED_PARENT_PUBLICATION_IDENTITY['source_tree']
                if action == 'wrong_tree': changed['commits'][-1]['commit']['tree']['sha'] = '222455596e4f29af7c4eb9e1826b28ba6c75512b'
                if action == 'missing_chain': changed['commits'][-1]['parents'] = []
                with self.subTest(role=role, action=action), self.assertRaises(ValueError):
                    gx.verify_ancestor_compare(changed, ancestor, data['source_commit'], data['source_tree'])
        self.assertEqual(gx.REVIEWED_PUBLICATIONS, {gx.SOURCE_COMMIT: gx.PUBLICATION_IDENTITY})

    def test_future_publication_requires_completed_dedicated_push_and_matching_job(self):
        # A temporary synthetic acceptance table tests rejection gates only.
        # These job/step results are not observations from the real compiler run.
        observed = SYNTHETIC_PUBLICATION_IDENTITY
        entry = dict(ENTRY, **{key: observed[key] for key in ('source_commit', 'source_tree', 'run_id', 'run_attempt')})
        pin = {key: observed[key] for key in gx.PUBLICATION_FIELDS if key != 'python_executable'}
        pin['python_executable'] = PYTHON_FIXTURE
        run = {'id': int(entry['run_id']), 'run_attempt': 1, 'event': 'push', 'head_branch': gx.SOURCE_BRANCH,
               'path': gx.WORKFLOW_PATH, 'workflow_id': observed['workflow_id'],
               'head_commit': {'tree_id': gx.REVIEWED_SOURCE_TREE}, 'head_sha': entry['source_commit'],
               'status': 'completed', 'conclusion': 'success'}
        jobs = [{'id': observed['job_id'], 'name': 'validate-and-compile', 'status': 'completed',
                 'conclusion': 'success', 'run_id': int(entry['run_id']), 'run_attempt': 1,
                 'head_sha': entry['source_commit'],
                 'steps': [{'name': name, 'number': index, 'status': 'completed', 'conclusion': 'success'}
                           for index, name in enumerate((*gx.PREREQUISITE_STEPS, gx.COMPILE_STEP), 1)]}]
        with mock.patch.dict(gx.REVIEWED_PUBLICATIONS, {entry['source_commit']: pin}, clear=True):
            gx.verify_jobs(entry, run, jobs)
            for action in ('manual_dispatch', 'pull_request', 'head', 'tree', 'branch', 'workflow',
                           'attempt', 'job', 'in_progress', 'cancelled', 'failed', 'native_step',
                           'compile_step', 'step_order'):
                r, j = deepcopy(run), deepcopy(jobs)
                if action == 'manual_dispatch': r['event'] = 'workflow_dispatch'
                if action == 'pull_request': r['event'] = 'pull_request'
                if action == 'head': r['head_sha'] = 'bf4de1c222c1254f6faaf8394dd958cb0f3b7ed5'
                if action == 'tree': r['head_commit']['tree_id'] = '0' * 40
                if action == 'branch': r['head_branch'] = 'feature/llapi12-merge-ready-20261205'
                if action == 'workflow': r['workflow_id'] += 1
                if action == 'attempt': j[0]['run_attempt'] += 1
                if action == 'job': j[0]['id'] += 1
                if action == 'in_progress': j[0]['status'] = 'in_progress'
                if action == 'cancelled': j[0]['conclusion'] = 'cancelled'
                if action == 'failed': r['conclusion'] = j[0]['conclusion'] = 'failure'
                if action == 'native_step': j[0]['steps'][-2]['conclusion'] = 'failure'
                if action == 'compile_step': j[0]['steps'][-1]['conclusion'] = 'failure'
                if action == 'step_order': j[0]['steps'][-1]['number'] = 1
                with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_jobs(entry, r, j)
        self.assertEqual(gx.REVIEWED_PUBLICATIONS, {gx.SOURCE_COMMIT: gx.PUBLICATION_IDENTITY})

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
        self.assertEqual(len(gx.functional.REQUIRED_CASES), 13)
        self.assertEqual(len(gx.FUNCTIONAL_SOURCES), 50)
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

    def test_video_timing_proofs_and_their_exact_sources_are_mandatory(self):
        receipt, hashes = functional_fixture()
        cases = {'video_luma_equivalence', 'ascal_vcounter_equivalence'}
        sources = {
            'rtl/amstrad_video_color.sv', 'rtl/color_mix.sv', 'sys/ascal.vhd',
            'llapi/build_helpers/native.py', 'llapi/tests/check_ascal_vcounter.py',
            'llapi/tests/check_video_luma.py', 'llapi/tests/tb_video_luma_equivalence.sv',
        }
        self.assertTrue(cases <= gx.functional.REQUIRED_CASES)
        self.assertTrue(sources <= gx.FUNCTIONAL_SOURCES)
        for case in sorted(cases):
            for action in ('missing', 'failed'):
                bad = deepcopy(receipt)
                if action == 'missing': bad['tests'] = [test for test in bad['tests'] if test['case'] != case]
                if action == 'failed':
                    next(test for test in bad['tests'] if test['case'] == case)['passed'] = False
                with self.subTest(case=case, action=action), self.assertRaises(ValueError):
                    gx.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(bad)}, hashes)
        for path in sorted(sources):
            bad = deepcopy(receipt); bad['sources_sha256'].pop(path)
            with self.subTest(path=path), self.assertRaises(ValueError):
                gx.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(bad)}, hashes)

    def test_native_receipt_binds_eight_benches_plus_llapi_and_all_original_logs(self):
        receipt, files, hashes = native_fixture()
        self.assertIn('sim/plus run/classic_rom_loader_tests', gx.native.REQUIRED_BENCHES)
        self.assertEqual(gx.native.REQUIRED_BENCHES, {
            'sim video-color-test', 'sim video-output-test', 'sim video-presentation-test',
            'sim ssm-dt-trace-test', 'sim b18-save-admission-test',
            'sim/plus run/rom_loader_route_tests', 'sim/plus run/rom_presence_tests',
            'sim/plus run/classic_rom_loader_tests', 'llapi/tests functional-test',
        })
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

    def test_native_source_only_allows_the_reviewed_top_qsf_and_video_transformations(self):
        source, natives, integration = source_fixture()
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            gx.verify_reviewed_source(source)
            for path in ('Amstrad.sdc', 'sys/sys_top.sdc', 'rtl/plus/plus_load_model.v', 'Amstrad.qsf',
                         'scripts/ci/install-verilator.sh', '.github/workflows/build.yml',
                         'llapi/tests/extract_native_routes.py', 'llapi/build_candidate.py',
                         'rtl/amstrad_video_color.sv', 'rtl/color_mix.sv', 'sys/ascal.vhd'):
                bad = dict(source); bad[path] += b'changed'
                with self.subTest(path=path), self.assertRaises(ValueError): gx.verify_reviewed_source(bad)
            bad = dict(source); bad['Amstrad.sv'] += b'new native state\n'
            with mock.patch.dict(gx.INTEGRATION_SHA256, {'Amstrad.sv': installer.sha256(bad['Amstrad.sv'])}):
                with self.assertRaisesRegex(ValueError, 'native top'): gx.verify_reviewed_source(bad)

    def test_native_video_guard_rejects_reverted_extra_or_modified_logic(self):
        source, natives, integration = source_fixture()
        substitutions = (
            ('rtl/amstrad_video_color.sv', gx.native.reviewed_color_luma(), gx.native.COLOR_ORIGINAL_LUMA),
            ('sys/ascal.vhd', gx.native.ASCAL_REVIEWED_GUARD, gx.native.ASCAL_ORIGINAL_GUARD),
        )
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            for path, reviewed, original in substitutions:
                for action in ('reverted', 'extra', 'duplicated', 'changed'):
                    bad = dict(source)
                    if action == 'reverted': bad[path] = bad[path].replace(reviewed, original)
                    if action == 'extra': bad[path] += b'new native state\n'
                    if action == 'duplicated': bad[path] += reviewed
                    if action == 'changed':
                        replacement = reviewed.replace(b"16'd1003", b"16'd1004") if path.endswith('.sv') else reviewed.replace(b'-1', b'-2')
                        self.assertNotEqual(reviewed, replacement)
                        bad[path] = bad[path].replace(reviewed, replacement)
                    # Check the transformation itself, independently of the
                    # separate reviewed-byte pin exercised above.
                    with mock.patch.dict(gx.INTEGRATION_SHA256, {path: installer.sha256(bad[path])}):
                        with self.subTest(path=path, action=action), self.assertRaisesRegex(ValueError, 'exact reviewed equivalent substitution'):
                            gx.verify_reviewed_source(bad)

    def test_video_timing_provenance_requires_the_exact_failed_parent_and_scope(self):
        build, reports, functional_files, source, natives, integration = binding_fixture()
        mutations = {
            'parent_source_commit': '0' * 40, 'parent_source_tree': '0' * 40,
            'parent_run_id': '47506917049', 'parent_timing_accepted': True,
            'placement_seed': True, 'parent_native_setup_slack_ns': 0.1,
            'clocks_sdc_latency_and_priorities_changed': True,
            'automatic_seed_sweep': True, 'result': 'timing_passed',
        }
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            for key, value in list(mutations.items()) + [('unexpected', True), ('missing', None)]:
                bad, altered_build = dict(source), deepcopy(build)
                manifest = json.loads(bad['llapi/UPSTREAM.json'])
                if key == 'missing':
                    manifest.pop('logic_timing_candidate')
                    altered_build.pop('logic_timing_candidate')
                else:
                    manifest['logic_timing_candidate'][key] = value
                    altered_build['logic_timing_candidate'][key] = value
                bad['llapi/UPSTREAM.json'] = installer.encode_json(manifest)
                with mock.patch.dict(gx.INTEGRATION_SHA256, {'llapi/UPSTREAM.json': installer.sha256(bad['llapi/UPSTREAM.json'])}):
                    with self.subTest(key=key, evidence='source'), self.assertRaisesRegex(ValueError, 'exact reviewed video timing candidate'):
                        gx.verify_reviewed_source(bad)
                with self.subTest(key=key, evidence='build'), self.assertRaisesRegex(ValueError, 'exact reviewed video timing candidate'):
                    gx.verify_build_binding(altered_build, reports, functional_files, source)

    def test_seed2_source_guard_rejects_other_seeds_extra_options_and_newlines(self):
        source, natives, integration = source_fixture()
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            gx.verify_reviewed_source(source)
            for action in ('seed0', 'seed1', 'seed3', 'seed42', 'missing', 'duplicate', 'effort', 'newlines'):
                bad = dict(source)
                if action.startswith('seed'):
                    bad['Amstrad.qsf'] = bad['Amstrad.qsf'].replace(b'SEED 2\r\n', ('SEED ' + action[4:] + '\r\n').encode())
                if action == 'missing': bad['Amstrad.qsf'] = bad['Amstrad.qsf'].replace(b'set_global_assignment -name SEED 2\r\n', b'')
                if action == 'duplicate': bad['Amstrad.qsf'] += b'set_global_assignment -name SEED 2\r\n'
                if action == 'effort': bad['Amstrad.qsf'] += b'set_global_assignment -name FITTER_EFFORT STANDARD FIT\r\n'
                if action == 'newlines': bad['Amstrad.qsf'] = bad['Amstrad.qsf'].replace(b'\r\n', b'\n')
                with self.subTest(action=action), self.assertRaises(ValueError): gx.verify_reviewed_source(bad)
            for action in ('seed', 'retry_seed', 'diagnostic_run', 'diagnostic_passed', 'build_id_override'):
                bad = dict(source); manifest = json.loads(bad['llapi/UPSTREAM.json'])
                if action == 'seed': manifest['placement_seed'] = 1
                if action == 'retry_seed': manifest['placement_retry']['from_seed'] = 0
                if action == 'diagnostic_run': manifest['placement_retry']['diagnostic_native_pr_run_id'] = '0'
                if action == 'diagnostic_passed': manifest['placement_retry']['diagnostic_timing_accepted'] = True
                if action == 'build_id_override': manifest['placement_retry']['generated_build_id'] = 'overridden'
                bad['llapi/UPSTREAM.json'] = installer.encode_json(manifest)
                with mock.patch.dict(gx.INTEGRATION_SHA256, {'llapi/UPSTREAM.json': installer.sha256(bad['llapi/UPSTREAM.json'])}):
                    with self.subTest(action=action), self.assertRaisesRegex(ValueError, 'seed-2 retry provenance'):
                        gx.verify_reviewed_source(bad)

    def test_build_rejects_stale_receipts_physical_claims_and_failed_timing(self):
        build, reports, functional, source, natives, integration = binding_fixture()
        with mock.patch.dict(gx.UPSTREAM_NATIVE_SHA256, natives, clear=True), mock.patch.dict(gx.INTEGRATION_SHA256, integration, clear=True):
            self.assertEqual(gx.verify_build_binding(build, reports, functional, source), latest_fixture())
            for action in ('functional_copy', 'source_count', 'before_pull', 'compiled_sdc', 'default_off', 'buttons_verified',
                           'native_failed', 'native_timing', 'corner_timing', 'combined_timing', 'launcher_model',
                           'seed', 'bool_seed', 'retry_seed', 'diagnostic_run'):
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
                if action == 'seed': b['placement_seed'] = 1
                if action == 'bool_seed': b['placement_seed'] = True
                if action == 'retry_seed': b['placement_retry_from_seed'] = 2
                if action == 'diagnostic_run': b['placement_retry_diagnostic_run_id'] = '47506917049'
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
            'llapi/build_helpers/functional.py': 'a6506285e570e5817b42b1a2bb752e7139b7eda6275dfe080ea39fd94e8a5f91',
            'llapi/build_helpers/latest_upstream.py': 'b3f9722eac1439b49547cd8ae40cc58cec81b0f78d4857ba88578b8a5e40e718',
            'llapi/build_helpers/native.py': '0f5de8bea03d80f6d78a2b83c4ced13f2c852e51ab8ba9b77fdc03361a44b959',
            'llapi/build_helpers/quartus_runner.py': 'c4d22f784abe6cb19c93f3907d97d96d1f0137a0293280b18a196d773c1eb57e',
        }
        self.assertEqual(set(gx.CONFIG['mirrors']), set(expected))
        installer.verify_mirrors(gx.CONFIG, expected)
        for name in expected:
            changed = dict(expected); changed[name] = '0' * 64
            with self.subTest(name=name), self.assertRaises(ValueError): installer.verify_mirrors(gx.CONFIG, changed)


if __name__ == '__main__':
    unittest.main()
