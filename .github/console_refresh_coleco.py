"""Explicit distribution contract for the reviewed ColecoVision upstream recipe."""
from controller_profiles_experimental import (
    LLAPI12_DRIVER_SHA256, json_bytes, require, sha256,
)
from console_refresh_coleco_helpers import evidence, functional, latest_upstream, quartus_runner

ADAPTER_SHA256 = 'c049811ae75104598d4872e109aef84447cbd41024aec600795968194fb48e75'
FUNCTIONAL_SOURCES = frozenset(functional.FIXED_SOURCES) | {
    'llapi/tests/extract_native_routes.py', 'llapi/tests/llapi_test_peer.sv',
    'llapi/tests/run_tests.py', 'llapi/tests/tb_keyboard.sv',
    'llapi/tests/tb_llapi12_port.sv', 'llapi/tests/tb_native_status.sv',
    'llapi/tests/tb_profiles.sv', 'llapi/tests/tb_serial_bridge.sv',
    'llapi/tests/tb_snapshot_cdc.sv', 'llapi/tests/test_cdc_constraints.tcl',
    'llapi/tests/test_guide_menu.py',
}
PROVENANCE_KEYS = ('schema_version', 'upstream_repository', 'upstream_branch',
                   'upstream_commit', 'driver_version', 'llapi_parent_commit')
OUTCOME_KEYS = ('functional_passed', 'functional_evidence', 'upstream_before_image_pull',
                'reviewed_source_candidate', 'reviewed_qsf_change', 'cdc_scoped_net_bounds')
PREREQUISITE_STEPS = (
    'Verify build evidence rejection gates',
    'Verify manual profiles, native inputs and serial CDC',
    'Require the latest official upstream before preparing the compiler',
)
COMPILE_STEP = 'Compile Coleco and retain original and multicorner evidence'
CDC_BOUNDS = {'mailbox_data_bits': 48, 'ports': 2, 'expected_bounds': 102, 'bound_ns': 8.0}
QSF_CHANGE = ('Only LAST_QUARTUS_VERSION: 17.0.2 Standard Edition to '
              '17.0.2 Lite Edition; all other native bytes preserved')
CONFIG = {
    'repository': 'MiSTer-LLAPI/ColecoVision_MiSTer', 'revision': 'ColecoVision',
    'upstream_repository': latest_upstream.UPSTREAM_REPOSITORY, 'variant': 'normal',
    'validator': 'coleco-build-v1', 'menu_prefix': 'ColecoVision_Upstream_LLAPI12',
    'source_gitlinks': {}, 'functional_cases': frozenset(functional.REQUIRED_CASES),
    'provenance_keys': PROVENANCE_KEYS, 'extra_outcome_keys': OUTCOME_KEYS,
    'extra_acceptance_gates': ('functional_passed',),
    'evidence': evidence, 'quartus_runner': quartus_runner,
    'mirrors': {
        'llapi/build_helpers/evidence.py': evidence,
        'llapi/build_helpers/quartus_runner.py': quartus_runner,
        'llapi/build_helpers/functional.py': functional,
        'llapi/build_helpers/latest_upstream.py': latest_upstream,
    },
}


def verify_identity(entry):
    require(entry['upstream_commit'] == latest_upstream.UPSTREAM_SHA and
            entry['legacy_llapi_commit'] == latest_upstream.LEGACY_SHA,
            'Coleco upstream/legacy differs from the reviewed recipe')


def verify_jobs(entry, run, jobs):
    require(len(jobs) == 1 and jobs[0].get('name') == 'validate-and-compile',
            'missing/ambiguous Coleco validation-and-compilation job')
    job = jobs[0]
    require(job.get('status') == 'completed' and job.get('conclusion') in ('success', 'failure') and
            job.get('conclusion') == run.get('conclusion') and
            str(job.get('run_id')) == entry['run_id'] and
            str(job.get('run_attempt')) == entry['run_attempt'] and
            job.get('head_sha') == entry['source_commit'], 'Coleco job identity/state mismatch')
    selected = []
    for name in (*PREREQUISITE_STEPS, COMPILE_STEP):
        matching = [step for step in job.get('steps', []) if step.get('name') == name]
        require(len(matching) == 1, 'missing/ambiguous Coleco step: ' + name)
        step = matching[0]
        allowed = ('success', 'failure') if name == COMPILE_STEP else ('success',)
        require(step.get('status') == 'completed' and step.get('conclusion') in allowed,
                'Coleco prerequisite/compile step did not complete correctly: ' + name)
        require(type(step.get('number')) is int and step['number'] > 0,
                'Coleco step order is missing or invalid')
        selected.append(step)
    numbers = [step['number'] for step in selected]
    require(numbers == sorted(set(numbers)), 'Coleco prerequisite steps do not precede compilation')
    require(selected[-1]['conclusion'] == job['conclusion'],
            'Coleco job failed outside the measured compiler step')


