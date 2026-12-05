"""Reviewed GX4000 experimental build, pinned to its actual merged source.

Only the audited final source/run is admitted. The four original Actions ZIPs,
native regressions and complete timing reports remain mandatory. Later upstream
changes are documented separately; this build is not declared the current head,
hardware validated or stable. Both earlier failed builds remain diagnostics.
"""
from datetime import datetime
from pathlib import PurePosixPath
import re

from controller_profiles_experimental import DESTINATION, json_bytes, require, sha256
from console_refresh_gx4000_upstream_helpers import evidence, functional, latest_upstream, native, quartus_runner
from console_refresh_default_on import (
    OSD_BANNER, verify_functional_binding, verify_functional_receipt,
    verify_settings_and_upstream, verify_single_job,
)

REVIEWED_LOCAL_SOURCE_COMMIT = '70c6761df5628f49b314d56e8d30f52aee837839'
REVIEWED_SOURCE_TREE = 'ccf2fda765d3790d829057f2b32ced82d01aa136'
PREVIOUS_CANDIDATE_COMMIT = '1c7d8ec49873ad02b9bd1f782fcb75c3a1d05c2e'
PREVIOUS_UPSTREAM_COMMIT = '065d7ec13320e4a2ef0f8f8147179a0d6fa5600f'
SOURCE_BRANCH = 'feature/llapi12-upstream-20261205'
WORKFLOW_PATH = '.github/workflows/gx4000-llapi12.yml'
OBSERVED_PUBLICATION_IDENTITY = {
    'source_commit': 'f379c20de4630031ba55635d766306dd2891df76',
    'source_tree': REVIEWED_SOURCE_TREE, 'run_id': '47522102254', 'run_attempt': '1',
    'workflow_id': 441491886, 'job_id': 145680513048,
}
FAILED_PARENT_PUBLICATION_IDENTITY = {
    'source_commit': '7140587f8688b03800cbd0b02aae3ab9565671c6',
    'source_tree': 'ef0b40af354302d79a8ad198efcf02d881076436',
    'run_id': '47514361114', 'run_attempt': '1',
    'workflow_id': 441491886, 'job_id': 145656470495,
    'conclusion': 'failure',
}

# The native Python path and all IDs were read from this final run's originals.
# No local commit, PR binary or earlier failed build is an accepted publication.
SOURCE_COMMIT = 'f379c20de4630031ba55635d766306dd2891df76'
PUBLICATION_IDENTITY = {
    'source_tree': REVIEWED_SOURCE_TREE, 'run_id': '47522102254', 'run_attempt': '1',
    'workflow_id': 441491886, 'job_id': 145680513048,
    'python_executable': '/usr/bin/python3',
}
REVIEWED_PUBLICATIONS = {SOURCE_COMMIT: PUBLICATION_IDENTITY}
PUBLICATION_FIELDS = frozenset({
    'source_tree', 'run_id', 'run_attempt', 'workflow_id', 'job_id', 'python_executable',
})
FUNCTIONAL_SOURCES = frozenset(functional.FIXED_SOURCES) | {
    'llapi/tests/extract_native_routes.py', 'llapi/tests/llapi_test_peer.sv',
    'llapi/tests/run_native.py', 'llapi/tests/run_tests.py',
    'llapi/tests/tb_gx4000_decode.sv', 'llapi/tests/tb_gx4000_native.sv',
    'llapi/tests/tb_gx4000_serial_bridge.sv', 'llapi/tests/tb_llapi12_port.sv',
    'llapi/tests/tb_snapshot_cdc.sv', 'llapi/tests/test_cdc_constraints.tcl',
    'llapi/tests/test_guide_menu.py',
    'llapi/tests/check_ascal_vcounter.py', 'llapi/tests/check_video_luma.py',
    'llapi/tests/tb_video_luma_equivalence.sv',
}
PROVENANCE_KEYS = ('schema_version', 'upstream_repository', 'upstream_branch', 'upstream_commit',
                   'driver_version', 'llapi_parent_commit')
