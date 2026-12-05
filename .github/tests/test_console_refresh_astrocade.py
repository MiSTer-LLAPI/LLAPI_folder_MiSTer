"""Astrocade recipe checks, including negative provenance and source-binding cases."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import console_refresh_astrocade as astrocade

CONFIG = installer.VALIDATORS['Astrocade']
ENTRY = {
    'repository': CONFIG['repository'], 'upstream_repository': CONFIG['upstream_repository'],
    'source_commit': astrocade.SOURCE_COMMIT,
    'upstream_commit': astrocade.latest_upstream.UPSTREAM_SHA,
    'legacy_llapi_commit': None,
    'llapi_reference_commit': astrocade.latest_upstream.LLAPI_REFERENCE_SHA,
    'run_id': '47446201549', 'run_attempt': '1',
    'files': {'run_api': 'run.json', 'jobs_api': 'jobs.json'},
}


def functional_fixture():
    hashes = {name: installer.sha256(('fixture ' + name).encode())
              for name in astrocade.FUNCTIONAL_SOURCES}
    hashes['llapi/rtl/llapi_protocol.sv'] = installer.LLAPI12_DRIVER_SHA256
    hashes['llapi/rtl/llapi_controller_port.sv'] = installer.ADAPTER_SHA256
    receipt = {
        'accepted_for_functional_review': True,
        'driver_version': '1.2', 'upstream_reference': ENTRY['upstream_commit'],
        'llapi_reference': ENTRY['llapi_reference_commit'],
        'llapi_default_on': True, 'osd_banner': 'LLAPI 1.2 - Default On',
        'tests': [{'case': case, 'passed': True} for case in sorted(CONFIG['functional_cases'])],
        'sources_sha256': hashes, 'publication': 'not_performed',
        **{key: False for key in ('quartus_compiled', 'rbf_generated', 'timing_accepted',
                                 'physical_cdc_verified', 'hardware_tested', 'stable_accepted')},
    }
    return receipt, dict(hashes)


def binding_fixture():
    receipt, hashes = functional_fixture()
    original = installer.encode_json(receipt)
    before = {'accepted': True}
    source = {'Astrocade.qsf': (
        b'set_global_assignment -name LAST_QUARTUS_VERSION "17.0.2 Lite Edition"\r\n'
        b'set_global_assignment -name SEED 2\r\n'), 'rtl/llapi_cdc.sdc': b'# synthetic SDC\n'}
    settings = {name: installer.sha256(data) for name, data in source.items()}
    reports = {'functional/VALIDATION.json': original,
               'UPSTREAM-BEFORE-PULL.json': installer.encode_json(before)}
    reports.update({phase + '-settings/' + name: data
                    for phase in ('original', 'compiled') for name, data in source.items()})
    build = {
        'functional_passed': True,
        'functional_evidence': {
            'accepted': True, 'mismatched_sources': [], 'receipt_sha256': installer.sha256(original),
            'archived_as': 'functional/VALIDATION.json', 'passed_cases': 12,
            'verified_source_files': 105, 'required_cases': sorted(CONFIG['functional_cases']),
        },
        'cdc_scoped_net_bounds': astrocade.CDC_BOUNDS,
        'llapi_default_on': True, 'osd_banner': 'LLAPI 1.2 - Default On',
        'llapi_reference_commit': ENTRY['llapi_reference_commit'],
        'reviewed_qsf_change': astrocade.QSF_CHANGE, 'placement_seed': 2,
        'original_settings_sha256': settings, 'compiled_settings_sha256': settings,
        'upstream_before_image_pull': before,
    }
    return build, reports, {'VALIDATION.json': original}, source


class AstrocadeContractChecks(unittest.TestCase):
    def test_exact_reviewed_recipe_and_explicit_absent_legacy_parent(self):
        astrocade.verify_identity(ENTRY)
        for field in ('source_commit', 'upstream_commit', 'legacy_llapi_commit', 'llapi_reference_commit'):
            changed = dict(ENTRY, **{field: '0' * 40})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'reviewed recipe'):
                astrocade.verify_identity(changed)
        missing = dict(ENTRY); del missing['legacy_llapi_commit']
        with self.assertRaises(ValueError):
            astrocade.verify_identity(missing)

    def test_exact_functional_contract_has_twelve_cases_and_105_inputs(self):
        receipt, hashes = functional_fixture()
        self.assertEqual(len(receipt['tests']), 12)
        self.assertEqual(len(hashes), 105)
        installer.verify_functional(CONFIG, ENTRY, {'VALIDATION.json': installer.encode_json(receipt)}, hashes)
        for action in ('default_off', 'banner', 'reference', 'missing_case', 'duplicate_case',
                       'failed_case', 'missing_source', 'changed_source', 'physical_claim'):
            bad = deepcopy(receipt)
            if action == 'default_off': bad['llapi_default_on'] = False
            if action == 'banner': bad['osd_banner'] = 'LLAPI disabled'
            if action == 'reference': bad['llapi_reference'] = '0' * 40
            if action == 'missing_case': bad['tests'].pop()
            if action == 'duplicate_case': bad['tests'][0] = bad['tests'][1]
            if action == 'failed_case': bad['tests'][0]['passed'] = False
            if action == 'missing_source': bad['sources_sha256'].pop('sys/ascal.vhd')
            if action == 'changed_source': bad['sources_sha256']['sys/ascal.vhd'] = '0' * 64
            if action == 'physical_claim': bad['hardware_tested'] = True
            with self.subTest(action=action), self.assertRaises(ValueError):
                installer.verify_functional(CONFIG, ENTRY, {'VALIDATION.json': installer.encode_json(bad)}, hashes)

    def test_settings_seed_and_original_functional_bytes_are_bound(self):
        build, reports, functional, source = binding_fixture()
        astrocade.verify_build_binding(build, reports, functional, source)
        for action in ('seed', 'raw20', 'functional_bytes', 'functional_hash', 'source_count',
                       'before_pull', 'compiled_sdc', 'settings_inventory', 'default_off'):
            b, r = deepcopy(build), dict(reports)
            if action == 'seed': b['placement_seed'] = 1
            if action == 'raw20': b['cdc_scoped_net_bounds']['mailbox_data_bits'] = 20
            if action == 'functional_bytes': r['functional/VALIDATION.json'] += b'\n'
            if action == 'functional_hash': b['functional_evidence']['receipt_sha256'] = '0' * 64
            if action == 'source_count': b['functional_evidence']['verified_source_files'] = 104
            if action == 'before_pull': r['UPSTREAM-BEFORE-PULL.json'] = b'{}'
            if action == 'compiled_sdc': r['compiled-settings/rtl/llapi_cdc.sdc'] += b'# changed\n'
            if action == 'settings_inventory': b['compiled_settings_sha256'].pop('rtl/llapi_cdc.sdc')
            if action == 'default_off': b['llapi_default_on'] = False
            with self.subTest(action=action), self.assertRaises(ValueError):
                astrocade.verify_build_binding(b, r, functional, source)

    def test_upstream_receipt_keeps_reference_separate_from_legacy(self):
        latest = {
            'accepted': True, 'observed_upstream_commit': ENTRY['upstream_commit'],
            'reviewed_upstream_commit': ENTRY['upstream_commit'],
            'reviewed_llapi_reference_commit': ENTRY['llapi_reference_commit'],
            'upstream_repository': ENTRY['upstream_repository'], 'ref': 'refs/heads/master',
        }
        installer.verify_latest_upstream(ENTRY, latest, CONFIG)
        changed = dict(latest); del changed['reviewed_llapi_reference_commit']
        changed['reviewed_legacy_commit'] = ENTRY['llapi_reference_commit']
        with self.assertRaises(ValueError):
            installer.verify_latest_upstream(ENTRY, changed, CONFIG)

    def test_single_job_checks_required_step_order_and_attempt(self):
        names = (*astrocade.PREREQUISITE_STEPS, astrocade.COMPILE_STEP)
        run = {'id': int(ENTRY['run_id']), 'run_attempt': 1, 'head_sha': ENTRY['source_commit'],
               'status': 'completed', 'conclusion': 'success',
               'repository': {'full_name': ENTRY['repository']}}
        job = {'name': 'validate-and-compile', 'run_id': int(ENTRY['run_id']), 'run_attempt': 1,
               'head_sha': ENTRY['source_commit'], 'status': 'completed', 'conclusion': 'success',
               'steps': [{'name': name, 'number': n, 'status': 'completed', 'conclusion': 'success'}
                         for n, name in enumerate(names, 3)]}
        def verify(candidate):
            installer.verify_jobs(ENTRY, {'run.json': installer.encode_json(run),
                                         'jobs.json': installer.encode_json({'jobs': [candidate]})}, CONFIG)
        verify(job)
        for action in ('failed', 'missing', 'duplicate', 'late', 'attempt'):
            changed = deepcopy(job)
            if action == 'failed': changed['steps'][1]['conclusion'] = 'failure'
            if action == 'missing': changed['steps'].pop(1)
            if action == 'duplicate': changed['steps'].append(changed['steps'][1])
            if action == 'late': changed['steps'][1]['number'] = 90
            if action == 'attempt': changed['run_attempt'] = 2
            with self.subTest(action=action), self.assertRaises(ValueError): verify(changed)

    def test_extra_upstream_artifact_is_mandatory_only_for_new_contract(self):
        self.assertEqual(installer.artifact_kinds(CONFIG), ('build', 'functional', 'upstream'))
        self.assertIn('upstream_archive', installer.evidence_roles(CONFIG))
        self.assertEqual(installer.evidence_roles(installer.VALIDATORS['SMS']), installer.ROLES)
        self.assertEqual(installer.artifact_kinds(installer.VALIDATORS['ColecoVision']), ('build', 'functional'))

    def test_mirrors_are_pinned_to_reviewed_recipe_bytes(self):
        expected = {
            'llapi/build_helpers/evidence.py': '547adb54f563a328444b5fa101ecd174bd833d8a7ac1c8b7aec2e7b369dacc17',
            'llapi/build_helpers/functional.py': 'b32d5370e9bc2c94dc0b1210379a598e0e54a4d2b34b701c91a7fbaea60b4ac8',
            'llapi/build_helpers/latest_upstream.py': '63bc472e60a0800a8197cf4dbb872181d3787051e309222b1ba2f6549179a3f3',
            'llapi/build_helpers/quartus_runner.py': 'e5f02e26aa24d91ebc4716f038df45231271ebe76fdd72109a39dd674e52b824',
        }
        installer.verify_mirrors(CONFIG, expected)
        changed = dict(expected); changed['llapi/build_helpers/evidence.py'] = '0' * 64
        with self.assertRaises(ValueError): installer.verify_mirrors(CONFIG, changed)


if __name__ == '__main__':
    unittest.main()
