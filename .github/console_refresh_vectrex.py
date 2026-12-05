"""Inactive Vectrex distribution contract for the single seed-3 retry.

This module is deliberately absent from VALIDATORS and the package catalog.
The source/run identity below was observed in the original APIs. Its complete
original artifacts and timing acceptance are still pending. The empty reviewed
publication table rejects packaging even if a run is later marked successful.
"""
from controller_profiles_experimental import json_bytes, require, sha256
from console_refresh_vectrex_helpers import evidence, functional, latest_upstream, native, quartus_runner
from console_refresh_default_on import (
    OSD_BANNER, verify_functional_binding, verify_functional_receipt,
    verify_settings_and_upstream, verify_single_job,
)

REVIEWED_LOCAL_SOURCE_COMMIT = '92e4f50fd8f36b5ff1f8988aee0a560a28a39891'
SOURCE_COMMIT = '8bfa127fb07f80fa771fc6241d175114c44d41b8'
SOURCE_TREE = '93845304e15355205b941a04fb7419a5a1b72b74'
RUN_ID = '47498487154'
RUN_ATTEMPT = '1'
JOB_ID = 145606910937
WORKFLOW_ID = 441475646
WORKFLOW_PATH = '.github/workflows/llapi-experimental.yml'
SOURCE_BRANCH = 'feature/llapi12-default-on'
HISTORICAL_CANDIDATE_ROLE = 'Historical local source review, not an ancestry requirement'
PUBLICATION_IDENTITY = {
    'source_tree': SOURCE_TREE, 'run_id': RUN_ID, 'run_attempt': RUN_ATTEMPT,
    'workflow_id': WORKFLOW_ID, 'job_id': JOB_ID,
}
# Populate only after reviewing all original artifacts for this exact source/run.
# Observing an in-progress run does not approve any publication.
REVIEWED_PUBLICATIONS = {}
PLACEMENT_RETRY = {
    'seed': 3, 'previous_seed': 2,
    'previous_source_commit': 'ee6722a878ad74eaae170a1fe2ac9c934a24c14d',
    'previous_source_tree': '988ea889044aaf937c94815d9429d42b63bc929c',
    'previous_run_id': 47494118393,
    'bounded_retry_count': 1, 'automatic_seed_sweep': False,
    'rtl_clocks_sdc_and_acceptance_thresholds_changed': False,
    'result': 'pending_new_build',
}

FUNCTIONAL_SOURCES = frozenset(functional.FIXED_SOURCES) | {
    'llapi/UPSTREAM.json', 'llapi/build_candidate.py', 'llapi/build_helpers/REUSE.json',
    'llapi/build_helpers/evidence.py', 'llapi/build_helpers/functional.py',
    'llapi/build_helpers/latest_upstream.py', 'llapi/build_helpers/native.py',
    'llapi/build_helpers/quartus_runner.py', 'llapi/build_helpers/test_evidence.py',
    'llapi/build_helpers/test_functional.py', 'llapi/build_helpers/test_latest_upstream.py',
    'llapi/build_helpers/test_native_contract.py', 'llapi/build_helpers/test_quartus_runner.py',
    'llapi/constraints.sdc', 'llapi/rtl/llapi_controller_port.sv',
    'llapi/rtl/llapi_protocol.sv', 'llapi/rtl/llapi_snapshot_cdc.sv',
    'llapi/rtl/vectrex_llapi_bridge.sv', 'llapi/rtl/vectrex_llapi_decode.sv',
    'llapi/tests/check_ascal_vcounter.py', 'llapi/tests/extract_native_routes.py',
    'llapi/tests/llapi_test_peer.sv', 'llapi/tests/run_tests.py',
    'llapi/tests/tb_llapi12_port.sv', 'llapi/tests/tb_snapshot_cdc.sv',
    'llapi/tests/tb_vectrex_decode.sv', 'llapi/tests/tb_vectrex_serial_bridge.sv',
    'llapi/tests/tb_vectrex_status.sv', 'llapi/tests/test_cdc_constraints.tcl',
}
PROVENANCE_KEYS = (
    'schema_version', 'upstream_repository', 'upstream_branch', 'upstream_commit',
    'driver_version', 'reviewed_source_candidate', 'default_llapi_enabled',
)
OUTCOME_KEYS = (
    'functional_passed', 'functional_evidence', 'upstream_before_image_pull',
    'reviewed_source_candidate', 'reviewed_candidate_role', 'reviewed_qsf_change',
    'placement_seed', 'reviewed_native_change', 'native_change_equivalence',
    'cdc_scoped_net_bounds', 'llapi_default_on', 'mailbox_sha256',
)
PREREQUISITE_STEPS = (
    'Verify build evidence rejection gates',
    'Verify default-on profiles, native inputs and serial CDC',
    'Require the latest official upstream before preparing the compiler',
)
COMPILE_STEP = 'Compile Vectrex and retain original and multicorner evidence'
CDC_BOUNDS = {'mailbox_data_bits': 32, 'ports': 2, 'expected_bounds': 70, 'bound_ns': 8.0}
MAILBOX_SHA256 = '8ea0b26b738940fc15382c4b032257bb2400003644f874b7f04abd80d9361c27'
QSF_CHANGE = 'Only fitter SEED 1 to 3; all other upstream 17.0.2 Lite Edition QSF bytes required'
NATIVE_CHANGE = ('sys/ascal.vhd: o_vcpt_pre3+1>=o_vtotal becomes '
                 'o_vcpt_pre3>=o_vtotal-1; all other bytes unchanged')
