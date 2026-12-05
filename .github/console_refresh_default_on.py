"""Shared checks for the two explicitly reviewed default-on console recipes."""
from pathlib import PurePosixPath

from controller_profiles_experimental import LLAPI12_DRIVER_SHA256, json_bytes, require, sha256

ADAPTER_SHA256 = 'c049811ae75104598d4872e109aef84447cbd41024aec600795968194fb48e75'
OSD_BANNER = 'LLAPI 1.2 - Default On'
SETTINGS_SUFFIXES = {'.qsf', '.qpf', '.qip', '.sdc', '.tcl', '.qdf'}
PHYSICAL_FLAGS = ('quartus_compiled', 'rbf_generated', 'timing_accepted',
                  'physical_cdc_verified', 'hardware_tested', 'stable_accepted')


def verify_single_job(entry, run, jobs, prerequisites, compile_step, label):
    require(len(jobs) == 1 and jobs[0].get('name') == 'validate-and-compile',
            label + ': missing/ambiguous validation-and-compilation job')
    job = jobs[0]
    require(job.get('status') == 'completed' and job.get('conclusion') in ('success', 'failure') and
            job.get('conclusion') == run.get('conclusion') and
            str(job.get('run_id')) == entry['run_id'] and
            str(job.get('run_attempt')) == entry['run_attempt'] and
            job.get('head_sha') == entry['source_commit'], label + ': job identity/state mismatch')
    selected = []
    for name in (*prerequisites, compile_step):
        matching = [step for step in job.get('steps', []) if step.get('name') == name]
        require(len(matching) == 1, label + ': missing/ambiguous required step: ' + name)
        step = matching[0]
        allowed = ('success', 'failure') if name == compile_step else ('success',)
        require(step.get('status') == 'completed' and step.get('conclusion') in allowed and
                type(step.get('number')) is int and step['number'] > 0,
                label + ': prerequisite/compile step failed or has invalid order: ' + name)
        selected.append(step)
    numbers = [step['number'] for step in selected]
    require(numbers == sorted(set(numbers)), label + ': prerequisites do not precede compilation')
    require(selected[-1]['conclusion'] == job['conclusion'],
            label + ': job failed outside the measured compiler step')


def verify_functional_receipt(files, hashes, cases, sources, provenance, label):
    require('VALIDATION.json' in files, label + ': missing original functional receipt')
    result = json_bytes(files['VALIDATION.json'])
    tests = result.get('tests')
    require(result.get('accepted_for_functional_review') is True and not result.get('failure') and
            isinstance(tests, list) and len(tests) == len(cases) and
            all(isinstance(test, dict) and test.get('passed') is True for test in tests) and
            {test.get('case') for test in tests} == cases,
            label + ': incomplete, duplicated or failed functional cases')
    require(all(key in result and (result[key] is expected if expected is None or type(expected) is bool
                                  else result[key] == expected)
                for key, expected in provenance.items()),
            label + ': functional provenance/default-on contract mismatch')
    tested = result.get('sources_sha256')
    require(isinstance(tested, dict) and set(tested) == sources and
            tested.get('llapi/rtl/llapi_protocol.sv') == LLAPI12_DRIVER_SHA256 and
            tested.get('llapi/rtl/llapi_controller_port.sv') == ADAPTER_SHA256 and
            all(hashes.get(path) == digest for path, digest in tested.items()),
            label + ': functional source inventory differs from the exact compiled inputs')
    require(all(result.get(key) is False for key in PHYSICAL_FLAGS) and
            result.get('publication') == 'not_performed',
            label + ': functional receipt unexpectedly claims build/physical acceptance')


def verify_functional_binding(build, reports, functional_files, cases, sources, label):
    require(build.get('functional_passed') is True, label + ': current-source functional gate failed')
    original = functional_files['VALIDATION.json']
    metadata = build.get('functional_evidence', {})
    require(reports.get('functional/VALIDATION.json') == original and
            metadata.get('accepted') is True and metadata.get('mismatched_sources') == [] and
            metadata.get('receipt_sha256') == sha256(original) and
            metadata.get('archived_as') == 'functional/VALIDATION.json' and
            metadata.get('passed_cases') == len(cases) and
            metadata.get('verified_source_files') == len(sources) and
            metadata.get('required_cases') == sorted(cases),
            label + ': build functional evidence differs from the original functional artifact')


def verify_settings_and_upstream(build, reports, source, label):
    expected = {name: sha256(data) for name, data in source.items()
                if PurePosixPath(name).suffix in SETTINGS_SUFFIXES}
    for phase in ('original', 'compiled'):
        require(build.get(phase + '_settings_sha256') == expected,
                label + ': settings inventory differs from the reviewed source')
        require(all(reports.get(phase + '-settings/' + name) == source[name] for name in expected),
                label + ': settings bytes changed before/during compilation')
    before = json_bytes(reports['UPSTREAM-BEFORE-PULL.json'])
    require(before == build.get('upstream_before_image_pull') and before.get('accepted') is True,
            label + ': before-pull upstream receipt is missing or changed')
    return before