OUTCOME_KEYS = (
    'functional_passed', 'functional_evidence', 'upstream_before_image_pull',
    'reviewed_source_candidate', 'reviewed_qsf_change', 'cdc_scoped_net_bounds',
    'native_regressions_passed', 'native_evidence', 'native_controller_button_order_verified',
    'fork_compatibility', 'default_on', 'osd_banner', 'controller_profile_selection',
    'guide_identity_changes_profile', 'distribution_filename_prefix', 'destination',
    'launcher_path', 'launcher_sha256', 'launcher_model', 'direct_rbf_machine_default',
    'placement_seed', 'placement_retry_from_seed', 'placement_retry_diagnostic_run_id',
    'logic_timing_candidate',
)
PREREQUISITE_STEPS = (
    'Verify build evidence rejection gates',
    'Require the latest selected experimental fork',
    'Install native and LLAPI verification tools',
    'Verify fork-required native benches and LLAPI serial inputs',
)
COMPILE_STEP = 'Compile native Amstrad project as the GX4000 experimental candidate'
CDC_BOUNDS = {'mailbox_data_bits': 15, 'ports': 2, 'expected_bounds': 36, 'bound_ns': 8.0}
MAILBOX_SHA256 = '8ea0b26b738940fc15382c4b032257bb2400003644f874b7f04abd80d9361c27'
QSF_CHANGE = ('Only LAST_QUARTUS_VERSION Standard-to-Lite and one explicit '
              'SEED 1-to-2 retry; all other QSF bytes preserved')