NATIVE_EQUIVALENCE = ('All 16777216 uint12 count/total predicate pairs; '
                      'no clocked-state or priority change')

# Hashes of these exact files in official upstream 33a82999, before either
# explicitly reviewed transformation. This also binds original line endings.
UPSTREAM_NATIVE_SHA256 = {
    'Vectrex.qsf': '76644dfc3e24cee4be204d548300f4e9b67576bb03709a94c7a42d0017cad8c4',
    'Vectrex.sdc': 'effffda5416231dc84275e5a49c3116de85e928fefdb8b5d1b367a9c5160fdf5',
    'sys/sys_top.sdc': '594ce599375fbdc3c050cdecab99d3294e224da674c1f1505b62b24f127ef7bc',
    'sys/ascal.vhd': 'b460748da9c97fdb0efa5949ba55437eb7778112b3d683c39649427ea1a893af',
}
CONFIG = {
    'repository': 'MiSTer-LLAPI/Vectrex_MiSTer', 'revision': 'Vectrex',
    'upstream_repository': latest_upstream.UPSTREAM_REPOSITORY, 'variant': 'normal',
    'validator': 'vectrex-seed3-build-v1', 'menu_prefix': 'Vectrex_LLAPI12',
    'source_gitlinks': {}, 'functional_cases': frozenset(functional.REQUIRED_CASES),
    'no_legacy_llapi_parent': True,
    'source_reference_fields': ('reviewed_source_candidate',),
    'provenance_keys': PROVENANCE_KEYS, 'extra_outcome_keys': OUTCOME_KEYS,
    # This pending recipe only accepts a timing-passed package. The generic
    # installer's diagnostic branch cannot silently admit another failed retry.
    'extra_acceptance_gates': (
        'functional_passed', 'five_category_timing_passed', 'multicorner_timing_passed',
    ),
    'extra_roles': {'upstream_archive': 'upstream.zip', 'upstream_api': 'upstream-api.json'},
    'extra_artifacts': ('upstream',),
    'evidence': evidence, 'quartus_runner': quartus_runner,
    'mirrors': {
        'llapi/build_helpers/evidence.py': evidence,
        'llapi/build_helpers/quartus_runner.py': quartus_runner,
        'llapi/build_helpers/functional.py': functional,
        'llapi/build_helpers/latest_upstream.py': latest_upstream,
        'llapi/build_helpers/native.py': native,
    },
    'usage_notes': (
        'LLAPI 1.2 ativo por defeito, com a indicação «LLAPI 1.2 - Default On» no OSD.',
        'Cada porta permite selecionar Vectrex LLAPI, USB, Analog raw LLAPI ou Digital raw LLAPI. '
        'O Guide apresenta a presença do último report; não altera o perfil manual.',
        'A seleção VecVoice conserva o caminho nativo da segunda porta. '
        'CDC físico, comandos e adaptadores reais permanecem por validar.',
    ),
}


def verify_identity(entry):
    require(entry.get('source_commit') == SOURCE_COMMIT and entry.get('source_tree') == SOURCE_TREE and
            entry.get('upstream_commit') == latest_upstream.UPSTREAM_SHA and
            'legacy_llapi_commit' in entry and entry['legacy_llapi_commit'] is None and
            entry.get('reviewed_source_candidate') == latest_upstream.REVIEWED_SOURCE_CANDIDATE and
            entry.get('run_id') == RUN_ID and entry.get('run_attempt') == RUN_ATTEMPT,
            'Vectrex source/tree/upstream/run differs from the reviewed pending recipe')


def verify_jobs(entry, run, jobs):
    verify_identity(entry)
    require(run.get('event') == 'push' and run.get('head_branch') == SOURCE_BRANCH and
            run.get('path') == WORKFLOW_PATH and run.get('workflow_id') == WORKFLOW_ID and
            run.get('head_commit', {}).get('tree_id') == SOURCE_TREE and
            run.get('conclusion') == 'success',
            'Vectrex workflow/branch/tree or completed timing-passed run mismatch')
    verify_single_job(entry, run, jobs, PREREQUISITE_STEPS, COMPILE_STEP, 'Vectrex')
    require(jobs[0].get('id') == JOB_ID, 'Vectrex job differs from the reviewed run attempt')
    require(REVIEWED_PUBLICATIONS.get(SOURCE_COMMIT) == PUBLICATION_IDENTITY,
            'Vectrex seed-3 original-artifact publication acceptance is pending')


