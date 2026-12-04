"""Focused Coleco contract regressions; no compiler or real RBF is synthesized."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import console_refresh_coleco as coleco

CONFIG = installer.VALIDATORS['ColecoVision']
ENTRY = {
    'repository': 'MiSTer-LLAPI/ColecoVision_MiSTer',
    'upstream_repository': 'MiSTer-devel/ColecoVision_MiSTer',
    'upstream_commit': 'af4d36f3440a2b77f75944ad931f8f58622d12a6',
    'legacy_llapi_commit': '01d9247c974dafd3d560962f8fb463d86b16430d',
    'source_commit': '1525e35196f2dfbcb25159abe736af930f2d9dd1',
    'run_id': '47428811699', 'run_attempt': '1',
    'files': {'run_api': 'run.json', 'jobs_api': 'jobs.json'},
}


def functional_fixture():
    hashes = {name: installer.sha256(('synthetic ' + name).encode()) for name in coleco.FUNCTIONAL_SOURCES}
    hashes['llapi/rtl/llapi_protocol.sv'] = installer.LLAPI12_DRIVER_SHA256
    hashes['llapi/rtl/llapi_controller_port.sv'] = installer.ADAPTER_SHA256
    data = {
        'accepted_for_functional_review': True, 'upstream_reference': ENTRY['upstream_commit'],
        'llapi_parent': ENTRY['legacy_llapi_commit'], 'driver_version': '1.2',
        'tests': [{'case': case, 'passed': True} for case in sorted(CONFIG['functional_cases'])],
        'sources_sha256': dict(hashes), 'publication': 'not_performed',
        **{name: False for name in ('quartus_compiled', 'rbf_generated', 'timing_accepted',
                                    'physical_cdc_verified', 'hardware_tested', 'stable_accepted')},
    }
    return data, hashes


def job_fixture(conclusion='success'):
    run = {'id': int(ENTRY['run_id']), 'head_sha': ENTRY['source_commit'], 'run_attempt': 1,
           'status': 'completed', 'conclusion': conclusion,
           'repository': {'full_name': ENTRY['repository']}}
    steps = [{'name': name, 'number': number, 'status': 'completed', 'conclusion': 'success'}
             for number, name in enumerate(coleco.PREREQUISITE_STEPS, 4)]
    steps.append({'name': coleco.COMPILE_STEP, 'number': 7, 'status': 'completed', 'conclusion': conclusion})
    job = {'name': 'validate-and-compile', 'run_id': int(ENTRY['run_id']), 'run_attempt': 1,
           'head_sha': ENTRY['source_commit'], 'status': 'completed',
           'conclusion': conclusion, 'steps': steps}
    return run, {'jobs': [job]}


def encode_job_files(run, jobs):
    return {'run.json': installer.encode_json(run), 'jobs.json': installer.encode_json(jobs)}


def binding_fixture():
    functional, hashes = functional_fixture()
    original = installer.encode_json(functional)
    before = {'accepted': True}
    qsf = b'# synthetic fixture\r\nset_global_assignment -name LAST_QUARTUS_VERSION "17.0.2 Lite Edition"\r\n'
    build = {
        'functional_passed': True, 'cdc_scoped_net_bounds': dict(coleco.CDC_BOUNDS),
        'functional_evidence': {
            'accepted': True, 'receipt_sha256': installer.sha256(original),
            'mismatched_sources': [], 'archived_as': 'functional/VALIDATION.json',
            'required_cases': sorted(CONFIG['functional_cases']), 'passed_cases': 13,
            'verified_source_files': 35,
        },
        'reviewed_source_candidate': '4f95d7d00577f43ae6ff36de42c57f735cff897b',
        'reviewed_qsf_change': coleco.QSF_CHANGE, 'upstream_before_image_pull': before,
    }
    reports = {'functional/VALIDATION.json': original,
               'UPSTREAM-BEFORE-PULL.json': installer.encode_json(before),
               'original-settings/ColecoVision.qsf': qsf,
               'compiled-settings/ColecoVision.qsf': qsf}
    return build, reports, {'VALIDATION.json': original}, {'ColecoVision.qsf': qsf}


class ColecoContractChecks(unittest.TestCase):
    def test_reviewed_mirrors_have_exact_recipe_hashes(self):
        expected = {
            'llapi/build_helpers/evidence.py': 'f91c44bdb9f807211484c0ffa4f0df550f5567d4b90961369dfeb2eddbf7a82e',
            'llapi/build_helpers/quartus_runner.py': 'c4d22f784abe6cb19c93f3907d97d96d1f0137a0293280b18a196d773c1eb57e',
            'llapi/build_helpers/functional.py': '815056a3facde977ae340c45e4e1fb9fe13c9bd43cc3240c01c9ee7002cea680',
            'llapi/build_helpers/latest_upstream.py': '4128f6a9c8a0a0c165df9c5328180895ec4da7d7c41b8af0a6ab02127bc31bf8',
        }
        installer.verify_mirrors(CONFIG, expected)
        for path in expected:
            bad = dict(expected); bad[path] = '0' * 64
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'reviewed distribution mirror'):
                installer.verify_mirrors(CONFIG, bad)
        bad = dict(expected)
        bad['llapi/build_helpers/evidence.py'] = installer.sha256(Path(installer.evidence.__file__).read_bytes())
        with self.assertRaisesRegex(ValueError, 'reviewed distribution mirror'):
            installer.verify_mirrors(CONFIG, bad)

    def test_complete_coleco_functional_receipt_without_sms_schema(self):
        data, hashes = functional_fixture()
        self.assertEqual(len(data['tests']), 13)
        self.assertEqual(len(hashes), 35)
        self.assertNotIn('scope', data)
        self.assertNotIn('selected_scope_passed', data)
        self.assertNotIn('driver_sha256', data)
        installer.verify_functional(CONFIG, ENTRY, {'VALIDATION.json': installer.encode_json(data)}, hashes)
        with self.assertRaisesRegex(ValueError, 'full functional validation'):
            installer.verify_functional(installer.VALIDATORS['SMS'], ENTRY,
                                        {'VALIDATION.json': installer.encode_json(data)}, hashes)

    def test_missing_duplicate_failed_or_foreign_cases_are_rejected(self):
        good, hashes = functional_fixture()
        changes = []
        data = deepcopy(good); data['tests'].pop(); changes.append(data)
        data = deepcopy(good); data['tests'][0] = data['tests'][1]; changes.append(data)
        data = deepcopy(good); data['tests'][0]['passed'] = False; changes.append(data)
        data = deepcopy(good); data['tests'][0]['case'] = 'sms_decode'; changes.append(data)
        data = deepcopy(good); data['failure'] = 'original fixture failed'; changes.append(data)
        for index, data in enumerate(changes):
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, 'thirteen successful cases'):
                installer.verify_functional(CONFIG, ENTRY, {'VALIDATION.json': installer.encode_json(data)}, hashes)

    def test_exact_source_inventory_and_canonical_hashes_are_required(self):
        good, hashes = functional_fixture()
        for action in ('missing', 'extra', 'changed', 'canonical'):
            data = deepcopy(good); current = dict(hashes)
            if action == 'missing': data['sources_sha256'].pop('rtl/coleco_llapi_bridge.sv')
            if action == 'extra': data['sources_sha256']['unexpected.py'] = '0' * 64
            if action == 'changed': data['sources_sha256']['rtl/coleco_llapi_bridge.sv'] = '0' * 64
            if action == 'canonical':
                data['sources_sha256']['llapi/rtl/llapi_protocol.sv'] = '0' * 64
                current['llapi/rtl/llapi_protocol.sv'] = '0' * 64
            with self.subTest(action=action), self.assertRaisesRegex(ValueError, 'thirty-five current source hashes'):
                installer.verify_functional(CONFIG, ENTRY, {'VALIDATION.json': installer.encode_json(data)}, current)

    def test_single_job_requires_successful_ordered_prerequisites(self):
        for conclusion in ('success', 'failure'):
            run, jobs = job_fixture(conclusion)
            installer.verify_jobs(ENTRY, encode_job_files(run, jobs), CONFIG)
        for action in ('missing', 'duplicate', 'failed', 'skipped', 'late', 'other_attempt', 'extra_job'):
            run, jobs = job_fixture(); job = jobs['jobs'][0]
            if action == 'missing': job['steps'].pop(1)
            if action == 'duplicate': job['steps'].append(deepcopy(job['steps'][1]))
            if action == 'failed': job['steps'][1]['conclusion'] = 'failure'
            if action == 'skipped': job['steps'][1]['conclusion'] = 'skipped'
            if action == 'late': job['steps'][1]['number'] = 8
            if action == 'other_attempt': job['run_attempt'] = 2
            if action == 'extra_job': jobs['jobs'].append(deepcopy(job))
            with self.subTest(action=action), self.assertRaises(ValueError):
                installer.verify_jobs(ENTRY, encode_job_files(run, jobs), CONFIG)

    def test_foreign_provenance_schema_and_changed_manifest_are_rejected(self):
        manifest = {key: key for key in coleco.PROVENANCE_KEYS}
        manifest['other_review_notes'] = 'Bound through the full original manifest hash'
        raw = installer.encode_json(manifest)
        latest = {'manifest_sha256': installer.sha256(raw),
                  'declared_provenance': {key: manifest[key] for key in coleco.PROVENANCE_KEYS}}
        installer.verify_declared_provenance(latest, raw, installer.sha256(raw), CONFIG)
        foreign = deepcopy(latest)
        foreign['declared_provenance'] = {key: manifest.get(key) for key in installer.PROVENANCE_KEYS}
        with self.assertRaisesRegex(ValueError, 'provenance changed'):
            installer.verify_declared_provenance(foreign, raw, installer.sha256(raw), CONFIG)
        changed = installer.encode_json({**manifest, 'other_review_notes': 'different'})
        with self.assertRaisesRegex(ValueError, 'provenance changed'):
            installer.verify_declared_provenance(latest, changed, installer.sha256(changed), CONFIG)

    def test_build_and_functional_artifacts_must_contain_identical_receipt(self):
        build, reports, functional, source = binding_fixture()
        coleco.verify_build_binding(build, reports, functional, source)
        for action in ('bytes', 'hash', 'count', 'mismatch', 'false_gate'):
            candidate, changed = deepcopy(build), dict(reports)
            if action == 'bytes': changed['functional/VALIDATION.json'] += b'\n'
            if action == 'hash': candidate['functional_evidence']['receipt_sha256'] = '0' * 64
            if action == 'count': candidate['functional_evidence']['verified_source_files'] = 34
            if action == 'mismatch': candidate['functional_evidence']['mismatched_sources'] = ['files.qip']
            if action == 'false_gate': candidate['functional_passed'] = False
            with self.subTest(action=action), self.assertRaises(ValueError):
                coleco.verify_build_binding(candidate, changed, functional, source)

    def test_sms_bounds_or_changed_qsf_cannot_enter_coleco_package(self):
        for action in ('raw20', 'bounds46', 'qsf', 'before_pull'):
            build, reports, functional, source = binding_fixture()
            if action == 'raw20': build['cdc_scoped_net_bounds']['mailbox_data_bits'] = 20
            if action == 'bounds46': build['cdc_scoped_net_bounds']['expected_bounds'] = 46
            if action == 'qsf': reports['compiled-settings/ColecoVision.qsf'] += b'\n'
            if action == 'before_pull': reports['UPSTREAM-BEFORE-PULL.json'] = b'{}'
            with self.subTest(action=action), self.assertRaises(ValueError):
                coleco.verify_build_binding(build, reports, functional, source)

    def test_positive_timing_cannot_hide_failed_functional_gate(self):
        build = {key: True for key in ('latest_upstream_passed', 'compiler_version_passed', 'compile_success',
                 'five_category_timing_passed', 'multicorner_timing_passed', 'constraints_passed',
                 'synthesis_driver_verified', 'functional_passed')}
        build['errors'] = []
        self.assertTrue(installer.combined_build_passed(build, CONFIG))
        build['functional_passed'] = False
        self.assertFalse(installer.combined_build_passed(build, CONFIG))
        self.assertTrue(installer.combined_build_passed(build, installer.VALIDATORS['SMS']))
        self.assertTrue(set(coleco.OUTCOME_KEYS).issubset(installer.outcome_keys(CONFIG)))
        self.assertEqual(installer.outcome_keys(installer.VALIDATORS['SMS']), installer.OUTCOME_KEYS)

    def test_selected_parser_requires_coleco_sdc_path(self):
        raw = ('\n; SDC File List ;\n; sys/sys_top.sdc ; OK ; fixture ;\n'
               '; rtl/llapi_cdc.sdc ; OK ; fixture ;\n\n')
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'native.sta.rpt'; path.write_text(raw)
            self.assertTrue(CONFIG['evidence'].constraints_evidence(path, 0)['accepted'])
            self.assertFalse(installer.evidence.constraints_evidence(path, 0)['accepted'])

    def test_unreviewed_coleco_upstream_cannot_use_current_contract(self):
        coleco.verify_identity(ENTRY)
        changed = dict(ENTRY, upstream_commit='0' * 40)
        with self.assertRaisesRegex(ValueError, 'reviewed recipe'):
            coleco.verify_identity(changed)


if __name__ == '__main__':
    unittest.main()