PLACEMENT_RETRY = {
    'from_seed': 1,
    'kind': 'single explicit placement retry; no seed sweep',
    'diagnostic_native_pr_run_id': '47503337170',
    'diagnostic_source_head': 'aed8b0d8f93e18de1e6d0f01b89a860c9b132217',
    'diagnostic_compiled_merge_commit': '63182948a3835514c8a7c45aa5863091699f347d',
    'diagnostic_setup_slack_ns': -0.097,
    'diagnostic_timing_accepted': False,
    'rtl_clocks_and_sdc_unchanged': True,
    'generated_build_id': 'normal date and exact compiled commit; no override',
}
LAUNCHER_SOURCE = 'llapi/GX4000_LLAPI12_Experimental.mgl'
LAUNCHER_SOURCE_SHA256 = '8850a72373d455cd0b046f9f2be69006bbf8d5f2f2a6ec8c81df698e6af56cba'
LAUNCHER_TEMPLATE = (
    b'<mistergamedescription>\n'
    b'  <rbf>_SNAC+LLAPI Enhanced/_Experimental/GX4000_LLAPI12_Experimental</rbf>\n'
    b'  <setname same_dir="1">GX4000_LLAPI12_Experimental</setname>\n'
    b'  <option page="Hardware" name="Plus model" value="GX4000"/>\n'
    b'</mistergamedescription>\n'
)
UPSTREAM_NATIVE_SHA256 = {
    'Amstrad.qsf': 'c799b9f0acec948cd594552165c2323de25398154d33e39f8f7ba9c00342e968',
    'Amstrad.sv': 'eb747fef24998357c808a4e502b471cd72339090cbc0181a967f5fbbf8552215',
    'Amstrad.sdc': '037173e5463fc06b9d76c9c5cd97030da0142541c137bd155ba0d23a1b2e475a',
    'sys/sys_top.sdc': '0a5fa4015b82ad7ce38e56d1ae4aadea6209af59c5dd9eff56a11139cf16ce86',
    'rtl/plus/plus_load_model.v': '8b20cb33e826d3425d620e8a868e1fb9e0054ea09ba1af481ddc3012e03bd1ca',
    'rtl/plus/plus_menu_capability_mask.v': '2f6307848ec1539bf8f04ab7be9504c14aeb2ab4b666f5ceaaf452bd3f9b02a9',
    'scripts/ci/install-verilator.sh': 'dad48cd1b2265c79da2bec90ed6db7eedd1df13302b1acdf0e1d8471d7dcc71d',
    'sim/select_tests.py': 'c3a973fa0f7866cb38822af158d76bcab266407a0084926ae00269afbb0a3302',
    'sim/plus/cartridge_test_image.h': '69f9496a82bc7e2eedf4ed7e60261e9f43b5bda45a596f240291562571dc9f7e',
    'rtl/amstrad_video_color.sv': '0378e0c45aad240684f84b5600bddbf7dc4c5107b4328d0d8fbe93dff283a17f',
    'rtl/color_mix.sv': '6b39c0297642b5b9285bd90c012f2aaddf1aa6d0a85376302194ff8e129584fd',
    'sys/ascal.vhd': '3f74c7b52d749cf523b11cbd06a9269f831ad86967ee983b4a0d1f5792b645f6',
}
INTEGRATION_SHA256 = {
    'Amstrad.sv': '8e7ef61d2607cd851c6d199cb21254ad2d8339ce897e1e54d17bb018cca783ed',
    'files.qip': '9bdf184f7f6856fe729a4635e2a838b6ab46e3f41c87e9303aef58d3273fc96a',
    'llapi/UPSTREAM.json': '24145a41cd6e82998b3872b5abd8f90a4aff8503a3afdf7606e41afa227075db',
    'llapi/build_candidate.py': 'c8f8717c165bf17fbcb330d2dbf93f09212d888446b160f13fb9951faf3a1b3d',
    '.github/workflows/build.yml': 'ab911e15c0eab8400194cf371bd21c00e3c3406da7b24c1a60c13b314c4beb72',
    '.github/workflows/gx4000-llapi12.yml': '43be688f5e4bd95b6147641d0ca2fa7ae76ee4f17abb7e73b4cc7476eca69ecd',
    'scripts/ci/check-public-tree.py': '0afa4d836cc4ad80680017e08cbbcba50b224428bfb5115af4b1952b7f1552df',
    'llapi/tests/extract_native_routes.py': '8141ae7eb27ce41a61aa778ab9fe8a40e7666a5f8f459e571091f794ff4bbd94',
    'llapi/tests/run_tests.py': '42d43f15ebba571d2a7c053a8ee32129314c6e9799492d96be6e0713b6ebd476',
    'llapi/tests/check_ascal_vcounter.py': 'cce1079e13bbd0d2787281623baf049c56dde002aa90c70423f2452b6734e44d',
    'llapi/tests/check_video_luma.py': '095ebc069287a2ecf0f2a0d606928cd99343b4d696675b94d883bcf5d56e00a7',
    'llapi/tests/tb_video_luma_equivalence.sv': 'bb170177e076a0f547b504aa2748edb74b5c9dc1eb62cdb166817d40c3b7adb1',
    'sim/TESTS.md': '2fc05b91819116a46973a451252167a7fdedf6c48df40cfc17a538002b919285',
    'rtl/amstrad_video_color.sv': '6bf13cd36d65f238f5e257ecbf527ac76850660edd43fc51eadf9915484a0725',
    'sys/ascal.vhd': 'ba64dbf466bc15063197f1a6a7dd975428043d053505c9db92b5e8e91bbf1f9a',
}
ANCESTRY_ROLES = {
    'upstream_ancestry_api': latest_upstream.UPSTREAM_SHA,
    'previous_candidate_ancestry_api': PREVIOUS_CANDIDATE_COMMIT,
}
CONFIG = {
    'repository': 'MiSTer-LLAPI/GX4000_MiSTer', 'revision': 'Amstrad',
    'upstream_repository': latest_upstream.UPSTREAM_REPOSITORY, 'variant': 'gx4000-fork',
    'validator': 'gx4000-upstream-build-v2', 'menu_prefix': 'GX4000_LLAPI12',
    'source_gitlinks': {}, 'functional_cases': frozenset(functional.REQUIRED_CASES),
    'no_legacy_llapi_parent': True,
    'provenance_keys': PROVENANCE_KEYS, 'extra_outcome_keys': OUTCOME_KEYS,
    'extra_acceptance_gates': (
        'functional_passed', 'native_regressions_passed',
        'five_category_timing_passed', 'multicorner_timing_passed',
    ),
    'extra_roles': {
        'upstream_archive': 'upstream.zip', 'upstream_api': 'upstream-api.json',
        'native_archive': 'native.zip', 'native_api': 'native-api.json',
        'upstream_ancestry_api': 'upstream-ancestry-api.json',
        'previous_candidate_ancestry_api': 'previous-candidate-ancestry-api.json',
    },
    'extra_artifacts': ('upstream', 'native'),
    'evidence': evidence, 'quartus_runner': quartus_runner,
    'mirrors': {
        'llapi/build_helpers/evidence.py': evidence,
        'llapi/build_helpers/quartus_runner.py': quartus_runner,
        'llapi/build_helpers/functional.py': functional,
        'llapi/build_helpers/latest_upstream.py': latest_upstream,
        'llapi/build_helpers/native.py': native,
    },
    'usage_notes': (
        'Este pacote fixa a revisão upstream `665977e7cb7304fe68ea62bdd758af6640b48573`, '
        'confirmada pela última verificação CI em 2026-12-05 às 13:02:43 UTC. '
        'Durante a compilação, o fork avançou três commits até '
        '`c35123770dce84742f628c3f91260860098c8e2d`; estes commits não estão incluídos. '
        'As correções posteriores abrangem cartuchos CRO válidos com preenchimento ou tamanho ímpar, '
        'limites de contentores malformados e avisos OSD, e ficam para uma atualização seguinte. '
        'A observação pós-build mantém `current_latest=false`; os recibos CI originais não foram alterados.',
        'Abrir GX4000_LLAPI12_Experimental_20261205.mgl: aplica Hardware → Plus model → GX4000 '
        'depois da configuração guardada, durante o arranque com reset. '
        'Abrir diretamente o RBF usa a configuração guardada; sem configuração, Plus model fica Off/CPC.',
        'O MGL e o RBF aparecem como itens selecionáveis distintos. Na apresentação normal do Main, '
        'o MGL conserva a data no nome e o RBF não; selecionar explicitamente o MGL para iniciar como GX4000.',
        'O lançador mantém games/Amstrad para os jogos e usa a identidade de configuração '
        'GX4000_LLAPI12_Experimental, sem a data. O nome físico do CFG pode incluir o sufixo de versão do core.',
        'A semântica do lançador foi revista no Main oficial 6e943e565776eef92f198bf2d60fae41c66c1cf7, '
        'sem exigir um fork. A versão instalada e o comportamento em hardware permanecem por verificar.',
        'LLAPI 1.2 ativo por defeito, com «LLAPI 1.2 - Default On» no OSD. '
        'Perfis manuais em LLAPI Inputs (página 7); Guide informativo na página 8, sem alterar a seleção.',
        'A compatibilidade CPC/Plus/GX4000 do fork permanece incompleta. '
        'A ordem física Fire 1/Fire 2 continua por confirmar; existe uma opção de troca. '
        'O perfil raw rejeita ID 0 (Atari 2600). CDC físico, comandos e adaptadores reais permanecem por validar.',
    ),
}


