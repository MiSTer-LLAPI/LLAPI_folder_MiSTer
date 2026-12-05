"""Synthetic Vectrex rejection fixtures; FPGA outcomes require original artifacts."""
from copy import deepcopy
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import console_refresh_vectrex as vectrex
import package_console_refresh as packager

CONFIG = vectrex.CONFIG
# These are synthetic unit identifiers, never original API observations.
SYNTHETIC_SOURCE = '1' * 40
SYNTHETIC_RUN = '12345678901'
SYNTHETIC_JOB = 12345678902
SYNTHETIC_PUBLICATION = {
    'source_tree': vectrex.SOURCE_TREE, 'run_id': SYNTHETIC_RUN, 'run_attempt': '1',
    'workflow_id': vectrex.WORKFLOW_ID, 'job_id': SYNTHETIC_JOB,
}
ENTRY = {
    'repository': CONFIG['repository'], 'upstream_repository': CONFIG['upstream_repository'],
    'source_commit': SYNTHETIC_SOURCE, 'source_tree': vectrex.SOURCE_TREE,
    'upstream_commit': vectrex.latest_upstream.UPSTREAM_SHA, 'legacy_llapi_commit': None,
    'reviewed_source_candidate': vectrex.latest_upstream.REVIEWED_SOURCE_CANDIDATE,
    'run_id': SYNTHETIC_RUN, 'run_attempt': '1',
    'files': {'run_api': 'run.json', 'jobs_api': 'jobs.json'},
}


@contextmanager
def observed_identity_fixture():
    # Keep actual remote pins and publication acceptance out of unit fixtures.
    with mock.patch.multiple(vectrex, SOURCE_COMMIT=SYNTHETIC_SOURCE,
                             RUN_ID=SYNTHETIC_RUN, RUN_ATTEMPT='1', JOB_ID=SYNTHETIC_JOB,
                             PUBLICATION_IDENTITY=SYNTHETIC_PUBLICATION):
        yield


def functional_fixture():
    hashes = {name: installer.sha256(('synthetic fixture ' + name).encode())
              for name in vectrex.FUNCTIONAL_SOURCES}
    hashes['llapi/rtl/llapi_protocol.sv'] = installer.LLAPI12_DRIVER_SHA256
    hashes['llapi/rtl/llapi_controller_port.sv'] = installer.ADAPTER_SHA256
    hashes['llapi/rtl/llapi_snapshot_cdc.sv'] = vectrex.MAILBOX_SHA256
    receipt = {
        'accepted_for_functional_review': True,
        'driver_version': '1.2', 'upstream_reference': ENTRY['upstream_commit'],
        'reviewed_source_candidate': ENTRY['reviewed_source_candidate'], 'llapi_default_on': True,
        'tests': [{'case': case, 'passed': True} for case in sorted(CONFIG['functional_cases'])],
        'sources_sha256': hashes, 'publication': 'not_performed',
        **{key: False for key in ('quartus_compiled', 'rbf_generated', 'timing_accepted',
                                 'physical_cdc_verified', 'hardware_tested', 'stable_accepted')},
    }
    return receipt, dict(hashes)


def native_fixture():
    # Hash overrides are restricted to unit fixtures; the production constants
    # are separately checked below and never written or changed by these tests.
    upstream = {
        'sys/ascal.vhd': b'unchanged native prefix\n' + vectrex.native.ASCAL_ORIGINAL_GUARD +
                        b'\n' + vectrex.native.ASCAL_ORIGINAL_HACC +
                        b'\nIF dif_v>=4*OHRESH THEN\no_hacc_next<=o_hacc_next + 2*o_ihsize;\n' +
                        b'\nunchanged wrap VRR enable clocked pipeline\n',
        'Vectrex.qsf': b'set_global_assignment -name LAST_QUARTUS_VERSION "17.0.2 Lite Edition"\r\n'
                       b'set_global_assignment -name SEED 1\r\n'
                       b'set_global_assignment -name MIN_CORE_JUNCTION_TEMP -40\r\n'
                       b'set_global_assignment -name MAX_CORE_JUNCTION_TEMP 100\r\n',
        'Vectrex.sdc': b'# synthetic native Vectrex SDC\n',
        'sys/sys_top.sdc': b'# synthetic native platform SDC\n',
    }
    source = dict(upstream)
    source['sys/ascal.vhd'] = vectrex.native.reviewed_ascal_source(upstream['sys/ascal.vhd'])
    source['Vectrex.qsf'] = upstream['Vectrex.qsf'].replace(b'SEED 1\r\n', b'SEED 2\r\n')
    return source, {name: installer.sha256(data) for name, data in upstream.items()}