def verify_functional(entry, files, hashes):
    verify_functional_receipt(files, hashes, functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, {
        'driver_version': '1.2', 'upstream_reference': entry['upstream_commit'],
        'reviewed_source_candidate': latest_upstream.REVIEWED_SOURCE_CANDIDATE,
        'llapi_default_on': True,
    }, 'Vectrex')
    require(hashes.get('llapi/rtl/llapi_snapshot_cdc.sv') == MAILBOX_SHA256,
            'Vectrex raw32 mailbox differs from the reviewed bytes')


def verify_latest_upstream(entry, latest):
    require(latest.get('accepted') is True and not latest.get('error') and
            latest.get('observed_upstream_commit') == latest.get('reviewed_upstream_commit') == entry['upstream_commit'] and
            latest.get('reviewed_source_candidate') == latest_upstream.REVIEWED_SOURCE_CANDIDATE and
            latest.get('reviewed_candidate_role') == HISTORICAL_CANDIDATE_ROLE and
            latest.get('upstream_repository') == entry['upstream_repository'] and
            latest.get('ref') == latest_upstream.UPSTREAM_REF and
            latest.get('remote') == latest_upstream.REMOTE_URL and latest.get('returncode') == 0,
            'Vectrex latest-upstream/historical-reference receipt mismatch')


def verify_native_source(source):
    scaler = source['sys/ascal.vhd']
    require(scaler.count(native.ASCAL_REVIEWED_GUARD) == 1 and
            native.ASCAL_ORIGINAL_GUARD not in scaler,
            'Vectrex scaler must contain the unique reviewed comparison')
    upstream_scaler = scaler.replace(native.ASCAL_REVIEWED_GUARD, native.ASCAL_ORIGINAL_GUARD, 1)
    require(sha256(upstream_scaler) == UPSTREAM_NATIVE_SHA256['sys/ascal.vhd'] and
            native.reviewed_ascal_source(upstream_scaler) == scaler,
            'Vectrex native scaler differs beyond the one equivalent comparison')
    qsf = source['Vectrex.qsf']
    seed1 = b'set_global_assignment -name SEED 1\r\n'
    seed3 = b'set_global_assignment -name SEED 3\r\n'
    require(qsf.count(seed3) == 1 and seed1 not in qsf and
            qsf.count(b'LAST_QUARTUS_VERSION "17.0.2 Lite Edition"') == 1 and
            sha256(qsf.replace(seed3, seed1, 1)) == UPSTREAM_NATIVE_SHA256['Vectrex.qsf'],
            'Vectrex native QSF differs beyond the reviewed seed 1 to 3')
    require(all(sha256(source[name]) == UPSTREAM_NATIVE_SHA256[name]
                for name in ('Vectrex.sdc', 'sys/sys_top.sdc')),
            'Vectrex native SDC bytes were changed')


def verify_build_binding(build, reports, functional_files, source):
    verify_functional_binding(build, reports, functional_files,
                              functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, 'Vectrex')
    require(build.get('cdc_scoped_net_bounds') == CDC_BOUNDS and
            build.get('mailbox_sha256') == MAILBOX_SHA256 and
            build.get('llapi_default_on') is True and
            build.get('reviewed_source_candidate') == latest_upstream.REVIEWED_SOURCE_CANDIDATE and
            build.get('reviewed_candidate_role') == HISTORICAL_CANDIDATE_ROLE and
            build.get('reviewed_qsf_change') == QSF_CHANGE and
            type(build.get('placement_seed')) is int and build['placement_seed'] == 3 and
            build.get('reviewed_native_change') == NATIVE_CHANGE and
            build.get('native_change_equivalence') == NATIVE_EQUIVALENCE,
            'Vectrex default-on/QSF/seed/raw32/native-equivalence contract changed')
    require(all(build.get(key) is True for key in (
                'compile_success', 'five_category_timing_passed', 'multicorner_timing_passed',
                'compile_and_timing_passed')),
            'Vectrex pending distribution requires measured passing compilation and all five timing categories')
    manifest = json_bytes(source['llapi/UPSTREAM.json'])
    retry = manifest.get('placement_retry', {})
    require(isinstance(retry, dict) and all(type(retry.get(key)) is type(value) and
            retry[key] == value for key, value in PLACEMENT_RETRY.items()),
            'Vectrex manifest does not bind the single seed-3 retry to the measured seed-2 source/run')
    require(manifest.get('default_llapi_enabled') is True and manifest.get('osd_banner') == OSD_BANNER and
            b'"-,LLAPI 1.2 - Default On;"' in source['Vectrex.sv'],
            'Vectrex default-on OSD/source declaration changed')
    verify_native_source(source)
    return verify_settings_and_upstream(build, reports, source, 'Vectrex')