def publication_pin(entry):
    source_commit = entry.get('source_commit')
    require(isinstance(source_commit, str) and re.fullmatch('[0-9a-f]{40}', source_commit),
            'GX4000 published source/run pins are pending or unreviewed')
    pin = REVIEWED_PUBLICATIONS.get(source_commit)
    require(isinstance(pin, dict) and set(pin) == PUBLICATION_FIELDS,
            'GX4000 published source/run pins are pending or unreviewed')
    require(pin['source_tree'] == REVIEWED_SOURCE_TREE and
            all(isinstance(pin[key], str) and re.fullmatch('[1-9][0-9]*', pin[key])
                for key in ('run_id', 'run_attempt')) and
            all(type(pin[key]) is int and pin[key] > 0 for key in ('workflow_id', 'job_id')) and
            isinstance(pin['python_executable'], str) and
            PurePosixPath(pin['python_executable']).is_absolute() and
            '..' not in PurePosixPath(pin['python_executable']).parts,
            'GX4000 publication pin is incomplete or differs from the reviewed tree')
    return pin


def verify_identity(entry):
    pin = publication_pin(entry)
    require(entry.get('source_tree') == pin['source_tree'] and
            entry.get('upstream_commit') == latest_upstream.UPSTREAM_SHA and
            'legacy_llapi_commit' in entry and entry['legacy_llapi_commit'] is None and
            entry.get('run_id') == pin['run_id'] and entry.get('run_attempt') == pin['run_attempt'],
            'GX4000 source/tree/upstream/run differs from the reviewed publication')