def verify_functional(entry, files, hashes):
    require('VALIDATION.json' in files, 'missing original Coleco functional validation')
    result = json_bytes(files['VALIDATION.json'])
    tests = result.get('tests')
    require(result.get('accepted_for_functional_review') is True and not result.get('failure') and
            isinstance(tests, list) and len(tests) == len(functional.REQUIRED_CASES) and
            all(isinstance(test, dict) and test.get('passed') is True for test in tests) and
            {test.get('case') for test in tests} == functional.REQUIRED_CASES,
            'Coleco functional validation must contain exactly the thirteen successful cases')
    require(result.get('driver_version') == '1.2' and
            result.get('upstream_reference') == entry['upstream_commit'] == latest_upstream.UPSTREAM_SHA and
            result.get('llapi_parent') == entry['legacy_llapi_commit'] == latest_upstream.LEGACY_SHA,
            'Coleco functional source contract mismatch')
    tested = result.get('sources_sha256')
    require(isinstance(tested, dict) and set(tested) == FUNCTIONAL_SOURCES and
            tested.get('llapi/rtl/llapi_protocol.sv') == LLAPI12_DRIVER_SHA256 and
            tested.get('llapi/rtl/llapi_controller_port.sv') == ADAPTER_SHA256 and
            all(hashes.get(path) == digest for path, digest in tested.items()),
            'Coleco functional validation must bind the exact thirty-five current source hashes')
    require(all(result.get(key) is False for key in (
        'quartus_compiled', 'rbf_generated', 'timing_accepted', 'physical_cdc_verified',
        'hardware_tested', 'stable_accepted')) and result.get('publication') == 'not_performed',
        'Coleco functional receipt unexpectedly claims build/physical acceptance')


def verify_build_binding(build, reports, functional_files, source):
    require(build.get('functional_passed') is True,
            'Coleco current-source functional gate did not pass')
    require(build.get('cdc_scoped_net_bounds') == CDC_BOUNDS,
            'Coleco mailbox/net bounds differ from the reviewed raw48/102 contract')
    metadata = build.get('functional_evidence', {})
    original = functional_files['VALIDATION.json']
    require(reports.get('functional/VALIDATION.json') == original and
            metadata.get('accepted') is True and metadata.get('mismatched_sources') == [] and
            metadata.get('receipt_sha256') == sha256(original) and
            metadata.get('archived_as') == 'functional/VALIDATION.json' and
            metadata.get('passed_cases') == len(functional.REQUIRED_CASES) and
            metadata.get('verified_source_files') == len(FUNCTIONAL_SOURCES) and
            metadata.get('required_cases') == sorted(functional.REQUIRED_CASES),
            'Coleco build functional receipt differs from the original functional artifact')
    require(build.get('reviewed_source_candidate') == '4f95d7d00577f43ae6ff36de42c57f735cff897b' and
            build.get('reviewed_qsf_change') == QSF_CHANGE,
            'Coleco explicit source/QSF build contract changed')
    qsf = source['ColecoVision.qsf']
    require(qsf.count(b'LAST_QUARTUS_VERSION "17.0.2 Lite Edition"') == 1 and
            reports.get('original-settings/ColecoVision.qsf') == qsf and
            reports.get('compiled-settings/ColecoVision.qsf') == qsf,
            'Coleco QSF edition/settings changed before or during compilation')
    before = json_bytes(reports['UPSTREAM-BEFORE-PULL.json'])
    require(before == build.get('upstream_before_image_pull') and before.get('accepted') is True,
            'Coleco before-pull upstream receipt is absent or changed')
    return before
