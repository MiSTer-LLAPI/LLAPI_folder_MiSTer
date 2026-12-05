"""Distribution contract for Astrocade 8eb049ed: seed 2, LLAPI default on."""
from controller_profiles_experimental import require
from console_refresh_astrocade_helpers import evidence, functional, latest_upstream, quartus_runner
from console_refresh_default_on import (
    OSD_BANNER, verify_functional_binding, verify_functional_receipt,
    verify_settings_and_upstream, verify_single_job,
)

SOURCE_COMMIT = '8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0'
FUNCTIONAL_SOURCES = frozenset(functional.FIXED_SOURCES) | {
    'llapi/tests/extract_native_routes.py', 'llapi/tests/llapi_test_peer.sv',
    'llapi/tests/run_tests.py', 'llapi/tests/tb_llapi12_port.sv',
    'llapi/tests/tb_native_routes.sv', 'llapi/tests/tb_profiles.sv',
    'llapi/tests/tb_serial_bridge.sv', 'llapi/tests/tb_snapshot_cdc.sv',
    'llapi/tests/test_cdc_constraints.tcl', 'llapi/tests/test_guide_menu.py',
}
PROVENANCE_KEYS = ('schema_version', 'upstream_repository', 'upstream_branch', 'upstream_commit',
                   'driver_version', 'llapi_reference_commit', 'default_llapi_enabled', 'osd_banner')
OUTCOME_KEYS = ('functional_passed', 'functional_evidence', 'upstream_before_image_pull',
                'reviewed_qsf_change', 'placement_seed', 'cdc_scoped_net_bounds',
                'llapi_reference_commit', 'llapi_default_on', 'osd_banner')
PREREQUISITE_STEPS = (
    'Verify build evidence rejection gates',
    'Verify default-on Bally, analog dial, native inputs and serial CDC',
    'Require the latest official upstream before preparing the compiler',
)
COMPILE_STEP = 'Compile Astrocade and retain original and multicorner evidence'
CDC_BOUNDS = {'mailbox_data_bits': 30, 'ports': 2, 'expected_bounds': 66, 'bound_ns': 8.0}
QSF_CHANGE = ('Only LAST_QUARTUS_VERSION: 17.0.2 Standard Edition to 17.0.2 Lite Edition, '
              'and fitter SEED 1 to 2; all other native bytes preserved')
CONFIG = {
    'repository': 'MiSTer-LLAPI/Astrocade_MiSTer', 'revision': 'Astrocade',
    'upstream_repository': latest_upstream.UPSTREAM_REPOSITORY, 'variant': 'normal',
    'validator': 'astrocade-build-v1', 'menu_prefix': 'Astrocade_LLAPI12',
    'source_gitlinks': {}, 'functional_cases': frozenset(functional.REQUIRED_CASES),
    'no_legacy_llapi_parent': True, 'source_reference_fields': ('llapi_reference_commit',),
    'provenance_keys': PROVENANCE_KEYS, 'extra_outcome_keys': OUTCOME_KEYS,
    'extra_acceptance_gates': ('functional_passed',),
    'extra_roles': {'upstream_archive': 'upstream.zip', 'upstream_api': 'upstream-api.json'},
    'extra_artifacts': ('upstream',),
    'evidence': evidence, 'quartus_runner': quartus_runner,
    'mirrors': {
        'llapi/build_helpers/evidence.py': evidence,
        'llapi/build_helpers/quartus_runner.py': quartus_runner,
        'llapi/build_helpers/functional.py': functional,
        'llapi/build_helpers/latest_upstream.py': latest_upstream,
    },
    'usage_notes': (
        'LLAPI 1.2 ativo por defeito, com a indicação «LLAPI 1.2 - Default On» no OSD.',
        'O perfil Bally usa o mapeamento DeviceBuddy para gatilho, direções e dial. '
        'A polaridade e amplitude do dial no comando/adaptador físico continuam por validar.',
    ),
}


def verify_identity(entry):
    require(entry.get('source_commit') == SOURCE_COMMIT and
            entry.get('upstream_commit') == latest_upstream.UPSTREAM_SHA and
            'legacy_llapi_commit' in entry and entry['legacy_llapi_commit'] is None and
            entry.get('llapi_reference_commit') == latest_upstream.LLAPI_REFERENCE_SHA,
            'Astrocade source/upstream/reference differs from the reviewed recipe')


def verify_jobs(entry, run, jobs):
    verify_single_job(entry, run, jobs, PREREQUISITE_STEPS, COMPILE_STEP, 'Astrocade')


def verify_functional(entry, files, hashes):
    verify_functional_receipt(files, hashes, functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, {
        'driver_version': '1.2', 'upstream_reference': entry['upstream_commit'],
        'llapi_reference': entry['llapi_reference_commit'],
        'llapi_default_on': True, 'osd_banner': OSD_BANNER,
    }, 'Astrocade')


def verify_latest_upstream(entry, latest):
    require(latest.get('accepted') is True and
            latest.get('observed_upstream_commit') == latest.get('reviewed_upstream_commit') == entry['upstream_commit'] and
            latest.get('reviewed_llapi_reference_commit') == entry['llapi_reference_commit'] and
            latest.get('upstream_repository') == entry['upstream_repository'] and
            latest.get('ref') == latest_upstream.UPSTREAM_REF,
            'Astrocade latest-upstream/reference receipt mismatch')


def verify_build_binding(build, reports, functional_files, source):
    verify_functional_binding(build, reports, functional_files,
                              functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, 'Astrocade')
    require(build.get('cdc_scoped_net_bounds') == CDC_BOUNDS and
            build.get('llapi_default_on') is True and build.get('osd_banner') == OSD_BANNER and
            build.get('llapi_reference_commit') == latest_upstream.LLAPI_REFERENCE_SHA and
            build.get('reviewed_qsf_change') == QSF_CHANGE and build.get('placement_seed') == 2,
            'Astrocade default-on/QSF/seed/raw30 contract changed')
    qsf = source['Astrocade.qsf']
    require(qsf.count(b'LAST_QUARTUS_VERSION "17.0.2 Lite Edition"') == 1 and
            qsf.count(b'set_global_assignment -name SEED 2\r\n') == 1,
            'Astrocade QSF does not select the reviewed seed and compiler')
    return verify_settings_and_upstream(build, reports, source, 'Astrocade')