def verify_jobs(entry, run, jobs):
    verify_identity(entry)
    pin = publication_pin(entry)
    require(run.get('event') == 'push' and run.get('head_branch') == SOURCE_BRANCH and
            run.get('path') == WORKFLOW_PATH and run.get('workflow_id') == pin['workflow_id'] and
            run.get('head_commit', {}).get('tree_id') == REVIEWED_SOURCE_TREE and
            run.get('head_sha') == entry['source_commit'] and
            run.get('conclusion') == 'success',
            'GX4000 workflow/branch/tree or completed timing-passed run mismatch')
    verify_single_job(entry, run, jobs, PREREQUISITE_STEPS, COMPILE_STEP, 'GX4000')
    require(jobs[0].get('id') == pin['job_id'], 'GX4000 job differs from the reviewed run attempt')


def verify_ancestor_compare(data, ancestor, head, head_tree):
    """Require a complete original GitHub comparison and a transitive parent path."""
    expected_url = 'https://api.github.com/repos/' + CONFIG['repository'] + '/compare/' + ancestor + '...' + head
    commits = data.get('commits')
    require(data.get('url') == expected_url and data.get('status') == 'ahead' and
            data.get('base_commit', {}).get('sha') == ancestor and
            data.get('merge_base_commit', {}).get('sha') == ancestor and
            type(data.get('behind_by')) is int and data['behind_by'] == 0 and
            type(data.get('ahead_by')) is int and data['ahead_by'] > 0 and
            isinstance(commits, list) and len(commits) == data['ahead_by'] == data.get('total_commits') and
            all(isinstance(item, dict) and re.fullmatch('[0-9a-f]{40}', item.get('sha', '')) for item in commits),
            'GX4000 ancestry comparison is missing, truncated, divergent or for another source')
    graph = {item['sha']: item for item in commits}
    require(len(graph) == len(commits) and commits[-1]['sha'] == head and
            commits[-1].get('commit', {}).get('tree', {}).get('sha') == head_tree,
            'GX4000 ancestry comparison does not terminate at the exact reviewed source/tree')
    reachable, pending = set(), [head]
    while pending:
        current = pending.pop()
        if current == ancestor:
            return
        if current in reachable or current not in graph:
            continue
        reachable.add(current)
        parents = graph[current].get('parents')
        require(isinstance(parents, list) and all(isinstance(parent, dict) and
                re.fullmatch('[0-9a-f]{40}', parent.get('sha', '')) for parent in parents),
                'GX4000 ancestry comparison has invalid parent evidence')
        pending.extend(parent['sha'] for parent in parents)
    require(False, 'GX4000 source does not retain the required ancestor through its recorded parents')


def verify_source_ancestry(entry, files):
    verify_identity(entry)
    for role, ancestor in ANCESTRY_ROLES.items():
        verify_ancestor_compare(json_bytes(files[entry['files'][role]]), ancestor,
                                entry['source_commit'], entry['source_tree'])


def verify_functional(entry, files, hashes):
    verify_functional_receipt(files, hashes, functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, {
        'scope': 'full_functional', 'selected_scope_passed': True,
        'driver_version': '1.2', 'upstream_reference': entry['upstream_commit'],
        'legacy_llapi_reference': None, 'default_on': True, 'osd_banner': OSD_BANNER,
        'full_machine_simulated': False,
    }, 'GX4000')
    require(hashes.get('llapi/rtl/llapi_snapshot_cdc.sv') == MAILBOX_SHA256,
            'GX4000 raw15 mailbox differs from the reviewed bytes')


def verify_latest_upstream(entry, latest):
    expected_command = ['git', 'ls-remote', '--exit-code', '--refs', latest_upstream.REMOTE_URL, latest_upstream.UPSTREAM_REF]
    require(latest.get('schema_version') == 1 and latest.get('accepted') is True and not latest.get('error') and
            latest.get('observed_upstream_commit') == latest.get('reviewed_upstream_commit') ==
            entry['upstream_commit'] == latest_upstream.UPSTREAM_SHA and
            'reviewed_legacy_commit' in latest and latest['reviewed_legacy_commit'] is None and
            latest.get('upstream_repository') == CONFIG['upstream_repository'] and
            latest.get('ref') == latest_upstream.UPSTREAM_REF and latest.get('remote') == latest_upstream.REMOTE_URL and
            latest.get('command') == expected_command and type(latest.get('returncode')) is int and latest['returncode'] == 0 and
            latest.get('stdout', '').strip() == latest_upstream.UPSTREAM_SHA + '\t' + latest_upstream.UPSTREAM_REF,
            'GX4000 latest selected-fork attestation differs from the reviewed remote/ref/source')
    try:
        checked = datetime.fromisoformat(latest['checked_at'])
        finished = datetime.fromisoformat(latest['finished_at'])
        require(checked.tzinfo is not None and finished.tzinfo is not None and checked <= finished,
                'GX4000 latest-fork attestation has invalid observation times')
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError('GX4000 latest-fork attestation has invalid observation times') from error


