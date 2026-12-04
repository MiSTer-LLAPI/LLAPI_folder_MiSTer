#!/usr/bin/env python3
"""Exercise publication gates with tiny synthetic fixtures, never release RBFs."""
import copy
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import controller_profiles_experimental as installer
import package_controller_profiles as packager


def encoded(value):
    return packager.encode_json(value)


def source_tar(files):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w:gz') as archive:
        for name, data in files.items():
            info = tarfile.TarInfo('fixture/' + name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return output.getvalue()


class ExperimentalPackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.inputs = {'date': '20261203', 'cores': {}}
        for index, core in enumerate(installer.CORE_CONFIG, 1):
            self.make_core(index, core)
        readme = Path(packager.__file__).with_name('controller_profiles_README.pt.md').read_text()
        self.package, self.receipt = packager.make_package(self.inputs, readme)

    def tearDown(self):
        self.temporary.cleanup()

    def make_core(self, index, core, enhanced=False, engine_override=None,
                  map_override=None, functional_engine=True):
        _, revision, transport = installer.CORE_CONFIG[core]
        native = core in installer.NATIVE_CORES
        if enhanced:
            transport = '1.2'
        commit, tree, run = f'{index:040x}', f'{index + 20:040x}', str(1000 + index)
        source = {'llapi/rtl/fixture.sv': b'module fixture; endmodule\n', 'LICENSE': b'Test fixture\n'}
        if enhanced:
            source[installer.LLAPI12_DRIVER] = (self.canonical_engine()
                                               if engine_override is None else engine_override)
            source['llapi/rtl/llapi_controller_port.sv'] = b'module llapi_controller_port; endmodule\n'
        hashes = {name: installer.sha256(data) for name, data in source.items()}
        hashes['releases/historical.rbf'] = installer.sha256(b'not a new build')
        source_inventory = hashes
        if core in ('ColecoVision', 'Atari7800'):
            source_inventory = {'source_commit': commit, 'source_tree': tree,
                                'files': {name: {'sha256': value} for name, value in hashes.items()}}
        elif native:
            source_inventory = {'source_commit': commit, 'source_tree': tree,
                                'tracked_files_sha256': hashes}
        checked_hashes = {name: hashes[name] for name in source}
        if enhanced and not functional_engine:
            checked_hashes.pop(installer.LLAPI12_DRIVER)
        if native:
            functional = {
                'transport/TRANSPORT_VALIDATION.json': encoded({
                    'status': 'PASS_SIMULATION_ONLY', 'tests': [{'status': 'PASS'}],
                    'rtl_sha256': {'fixture.sv': hashes['llapi/rtl/fixture.sv']}}),
                'native/' + ('INTV' if core == 'Intv' else 'ATARI5200') + '_VALIDATION.json': encoded({
                    'status': 'PASS_SOURCE_AND_SIMULATION_ONLY', 'tests': [{'status': 'PASS'}],
                    'source_files_sha256': checked_hashes}),
            }
        elif core in ('SNES', 'ColecoVision'):
            functional = {'functional/VALIDATION.json': encoded({
                'accepted_for_functional_review': True, 'tests': [{'passed': True}],
                'sources_sha256': checked_hashes})}
        else:
            functional = {'functional/VALIDATION.json': encoded({
                'accepted': True, 'source': commit, 'cases': [{'result': 'PASS'}],
                'constraint_selection': {'result': 'PASS'}, 'source_sha256': checked_hashes})}
        worst = {category: 0.1 for category in installer.TIMING_CATEGORIES}
        if core == 'ColecoVision':
            worst['setup'] = -0.25
        passed = all(value >= 0 for value in worst.values())
        sta = ''.join('Worst-case ' + category + ' slack is ' + str(value) + '\n'
                      for category, value in sorted(worst.items())).encode()
        sta_path = 'original-reports/output_files/' + revision + '.sta.rpt'
        reports = {sta_path: sta,
                   'compile.log': b'Quartus Prime Timing Analyzer was successful. 0 errors.\n',
                   'TIMING.json': encoded({'accepted': passed, 'worst_slack_ns': worst,
                                           'report_sha256': installer.sha256(sta)})}
        if enhanced:
            map_path = 'original-reports/output_files/' + revision + '.map.rpt'
            mapping = ('; llapi/rtl/llapi_protocol.sv ; yes ; User SystemVerilog HDL File ; /core/llapi/rtl/llapi_protocol.sv ; ;\n'
                       '; |LLAPI_Enhanced:port[0].protocol| ; 900 ; 410 ; 0 ; 0 ; 0 ; 0 ; |sys_top|emu:emu|LLAPI_Enhanced:port[0].protocol ; LLAPI_Enhanced ; work ;\n'
                       '; |LLAPI_Enhanced:port[1].protocol| ; 844 ; 410 ; 0 ; 0 ; 0 ; 0 ; |sys_top|emu:emu|LLAPI_Enhanced:port[1].protocol ; LLAPI_Enhanced ; work ;\n').encode()
            reports[map_path] = mapping if map_override is None else map_override
        # These deliberately tiny bytes are unit-test data, never public artifacts.
        rbf = ('SYNTHETIC UNIT TEST ONLY: ' + core).encode()
        build = {'schema_version': 1, 'revision': revision, 'source_commit': commit,
                 'source_tree': tree, 'trigger_sha': commit, 'run_id': run, 'run_attempt': '1',
                 'driver_version': '1.2' if transport == '1.2' else
                                   'legacy complete-report extension; protocol constants unchanged',
                 'controller_type_ids': installer.CONTROLLER_IDS, 'compile_success': True,
                 'compile_returncode': 0, 'rbf_generated': True, 'five_category_timing_passed': passed,
                 'physical_cdc_passed': False, 'stable_accepted': False, 'hardware_validation': 'pending',
                 'publication': 'not_performed', 'runtime_clock_modes_sta': 'pending',
                 'source_files_sha256': hashes,
                 'report_files_sha256': {name: installer.sha256(data) for name, data in reports.items()},
                 'original_reports': {sta_path: {'archived_as': sta_path, 'fresh': True,
                                                 'sha256': installer.sha256(sta)}},
                 'generated_rbf': {'name': revision + '.rbf', 'bytes': len(rbf), 'sha256': installer.sha256(rbf)},
                 'limitations': ['Synthetic package-installer unit-test fixture only.']}
        if not native:
            build.update(candidate_accepted=False, compile_and_timing_passed=passed,
                         physical_cdc_status='pending_full_path_all_corner_analysis')
        else:
            build['nominal_candidate_accepted'] = False
        reports.update({'BUILD.json': encoded(build), 'experimental/BUILD.json': encoded(build),
                        'experimental/' + revision + '.rbf': rbf})
        blobs = {'build_archive': packager.build_zip(reports),
                 'functional_archive': packager.build_zip(functional),
                 'source_archive': source_tar(source), 'source_inventory': encoded(source_inventory),
                 'verification': encoded({'source_commit': commit, 'source_tree': tree, 'run_id': run})}
        for role, artifact_id in [('build', index), ('functional', index + 10)]:
            data = blobs[role + '_archive']
            blobs[role + '_api'] = encoded({'id': artifact_id, 'digest': 'sha256:' + installer.sha256(data),
                                          'size_in_bytes': len(data),
                                          'workflow_run': {'id': int(run), 'head_sha': commit}})
        directory = self.root / core
        directory.mkdir(exist_ok=True)
        given = {'ready_for_experimental_handoff': True, 'source_commit': commit, 'source_tree': tree,
                 'run_id': run, 'build_artifact_id': index, 'functional_artifact_id': index + 10}
        for role, data in blobs.items():
            path = directory / packager.ROLE_NAMES[role]
            path.write_bytes(data)
            given[role] = str(path)
        self.inputs['cores'][core] = given

    @classmethod
    def previous_release_files(cls):
        if not hasattr(cls, '_previous_release'):
            archive = Path(packager.__file__).with_name('LLAPI-Controller-Profiles-Experimental-20261203.zip')
            cls._previous_release = installer.zip_files(archive.read_bytes())
        return cls._previous_release

    @classmethod
    def canonical_engine(cls):
        source = installer.tar_source_files(cls.previous_release_files()['cores/Intv/source.tar.gz'])
        engine = source[installer.LLAPI12_DRIVER]
        if installer.sha256(engine) != installer.LLAPI12_DRIVER_SHA256:
            raise AssertionError('The preserved release does not contain the reference driver')
        return engine

    def make_enhanced_package(self, **coleco_options):
        self.inputs = {'date': '20261204', 'package': installer.LLAPI12_PACKAGE, 'cores': {}}
        for index, core in enumerate(installer.LLAPI12_CORES, 1):
            self.make_core(index, core, enhanced=True,
                           **(coleco_options if core == 'ColecoVision' else {}))
        readme = Path(packager.__file__).with_name('controller_profiles_llapi12_README.pt.md').read_text()
        self.package, self.receipt = packager.make_package(self.inputs, readme)

    def seed_previous_variants(self, target):
        expected = {}
        destination = target / installer.STAGING_DESTINATION
        destination.mkdir(parents=True)
        for core, record in installer.PREVIOUS_VARIANTS.items():
            archive = self.previous_release_files()['cores/' + core + '/build.zip']
            binary = installer.zip_files(archive)['experimental/' + installer.CORE_CONFIG[core][1] + '.rbf']
            self.assertEqual(installer.sha256(binary), record['sha256'])
            (destination / record['menu_name']).write_bytes(binary)
            expected[record['menu_name']] = binary
        return expected

    def mutate(self, core, change):
        files = installer.zip_files(self.package)
        manifest = installer.json_bytes(files['MANIFEST.json'])
        entry = manifest['cores'][core]
        change(files, entry)
        manifest['files'] = {name: {'bytes': len(data), 'sha256': installer.sha256(data)}
                             for name, data in files.items() if name != 'MANIFEST.json'}
        files['MANIFEST.json'] = encoded(manifest)
        return packager.build_zip(files)

    def alter_build(self, core, change):
        def mutate(files, entry):
            path = entry['files']['build_archive']
            reports = installer.zip_files(files[path])
            change(reports)
            files[path] = packager.build_zip(reports)
            api_path = entry['files']['build_api']
            api = installer.json_bytes(files[api_path])
            api['digest'] = 'sha256:' + installer.sha256(files[path])
            api['size_in_bytes'] = len(files[path])
            files[api_path] = encoded(api)
        return self.mutate(core, mutate)

    def assert_rejected_without_outputs(self, package, text):
        target = self.root / 'rejected-output'
        with self.assertRaisesRegex(ValueError, text):
            installer.install_package(package, installer.sha256(package), target)
        self.assertFalse(target.exists(), 'validation failure wrote partial output')

    def test_six_cores_preserve_originals_and_allow_negative_slack(self):
        target = self.root / 'installed'
        result = installer.install_package(self.package, installer.sha256(self.package), target)
        self.assertEqual(len(result['cores']), 6)
        self.assertFalse(result['stable_accepted'])
        self.assertEqual(len(list((target / installer.STAGING_DESTINATION).glob('*.rbf'))), 6)
        self.assertFalse((target / installer.DESTINATION).exists())
        for core, given in self.inputs['cores'].items():
            original = Path(given['build_archive']).read_bytes()
            installed = target / str(installer.DOCS) / 'cores' / core / 'build.zip'
            self.assertEqual(installed.read_bytes(), original)
        readme = (target / str(installer.DOCS) / 'README.pt.md').read_text()
        self.assertNotIn('{{', readme)
        self.assertIn('Controller Guide ainda não está incluído', readme)

    def test_changed_original_report_rejected_after_outer_hashes_recomputed(self):
        package = self.alter_build('ColecoVision', lambda files: files.update({'compile.log': files['compile.log'] + b'changed'}))
        self.assert_rejected_without_outputs(package, 'original report changed')

    def test_missing_original_report_rejected_before_outputs(self):
        package = self.alter_build('SNES', lambda files: files.pop('TIMING.json'))
        self.assert_rejected_without_outputs(package, 'incomplete original report inventory')

    def test_rbf_tamper_rejected_even_with_recomputed_zip_digest(self):
        package = self.alter_build('NES', lambda files: files.update({'experimental/NES.rbf': b'wrong binary'}))
        self.assert_rejected_without_outputs(package, 'generated RBF hash/size mismatch')

    def test_artifact_from_other_run_rejected(self):
        def change(files, entry):
            path = entry['files']['functional_api']
            receipt = installer.json_bytes(files[path])
            receipt['workflow_run']['id'] += 1
            files[path] = encoded(receipt)
        self.assert_rejected_without_outputs(self.mutate('Intv', change), 'another source/run')

    def test_legacy_cannot_be_relabelled_as_12(self):
        package = self.mutate('Atari7800', lambda files, entry: entry.update(transport='1.2'))
        self.assert_rejected_without_outputs(package, 'incorrect core/repository/transport')

    def test_sdc_error_with_generated_rbf_rejected(self):
        package = self.alter_build('SNES', lambda files: files.update({
            'compile.log': files['compile.log'] + b'Error (332000): Read_sdc failed\n'}))
        self.assert_rejected_without_outputs(package, 'SDC flow did not finish cleanly')

    def test_source_file_omission_cannot_be_hidden_as_historical(self):
        def change(files, entry):
            source = installer.tar_source_files(files[entry['files']['source_archive']])
            source.pop('LICENSE')
            files[entry['files']['source_archive']] = source_tar(source)
            entry['excluded_source_paths'] = sorted(entry['excluded_source_paths'] + ['LICENSE'])
        self.assert_rejected_without_outputs(self.mutate('Atari5200', change), 'outside historical releases')

    def test_archive_path_traversal_rejected(self):
        files = installer.zip_files(self.package)
        files['../outside'] = b'unsafe'
        self.assert_rejected_without_outputs(packager.build_zip(files), 'unsafe relative path')

    def test_destination_symlink_rejected_before_any_installation(self):
        target, outside = self.root / 'symlink-target', self.root / 'outside'
        target.mkdir()
        outside.mkdir()
        (target / '_LLAPI Enhanced').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'destination escapes target'):
            installer.install_package(self.package, installer.sha256(self.package), target)
        self.assertFalse((target / 'docs').exists())
        self.assertEqual(list(outside.iterdir()), [])

    def test_wrong_package_hash_rejected(self):
        with self.assertRaisesRegex(ValueError, 'pinned installer'):
            installer.validate_package(self.package, '0' * 64)

    def test_pending_core_cannot_create_release_package(self):
        inputs = copy.deepcopy(self.inputs)
        inputs['cores']['SNES']['ready_for_experimental_handoff'] = False
        with self.assertRaisesRegex(ValueError, 'handoff has not been approved'):
            packager.make_package(inputs, 'fixture')

    def test_llapi12_installs_beside_unchanged_previous_variants(self):
        self.make_enhanced_package()
        target = self.root / 'both-versions'
        previous = self.seed_previous_variants(target)
        result = installer.install_package(self.package, installer.sha256(self.package), target)
        destination = target / installer.STAGING_DESTINATION
        self.assertEqual(len(list(destination.glob('*.rbf'))), 8)
        self.assertEqual(result['preserved_previous_variants'], installer.PREVIOUS_VARIANTS)
        for name, binary in previous.items():
            self.assertEqual((destination / name).read_bytes(), binary)
        for core in installer.LLAPI12_CORES:
            self.assertTrue((destination / (core + '_LLAPI12_Experimental_20261204.rbf')).is_file())
            given = self.inputs['cores'][core]
            installed = target / str(installer.LLAPI12_DOCS) / 'cores' / core / 'build.zip'
            self.assertEqual(installed.read_bytes(), Path(given['build_archive']).read_bytes())

    def test_llapi12_wrong_engine_cannot_be_packaged(self):
        with self.assertRaisesRegex(ValueError, 'not the exact Enhanced 1.2 driver'):
            self.make_enhanced_package(engine_override=b'module LLAPI_Enhanced; endmodule\n')

    def test_llapi12_unused_driver_cannot_be_packaged(self):
        with self.assertRaisesRegex(ValueError, 'not used in the synthesized netlist'):
            self.make_enhanced_package(map_override=b'; llapi/rtl/llapi_protocol.sv ; no ; User SystemVerilog HDL File ;\n')

    def test_llapi12_missing_second_engine_cannot_be_packaged(self):
        mapping = (b'; llapi/rtl/llapi_protocol.sv ; yes ; User SystemVerilog HDL File ;\n'
                   b'; |LLAPI_Enhanced:port[0].protocol| ; 900 ; 410 ; 0 ; 0 ; 0 ; 0 ; |sys_top|emu:emu|LLAPI_Enhanced:port[0].protocol ; LLAPI_Enhanced ; work ;\n')
        with self.assertRaisesRegex(ValueError, 'exactly two synthesized'):
            self.make_enhanced_package(map_override=mapping)

    def test_llapi12_untested_engine_cannot_be_packaged(self):
        with self.assertRaisesRegex(ValueError, 'functional tests did not use'):
            self.make_enhanced_package(functional_engine=False)

    def test_llapi12_cannot_overwrite_previous_filename(self):
        self.make_enhanced_package()
        def change(files, entry):
            entry['rbf']['menu_name'] = installer.PREVIOUS_VARIANTS['SNES']['menu_name']
        self.assert_rejected_without_outputs(self.mutate('SNES', change), 'RBF output identity mismatch')

    def test_llapi12_missing_previous_variant_rejected_before_outputs(self):
        self.make_enhanced_package()
        self.assert_rejected_without_outputs(self.package, 'previous experimental RBF missing or changed')

    def test_llapi12_changed_previous_variant_rejected_before_new_outputs(self):
        self.make_enhanced_package()
        target = self.root / 'changed-previous'
        previous = self.seed_previous_variants(target)
        destination = target / installer.STAGING_DESTINATION
        changed = destination / installer.PREVIOUS_VARIANTS['NES']['menu_name']
        changed.write_bytes(b'changed previous RBF')
        with self.assertRaisesRegex(ValueError, 'previous experimental RBF missing or changed'):
            installer.install_package(self.package, installer.sha256(self.package), target)
        self.assertEqual(len(list(destination.glob('*.rbf'))), 4)
        self.assertEqual(changed.read_bytes(), b'changed previous RBF')
        self.assertFalse((target / 'docs').exists())


if __name__ == '__main__':
    unittest.main()