def latest_fixture():
    return {
        'accepted': True, 'observed_upstream_commit': ENTRY['upstream_commit'],
        'reviewed_upstream_commit': ENTRY['upstream_commit'],
        'reviewed_source_candidate': ENTRY['reviewed_source_candidate'],
        'reviewed_candidate_role': vectrex.HISTORICAL_CANDIDATE_ROLE,
        'upstream_repository': ENTRY['upstream_repository'],
        'ref': vectrex.latest_upstream.UPSTREAM_REF,
        'remote': vectrex.latest_upstream.REMOTE_URL, 'returncode': 0,
    }


def binding_fixture():
    receipt, _ = functional_fixture()
    original = installer.encode_json(receipt)
    source, pins = native_fixture()
    source['llapi/UPSTREAM.json'] = installer.encode_json({
        'default_llapi_enabled': True, 'osd_banner': 'LLAPI 1.2 - Default On',
        'placement_retry': dict(vectrex.PLACEMENT_RETRY),
        'logic_timing_candidate': dict(vectrex.native.LOGIC_TIMING_CANDIDATE)})
    source['Vectrex.sv'] = b'"-,LLAPI 1.2 - Default On;"\n'
    settings = {name: installer.sha256(data) for name, data in source.items()
                if Path(name).suffix in ('.qsf', '.sdc')}
    before = latest_fixture()
    reports = {'functional/VALIDATION.json': original,
               'UPSTREAM-BEFORE-PULL.json': installer.encode_json(before)}
    reports.update({phase + '-settings/' + name: source[name]
                    for phase in ('original', 'compiled') for name in settings})
    build = {
        'functional_passed': True,
        'functional_evidence': {
            'accepted': True, 'mismatched_sources': [], 'receipt_sha256': installer.sha256(original),
            'archived_as': 'functional/VALIDATION.json', 'passed_cases': 12,
            'verified_source_files': 47, 'required_cases': sorted(CONFIG['functional_cases']),
        },
        'cdc_scoped_net_bounds': deepcopy(vectrex.CDC_BOUNDS),
        'mailbox_sha256': vectrex.MAILBOX_SHA256, 'llapi_default_on': True,
        'reviewed_source_candidate': ENTRY['reviewed_source_candidate'],
        'reviewed_candidate_role': vectrex.HISTORICAL_CANDIDATE_ROLE,
        'reviewed_qsf_change': vectrex.QSF_CHANGE, 'placement_seed': 2,
        'reviewed_native_change': vectrex.NATIVE_CHANGE,
        'native_change_equivalence': vectrex.NATIVE_EQUIVALENCE,
        'compile_success': True, 'five_category_timing_passed': True,
        'multicorner_timing_passed': True, 'compile_and_timing_passed': True,
        'original_settings_sha256': settings, 'compiled_settings_sha256': settings,
        'upstream_before_image_pull': before,
    }
    return build, reports, {'VALIDATION.json': original}, source, pins


def jobs_fixture():
    run = {
        'id': int(ENTRY['run_id']), 'run_attempt': 1, 'head_sha': ENTRY['source_commit'],
        'status': 'completed', 'conclusion': 'success', 'repository': {'full_name': ENTRY['repository']},
        'event': 'push', 'head_branch': vectrex.SOURCE_BRANCH, 'path': vectrex.WORKFLOW_PATH,
        'workflow_id': vectrex.WORKFLOW_ID, 'head_commit': {'tree_id': vectrex.SOURCE_TREE},
    }
    names = (*vectrex.PREREQUISITE_STEPS, vectrex.COMPILE_STEP)
    job = {
        'id': SYNTHETIC_JOB, 'name': 'validate-and-compile', 'run_id': int(ENTRY['run_id']),
        'run_attempt': 1, 'head_sha': ENTRY['source_commit'], 'status': 'completed', 'conclusion': 'success',
        'steps': [{'name': name, 'number': n, 'status': 'completed', 'conclusion': 'success'}
                  for n, name in enumerate(names, 4)],
    }
    return run, job