def verify_reviewed_source(source):
    require(all(sha256(source.get(name, b'')) == digest for name, digest in INTEGRATION_SHA256.items()),
            'GX4000 integration differs from the reviewed top/manifest/workflow/public-policy bytes')
    native_files = {name: digest for name, digest in UPSTREAM_NATIVE_SHA256.items()
                    if name not in ('Amstrad.sv', 'Amstrad.qsf', 'rtl/amstrad_video_color.sv', 'sys/ascal.vhd')}
    require(all(sha256(source.get(name, b'')) == digest for name, digest in native_files.items()),
            'GX4000 native SDC, capability/model routing, simulator pin or test index changed')
    top = source['Amstrad.sv'].decode()
    for block in ('banner', 'menu', 'declarations', 'bridge'):
        top, count = re.subn(r'^[ \t]*// LLAPI12 BEGIN ' + block + r'\n.*?^[ \t]*// LLAPI12 END ' + block + r'\n',
                            '', top, flags=re.M | re.S)
        require(count == 1, 'GX4000 missing/duplicate reviewed integration block: ' + block)
    for old, new in {
        "assign USER_OUT = llapi_selected ? llapi_user_out : 7'h7f;": "assign USER_OUT = '1;",
        '.joystick_0(joy1_host)': '.joystick_0(joy1_usb)',
        '.joystick_1(joy2_host)': '.joystick_1(joy2_usb)',
        '.status_menumask(native_status_menumask)': '.status_menumask(status_menumask)',
    }.items():
        require(top.count(old) == 1, 'GX4000 native routing substitution changed')
        top = top.replace(old, new)
    require(sha256(top.encode()) == UPSTREAM_NATIVE_SHA256['Amstrad.sv'],
            'GX4000 native top changed outside the reviewed LLAPI blocks/routes')
    qsf = source['Amstrad.qsf']
    for before, after in (
        (b'LAST_QUARTUS_VERSION "17.0.2 Standard Edition"', b'LAST_QUARTUS_VERSION "17.0.2 Lite Edition"'),
        (b'set_global_assignment -name SEED 1\r\n', b'set_global_assignment -name SEED 2\r\n'),
    ):
        require(qsf.count(after) == 1 and before not in qsf,
                'GX4000 QSF must contain the exact reviewed Lite declaration and single seed-2 assignment')
        qsf = qsf.replace(after, before, 1)
    require(sha256(qsf) == UPSTREAM_NATIVE_SHA256['Amstrad.qsf'],
            'GX4000 QSF differs beyond the reviewed Lite declaration and single seed-1-to-2 retry')
    for path, reviewed, original in (
        ('rtl/amstrad_video_color.sv', native.reviewed_color_luma(), native.COLOR_ORIGINAL_LUMA),
        ('sys/ascal.vhd', native.ASCAL_REVIEWED_GUARD, native.ASCAL_ORIGINAL_GUARD),
    ):
        data = source[path]
        require(data.count(reviewed) == 1 and original not in data and
                sha256(data.replace(reviewed, original, 1)) == UPSTREAM_NATIVE_SHA256[path],
                'GX4000 native video differs beyond the exact reviewed equivalent substitution: ' + path)
    manifest = json_bytes(source['llapi/UPSTREAM.json'])
    native.reviewed_logic_manifest(manifest)
    expected = {
        'upstream_commit': latest_upstream.UPSTREAM_SHA, 'source_repository': CONFIG['repository'],
        'source_branch': SOURCE_BRANCH, 'previous_candidate_commit': PREVIOUS_CANDIDATE_COMMIT,
        'previous_upstream_commit': PREVIOUS_UPSTREAM_COMMIT, 'upstream_commits_integrated': 40,
        'profile_status_fields': {'port_1': [46, 45], 'port_2': [48, 47]},
        'guide_menu_mask_bits': {'port_1': [10, 11, 13], 'port_2': [0, 14, 15]},
        'native_plus_display_status_field': [58, 56], 'llapi_menu_pages': [7, 8],
    }
    require(all(manifest.get(key) == value for key, value in expected.items()) and
            manifest.get('physical_button_order_verified') is False and manifest.get('default_on') is True and
            manifest.get('guide_identity_changes_profile') is False,
            'GX4000 upstream retention/profile/Guide/native-display declaration changed')
    retry = manifest.get('placement_retry')
    require(type(manifest.get('placement_seed')) is int and manifest['placement_seed'] == 2 and
            isinstance(retry, dict) and set(retry) == set(PLACEMENT_RETRY) and
            all(type(retry[key]) is type(value) and retry[key] == value for key, value in PLACEMENT_RETRY.items()),
            'GX4000 seed-2 retry provenance differs from the measured seed-1 diagnostic')


def verify_build_binding(build, reports, functional_files, source):
    verify_functional_binding(build, reports, functional_files,
                              functional.REQUIRED_CASES, FUNCTIONAL_SOURCES, 'GX4000')
    native.reviewed_logic_manifest(build)
    require(build.get('core') == 'GX4000' and build.get('cdc_scoped_net_bounds') == CDC_BOUNDS and
            build.get('default_on') is True and build.get('osd_banner') == OSD_BANNER and
            build.get('controller_profile_selection') == 'manual' and build.get('guide_identity_changes_profile') is False and
            build.get('native_controller_button_order_verified') is False and
            build.get('fork_compatibility') == 'incomplete upstream; this controller port does not resolve it' and
            build.get('reviewed_source_candidate') == 'new GX4000 port on selected experimental fork' and
            build.get('reviewed_qsf_change') == QSF_CHANGE and
            type(build.get('placement_seed')) is int and build['placement_seed'] == 2 and
            type(build.get('placement_retry_from_seed')) is int and build['placement_retry_from_seed'] == 1 and
            build.get('placement_retry_diagnostic_run_id') == PLACEMENT_RETRY['diagnostic_native_pr_run_id'] and
            all(build.get(key) is True for key in ('native_regressions_passed', 'compile_success',
                'five_category_timing_passed', 'multicorner_timing_passed', 'compile_and_timing_passed')),
            'GX4000 default-on/native/raw15/QSF or positive-timing contract changed')
    require(build.get('destination') == DESTINATION and build.get('distribution_filename_prefix') == CONFIG['menu_prefix'] and
            build.get('launcher_path') == LAUNCHER_SOURCE and build.get('launcher_model') == 'GX4000' and
            build.get('direct_rbf_machine_default') == 'native CPC; use the supplied MGL for GX4000' and
            source.get(LAUNCHER_SOURCE) == LAUNCHER_TEMPLATE and
            build.get('launcher_sha256') == sha256(LAUNCHER_TEMPLATE) == LAUNCHER_SOURCE_SHA256,
            'GX4000 source launcher or machine-selection contract changed')
    verify_reviewed_source(source)
    return verify_settings_and_upstream(build, reports, source, 'GX4000')