def timing_fixture(multicorner):
    text = ''.join('Info (332146): Worst-case ' + category + ' slack is 0.100\n'
                   for category in sorted(vectrex.evidence.TIMING_CATEGORIES))
    if multicorner:
        for corner in sorted(vectrex.evidence.EXPECTED_CORNERS):
            for category in sorted(vectrex.evidence.TIMING_CATEGORIES):
                text += ('\n; ' + corner + ' ' + category.title() + ' Summary ;\n'
                         '; Clock ; Slack ; End Point TNS ;\n'
                         '; synthetic_clock ; 0.100 ; 0.000 ;\n\n')
    return text


class VectrexContractChecks(unittest.TestCase):
    def test_reviewed_registration_does_not_complete_an_empty_handoff(self):
        self.assertIs(installer.VALIDATORS['Vectrex'], CONFIG)
        self.assertIs(installer.SPECIAL_VALIDATORS[CONFIG['validator']], vectrex)
        self.assertEqual(vectrex.REVIEWED_PUBLICATIONS,
                         {vectrex.SOURCE_COMMIT: vectrex.PUBLICATION_IDENTITY})
        handoff = installer.json_bytes((Path(__file__).resolve().parents[1] /
                                       'console_refresh_inputs_Vectrex.pending.json').read_bytes())
        given = handoff['cores']['Vectrex']
        self.assertIs(given['ready_for_experimental_handoff'], False)
        self.assertNotIn('rbf', given)
        self.assertEqual({key: given[key] for key in ('build_artifact_id', 'functional_artifact_id',
                                                    'upstream_artifact_id')},
                         {'build_artifact_id': 15926344186, 'functional_artifact_id': 15926926800,
                          'upstream_artifact_id': 15926812169})
        with self.assertRaisesRegex(ValueError, 'handoff is pending'):
            packager.make_package(handoff)
        self.assertNotIn('GX4000', installer.VALIDATORS)

    def test_exact_source_tree_run_and_absent_legacy_parent_are_required(self):
        with observed_identity_fixture():
            vectrex.verify_identity(ENTRY)
            for field in ('source_commit', 'source_tree', 'upstream_commit', 'legacy_llapi_commit',
                          'reviewed_source_candidate', 'run_id', 'run_attempt'):
                changed = dict(ENTRY, **{field: '0' * 40})
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'reviewed recipe'):
                    vectrex.verify_identity(changed)
            missing = dict(ENTRY); del missing['legacy_llapi_commit']
            with self.assertRaises(ValueError):
                vectrex.verify_identity(missing)
        with mock.patch.multiple(vectrex, SOURCE_COMMIT=None, RUN_ID=None, RUN_ATTEMPT=None, JOB_ID=None):
            with self.assertRaisesRegex(ValueError, 'observed remote source/run identity is pending'):
                vectrex.verify_identity(dict(ENTRY, source_commit=None, run_id=None, run_attempt=None))

    def test_functional_contract_requires_twelve_cases_and_47_source_hashes(self):
        receipt, hashes = functional_fixture()
        self.assertEqual(len(CONFIG['functional_cases']), 12)
        self.assertEqual(len(vectrex.FUNCTIONAL_SOURCES), 47)
        self.assertIn('ascal_vcounter_equivalence', CONFIG['functional_cases'])
        self.assertIn('ascal_hacc_equivalence', CONFIG['functional_cases'])
        vectrex.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(receipt)}, hashes)
        for action in ('default_off', 'reference', 'missing_case', 'duplicate_case', 'failed_case',
                       'missing_scaler', 'missing_equivalence', 'missing_hacc_proof', 'old_eleven_cases',
                       'extra_source', 'changed_source',
                       'physical_claim', 'timing_claim', 'mailbox'):
            bad, declared = deepcopy(receipt), dict(hashes)
            if action == 'default_off': bad['llapi_default_on'] = False
            if action == 'reference': bad['reviewed_source_candidate'] = ENTRY['source_commit']
            if action == 'missing_case': bad['tests'].pop()
            if action == 'duplicate_case': bad['tests'][0] = bad['tests'][1]
            if action == 'failed_case': bad['tests'][0]['passed'] = False
            if action == 'missing_scaler': bad['sources_sha256'].pop('sys/ascal.vhd')
            if action == 'missing_equivalence': bad['sources_sha256'].pop('llapi/tests/check_ascal_vcounter.py')
            if action == 'missing_hacc_proof': bad['sources_sha256'].pop('llapi/tests/check_ascal_hacc.py')
            if action == 'old_eleven_cases': bad['tests'] = [test for test in bad['tests'] if test['case'] != 'ascal_hacc_equivalence']
            if action == 'extra_source': bad['sources_sha256']['unexpected.sv'] = '0' * 64
            if action == 'changed_source': bad['sources_sha256']['Vectrex.sv'] = '0' * 64
            if action == 'physical_claim': bad['physical_cdc_verified'] = True
            if action == 'timing_claim': bad['timing_accepted'] = True
            if action == 'mailbox':
                bad['sources_sha256']['llapi/rtl/llapi_snapshot_cdc.sv'] = '0' * 64
                declared['llapi/rtl/llapi_snapshot_cdc.sv'] = '0' * 64
            with self.subTest(action=action), self.assertRaises(ValueError):
                vectrex.verify_functional(ENTRY, {'VALIDATION.json': installer.encode_json(bad)}, declared)

    def test_native_scaler_accepts_only_the_two_exact_equivalent_substitutions(self):
        source, pins = native_fixture()
        with mock.patch.dict(vectrex.UPSTREAM_NATIVE_SHA256, pins, clear=True):
            vectrex.verify_native_source(source)
            for action in ('old_guard', 'off_by_one', 'extra_bytes', 'duplicate_guard', 'clocked_state',
                           'old_hacc', 'wrong_hacc_mod', 'wrong_hacc_sign', 'duplicate_hacc', 'changed_then'):
                bad = dict(source)
                if action == 'old_guard': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(
                    vectrex.native.ASCAL_REVIEWED_GUARD, vectrex.native.ASCAL_ORIGINAL_GUARD)
                if action == 'off_by_one': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(b'o_vtotal-1', b'o_vtotal-2')
                if action == 'extra_bytes': bad['sys/ascal.vhd'] += b'\n'
                if action == 'duplicate_guard': bad['sys/ascal.vhd'] += vectrex.native.ASCAL_REVIEWED_GUARD
                if action == 'clocked_state': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(b'VRR', b'VRR_modified')
                if action == 'old_hacc': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(
                    vectrex.native.ASCAL_REVIEWED_HACC, vectrex.native.ASCAL_ORIGINAL_HACC)
                if action == 'wrong_hacc_mod': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(b'MOD (4*OHRESH)', b'MOD (8*OHRESH)')
                if action == 'wrong_hacc_sign': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(b'- 2*o_hsize', b'+ 2*o_hsize')
                if action == 'duplicate_hacc': bad['sys/ascal.vhd'] += vectrex.native.ASCAL_REVIEWED_HACC
                if action == 'changed_then': bad['sys/ascal.vhd'] = bad['sys/ascal.vhd'].replace(
                    b'o_hacc_next<=o_hacc_next + 2*o_ihsize;', b'o_hacc_next<=(o_hacc_next + 2*o_ihsize) MOD (4*OHRESH);')
                with self.subTest(action=action), self.assertRaisesRegex(ValueError, 'scaler'):
                    vectrex.verify_native_source(bad)

    def test_seed_retry_cannot_change_native_edition_temperature_line_endings_or_sdc(self):
        source, pins = native_fixture()
        with mock.patch.dict(vectrex.UPSTREAM_NATIVE_SHA256, pins, clear=True):
            for action in ('seed1', 'seed3', 'seed4', 'edition', 'temperature', 'line_endings', 'extra_qsf', 'core_sdc', 'platform_sdc'):
                bad = dict(source)
                if action == 'seed1': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'SEED 2', b'SEED 1')
                if action == 'seed3': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'SEED 2', b'SEED 3')
                if action == 'seed4': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'SEED 2', b'SEED 4')
                if action == 'edition': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'Lite Edition', b'Standard Edition')
                if action == 'temperature': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'TEMP -40', b'TEMP 0')
                if action == 'line_endings': bad['Vectrex.qsf'] = bad['Vectrex.qsf'].replace(b'\r\n', b'\n')
                if action == 'extra_qsf': bad['Vectrex.qsf'] += b'# extra setting\r\n'
                if action == 'core_sdc': bad['Vectrex.sdc'] += b'set_false_path -from *\n'
                if action == 'platform_sdc': bad['sys/sys_top.sdc'] += b'set_multicycle_path 2 -from *\n'
                with self.subTest(action=action), self.assertRaises(ValueError):
                    vectrex.verify_native_source(bad)

    def test_build_binds_receipt_settings_native_claims_and_positive_timing_flags(self):
        build, reports, functional, source, pins = binding_fixture()
        with mock.patch.dict(vectrex.UPSTREAM_NATIVE_SHA256, pins, clear=True):
            self.assertEqual(vectrex.verify_build_binding(build, reports, functional, source), latest_fixture())
            for action in ('seed', 'seed3', 'seed4', 'seed_float', 'raw20', 'native_claim', 'equivalence_claim', 'functional_bytes',
                           'functional_hash', 'source_count', 'before_pull', 'compiled_sdc',
                           'settings_inventory', 'default_off', 'banner', 'native_timing', 'corner_timing',
                           'manifest_seed', 'manifest_previous_seed', 'manifest_previous_source',
                           'manifest_previous_tree', 'manifest_previous_run', 'manifest_sweep',
                           'manifest_count', 'manifest_outcome', 'logic_seed', 'logic_parent_source',
                           'logic_parent_tree', 'logic_parent_run', 'logic_clock_change', 'logic_polyphase', 'logic_sweep'):
                b, r, s = deepcopy(build), dict(reports), dict(source)
                if action == 'seed': b['placement_seed'] = 1
                if action == 'seed3': b['placement_seed'] = 3
                if action == 'seed4': b['placement_seed'] = 4
                if action == 'seed_float': b['placement_seed'] = 2.0
                if action == 'raw20': b['cdc_scoped_net_bounds']['mailbox_data_bits'] = 20
                if action == 'native_claim': b['reviewed_native_change'] = 'no native changes'
                if action == 'equivalence_claim': b['native_change_equivalence'] = 'sampled input values only'
                if action == 'functional_bytes': r['functional/VALIDATION.json'] += b'\n'
                if action == 'functional_hash': b['functional_evidence']['receipt_sha256'] = '0' * 64
                if action == 'source_count': b['functional_evidence']['verified_source_files'] = 46
                if action == 'before_pull': r['UPSTREAM-BEFORE-PULL.json'] = b'{}'
                if action == 'compiled_sdc': r['compiled-settings/Vectrex.sdc'] += b'# changed\n'
                if action == 'settings_inventory': b['compiled_settings_sha256'].pop('Vectrex.sdc')
                if action == 'default_off': b['llapi_default_on'] = False
                if action == 'banner': s['Vectrex.sv'] = b'"-,LLAPI disabled;"\n'
                if action == 'native_timing': b['five_category_timing_passed'] = False
                if action == 'corner_timing': b['multicorner_timing_passed'] = False
                manifest_mutations = {
                    'manifest_seed': ('seed', 2), 'manifest_previous_seed': ('previous_seed', 1),
                    'manifest_previous_source': ('previous_source_commit', SYNTHETIC_SOURCE),
                    'manifest_previous_tree': ('previous_source_tree', vectrex.SOURCE_TREE),
                    'manifest_previous_run': ('previous_run_id', int(SYNTHETIC_RUN)),
                    'manifest_sweep': ('automatic_seed_sweep', True),
                    'manifest_count': ('bounded_retry_count', 2),
                    'manifest_outcome': ('result', 'passed'),
                }
                if action in manifest_mutations:
                    manifest = installer.json_bytes(s['llapi/UPSTREAM.json'])
                    key, value = manifest_mutations[action]
                    manifest['placement_retry'][key] = value
                    s['llapi/UPSTREAM.json'] = installer.encode_json(manifest)
                logic_mutations = {
                    'logic_seed': ('placement_seed', 3),
                    'logic_parent_source': ('parent_source_commit', SYNTHETIC_SOURCE),
                    'logic_parent_tree': ('parent_source_tree', vectrex.SOURCE_TREE),
                    'logic_parent_run': ('parent_run_id', int(SYNTHETIC_RUN)),
                    'logic_clock_change': ('clocks_sdc_latency_and_priorities_changed', True),
                    'logic_polyphase': ('polyphase_and_framebuffer_changed', True),
                    'logic_sweep': ('automatic_seed_sweep', True),
                }
                if action in logic_mutations:
                    manifest = installer.json_bytes(s['llapi/UPSTREAM.json'])
                    key, value = logic_mutations[action]
                    manifest['logic_timing_candidate'][key] = value
                    s['llapi/UPSTREAM.json'] = installer.encode_json(manifest)
                with self.subTest(action=action), self.assertRaises(ValueError):
                    vectrex.verify_build_binding(b, r, functional, s)

    def test_original_actions_workflow_branch_run_job_and_gate_order_are_required(self):
        run, job = jobs_fixture()
        def verify(r, j):
            # Synthetic successful fixtures exercise predicates only; actual
            # remote observations and the approval table remain unchanged.
            with observed_identity_fixture(), \
                 mock.patch.dict(installer.SPECIAL_VALIDATORS, {CONFIG['validator']: vectrex}), \
                 mock.patch.dict(vectrex.REVIEWED_PUBLICATIONS,
                                 {SYNTHETIC_SOURCE: dict(SYNTHETIC_PUBLICATION)}):
                installer.verify_jobs(ENTRY, {'run.json': installer.encode_json(r),
                                             'jobs.json': installer.encode_json({'jobs': [j]})}, CONFIG)
        verify(run, job)
        for action in ('run_pending', 'source', 'tree', 'event', 'branch', 'workflow_path', 'workflow_id',
                       'job_id', 'attempt', 'failed_gate', 'missing_gate', 'duplicate_gate', 'late_gate', 'compile_failed'):
            r, j = deepcopy(run), deepcopy(job)
            if action == 'run_pending': r['status'] = 'in_progress'
            if action == 'source': r['head_sha'] = '0' * 40
            if action == 'tree': r['head_commit']['tree_id'] = '0' * 40
            if action == 'event': r['event'] = 'workflow_dispatch'
            if action == 'branch': r['head_branch'] = 'master'
            if action == 'workflow_path': r['path'] = 'unreviewed.yml'
            if action == 'workflow_id': r['workflow_id'] += 1
            if action == 'job_id': j['id'] += 1
            if action == 'attempt': j['run_attempt'] = 2
            if action == 'failed_gate': j['steps'][1]['conclusion'] = 'failure'
            if action == 'missing_gate': j['steps'].pop(1)
            if action == 'duplicate_gate': j['steps'].append(j['steps'][1])
            if action == 'late_gate': j['steps'][1]['number'] = 90
            if action == 'compile_failed':
                r['conclusion'] = j['conclusion'] = j['steps'][-1]['conclusion'] = 'failure'
            with self.subTest(action=action), self.assertRaises(ValueError):
                verify(r, j)

    def test_completed_identity_alone_cannot_approve_original_artifacts(self):
        run, job = jobs_fixture()
        with observed_identity_fixture(), mock.patch.dict(vectrex.REVIEWED_PUBLICATIONS, {}, clear=True):
            with self.assertRaisesRegex(ValueError, 'original-artifact publication acceptance is pending'):
                vectrex.verify_jobs(ENTRY, run, [job])
            with mock.patch.dict(vectrex.REVIEWED_PUBLICATIONS, {
                    SYNTHETIC_SOURCE: dict(SYNTHETIC_PUBLICATION, run_id='47494118393')}):
                with self.assertRaisesRegex(ValueError, 'original-artifact publication acceptance is pending'):
                    vectrex.verify_jobs(ENTRY, run, [job])

    def test_latest_upstream_reference_is_not_a_legacy_parent(self):
        latest = latest_fixture()
        vectrex.verify_latest_upstream(ENTRY, latest)
        for key in ('observed_upstream_commit', 'reviewed_upstream_commit', 'reviewed_source_candidate',
                    'reviewed_candidate_role', 'upstream_repository', 'ref', 'remote', 'returncode'):
            bad = dict(latest); del bad[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                vectrex.verify_latest_upstream(ENTRY, bad)

    def test_all_five_timing_categories_and_all_four_corners_are_mandatory(self):
        self.assertEqual(vectrex.evidence.TIMING_CATEGORIES,
                         {'setup', 'hold', 'recovery', 'removal', 'minimum pulse width'})
        self.assertEqual(len(vectrex.evidence.EXPECTED_CORNERS), 4)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'synthetic-timing.rpt'
            for multicorner in (False, True):
                good = timing_fixture(multicorner)
                path.write_text(good)
                self.assertTrue(vectrex.evidence.timing_evidence(path, 0, multicorner)['accepted'])
                for category in sorted(vectrex.evidence.TIMING_CATEGORIES):
                    global_row = 'Worst-case ' + category + ' slack is 0.100'
                    for action in ('missing', 'negative'):
                        replacement = 'unreported global category' if action == 'missing' else global_row.replace('0.100', '-0.001')
                        path.write_text(good.replace(global_row, replacement))
                        with self.subTest(multicorner=multicorner, category=category, action=action):
                            self.assertFalse(vectrex.evidence.timing_evidence(path, 0, multicorner)['accepted'])
            good = timing_fixture(True)
            for corner in sorted(vectrex.evidence.EXPECTED_CORNERS):
                path.write_text(good.replace(corner, 'unreviewed corner'))
                with self.subTest(missing_corner=corner):
                    self.assertFalse(vectrex.evidence.timing_evidence(path, 0, True)['accepted'])
            for category in sorted(vectrex.evidence.TIMING_CATEGORIES):
                path.write_text(good.replace(category.title() + ' Summary', 'Unreported Summary'))
                with self.subTest(missing_corner_category=category):
                    self.assertFalse(vectrex.evidence.timing_evidence(path, 0, True)['accepted'])
            for wrong in ('-0.001', 'nan', 'inf'):
                path.write_text(good.replace('; 0.000 ;', '; ' + wrong + ' ;', 1))
                with self.subTest(invalid_corner_tns=wrong):
                    self.assertFalse(vectrex.evidence.timing_evidence(path, 0, True)['accepted'])

    def test_five_mirrors_and_upstream_native_hashes_are_exact_reviewed_bytes(self):
        expected = {
            'llapi/build_helpers/evidence.py': '2e879127835f4eee4a3eee76c276bbdf258aabf2bc0648ec79aad974058feade',
            'llapi/build_helpers/functional.py': '404aca3e5fe09c4a9996eb7a127717017f98d4048ca26b46edf0b23c4feb4f55',
            'llapi/build_helpers/latest_upstream.py': 'eaba2c679498e8da7f29eb2a3be1029d47cdc06080562c5cd5acf645aa67e104',
            'llapi/build_helpers/native.py': '3e1eefa169d40fd4b0eee31207a10563a756b37d4e0cf8ec029434155294b118',
            'llapi/build_helpers/quartus_runner.py': '60ffa8199650682ac27800d6926822fe445663c9a19f6cb7b88c1049f5f493e5',
        }
        self.assertEqual(set(CONFIG['mirrors']), set(expected))
        installer.verify_mirrors(CONFIG, expected)
        for name in expected:
            changed = dict(expected); changed[name] = '0' * 64
            with self.subTest(name=name), self.assertRaises(ValueError):
                installer.verify_mirrors(CONFIG, changed)
        self.assertEqual(vectrex.UPSTREAM_NATIVE_SHA256, {
            'Vectrex.qsf': '76644dfc3e24cee4be204d548300f4e9b67576bb03709a94c7a42d0017cad8c4',
            'Vectrex.sdc': 'effffda5416231dc84275e5a49c3116de85e928fefdb8b5d1b367a9c5160fdf5',
            'sys/sys_top.sdc': '594ce599375fbdc3c050cdecab99d3294e224da674c1f1505b62b24f127ef7bc',
            'sys/ascal.vhd': 'b460748da9c97fdb0efa5949ba55437eb7778112b3d683c39649427ea1a893af',
        })

    def test_build_functional_and_upstream_archives_are_all_required(self):
        self.assertEqual(installer.artifact_kinds(CONFIG), ('build', 'functional', 'upstream'))
        self.assertIn('upstream_archive', installer.evidence_roles(CONFIG))
        self.assertIn('five_category_timing_passed', CONFIG['extra_acceptance_gates'])
        self.assertIn('multicorner_timing_passed', CONFIG['extra_acceptance_gates'])


if __name__ == '__main__':
    unittest.main()