def verify_native_receipt(entry, files, hashes, python_executable):
    """Review native evidence without declaring its host to be a published CI run."""
    original = files['NATIVE-VALIDATION.json']
    receipt = json_bytes(original)
    require(receipt.get('accepted') is True and not receipt.get('error') and receipt.get('schema_version') == 1 and
            receipt.get('upstream_reference') == entry['upstream_commit'] == latest_upstream.UPSTREAM_SHA and
            receipt.get('verilator_expected_commit') == native.VERILATOR_COMMIT and
            receipt.get('verilator_version', '').startswith('Verilator ' + native.VERILATOR_VERSION + ' ') and
            receipt.get('hardware_tested') is False,
            'GX4000 original native regression gate/provenance failed')
    expected_commands = {
        'version_check': ['verilator', '--version'],
        'pin_check': ['bash', 'scripts/ci/install-verilator.sh', '--check'],
        'index_check': [python_executable, 'sim/select_tests.py', '--check'],
        'selected_tests': [python_executable, 'sim/select_tests.py', '--base', latest_upstream.UPSTREAM_SHA, '--run'],
    }
    commands = receipt.get('commands')
    require(isinstance(commands, list) and all(isinstance(item, dict) for item in commands) and
            [item.get('case') for item in commands] == list(expected_commands) and
            set(files) == {'NATIVE-VALIDATION.json'} | {name + '.log' for name in expected_commands},
            'GX4000 native commands/logs missing, reordered, duplicated or unexpected')
    for item in commands:
        name = item['case'] + '.log'
        require(type(item.get('returncode')) is int and item['returncode'] == 0 and
                item.get('command') == expected_commands[item['case']] and item.get('log') == name and
                item.get('sha256') == sha256(files[name]),
                'GX4000 native command/log evidence changed: ' + item['case'])
    require(files['version_check.log'].decode().strip() == receipt['verilator_version'] and
            files['pin_check.log'].decode().startswith('Verilator ' + native.VERILATOR_VERSION + ' already installed under ') and
            files['index_check.log'].decode().strip() == 'select_tests: index OK (90 rows)',
            'GX4000 native version/pin/index logs contradict their accepted receipt')
    selected, active = [], False
    for line in files['selected_tests.log'].decode().splitlines():
        if line == 'Selected:':
            active = True
        elif line.startswith('Relevant slow benches'):
            active = False
        elif active:
            match = re.match(r'\s+(\S+)\s+(\S+)\s+', line)
            if match:
                selected.append(' '.join(match.groups()))
    require(receipt.get('selected_benches') == selected and len(selected) == len(native.REQUIRED_BENCHES) == 9 and
            set(selected) == native.REQUIRED_BENCHES,
            'GX4000 native regression selection must retain all eight native benches and the LLAPI suite exactly')
    require(isinstance(hashes, dict) and FUNCTIONAL_SOURCES <= hashes.keys() and
            receipt.get('sources_sha256') == {name: hashes[name] for name in FUNCTIONAL_SOURCES},
            'GX4000 native regressions tested other source bytes')
    return receipt


def verify_native_binding(build, reports, original, receipt):
    metadata = build.get('native_evidence', {})
    require(reports.get('native/NATIVE-VALIDATION.json') == original and
            metadata.get('accepted') is True and metadata.get('archived_as') == 'native/NATIVE-VALIDATION.json' and
            metadata.get('receipt_sha256') == sha256(original) and
            metadata.get('selected_benches') == receipt['selected_benches'],
            'GX4000 build native evidence differs from the original native artifact')


def verify_extra_artifacts(entry, extras, build, reports, functional_files, source, hashes):
    pin = publication_pin(entry)
    files = extras['native']
    receipt = verify_native_receipt(entry, files, hashes, pin['python_executable'])
    verify_native_binding(build, reports, files['NATIVE-VALIDATION.json'], receipt)


def launcher_payload(entry, date):
    require(re.fullmatch('[0-9]{8}', date or ''), 'invalid GX4000 launcher date')
    stem = CONFIG['menu_prefix'] + '_Experimental_' + date
    require(entry['rbf']['menu_name'] == stem + '.rbf', 'GX4000 launcher/RBF menu mismatch')
    old_target = (DESTINATION + '/GX4000_LLAPI12_Experimental').encode()
    new_target = (DESTINATION + '/' + stem).encode()
    return stem + '.mgl', LAUNCHER_TEMPLATE.replace(old_target, new_target, 1)


def prepare_launcher(entry, date):
    name, data = launcher_payload(entry, date)
    return {'menu_name': name, 'bytes': len(data), 'sha256': sha256(data),
            'source_path': LAUNCHER_SOURCE, 'source_sha256': LAUNCHER_SOURCE_SHA256,
            'rbf_menu_name': entry['rbf']['menu_name'], 'model': 'GX4000',
            'transformation': 'date-qualified RBF target only; original model and setname preserved'}


def additional_payloads(entry, source, date):
    require(source.get(LAUNCHER_SOURCE) == LAUNCHER_TEMPLATE and
            sha256(LAUNCHER_TEMPLATE) == LAUNCHER_SOURCE_SHA256,
            'GX4000 source launcher template differs from reviewed bytes')
    expected = prepare_launcher(entry, date)
    require(entry.get('launcher') == expected, 'GX4000 generated launcher metadata changed')
    name, data = launcher_payload(entry, date)
    return {name: data}, expected
