#!/usr/bin/env python3
"""Focused rejection and preservation checks; all binary sentinels are synthetic test data."""
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import package_console_refresh as packager


class ConsoleRefreshChecks(unittest.TestCase):
    def test_pending_handoff_cannot_create_package(self):
        given = json.loads((Path(__file__).parents[1] / 'console_refresh_inputs_SMS.pending.json').read_text())
        with self.assertRaisesRegex(ValueError, 'handoff is pending'):
            packager.make_package(given)

    def test_no_rbf_run_is_not_installable(self):
        with self.assertRaisesRegex(ValueError, 'no generated RBF'):
            installer.require_generated_rbf({'rbf_generated': False})

    def test_archive_digest_is_checked_before_parsing(self):
        with self.assertRaisesRegex(ValueError, 'pinned catalog'):
            installer.validate_package(b'synthetic corrupt archive', '0' * 64)

    def test_classic_destination_is_rejected(self):
        manifest = {'schema_version': 1, 'package': installer.PACKAGE,
                    'destination': '_LLAPI', 'driver_version': '1.2',
                    'stable_accepted': False, 'hardware_validation': 'pending'}
        data = io.BytesIO()
        with ZipFile(data, 'w') as archive:
            archive.writestr('MANIFEST.json', json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'identity/destination'):
            installer.validate_package(data.getvalue(), installer.sha256(data.getvalue()))

    def test_git_tree_uses_git_object_order_and_modes(self):
        records = {}
        with tempfile.TemporaryDirectory() as temporary:
            subprocess.run(['git', 'init', '-q', temporary], check=True)
            rows = []
            for name, mode, data in [('a.txt', '100644', b'alpha'), ('a', '100755', b'beta')]:
                blob = subprocess.check_output(['git', '-C', temporary, 'hash-object', '-w', '--stdin'], input=data).decode().strip()
                records[name] = {'mode': mode, 'git_blob_sha': blob}
                rows.append(f'{mode} blob {blob}\t{name}\0'.encode())
            gitlinks = {'optional': {'mode': '160000', 'git_commit_sha': '1' * 40}}
            rows.append(('160000 commit ' + '1' * 40 + '\toptional\0').encode())
            expected = subprocess.check_output(['git', '-C', temporary, 'mktree', '-z', '--missing'], input=b''.join(rows)).decode().strip()
        self.assertEqual(installer.source_tree_sha(records, gitlinks), expected)

    def test_collision_rejects_all_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old = root / installer.STAGING_DESTINATION / 'SMS_LLAPI12_Experimental_20261204.rbf'
            old.parent.mkdir(parents=True)
            old.write_bytes(b'old synthetic sentinel')
            doc = installer.DOCS / 'test' / 'README.pt.md'
            payloads = {doc: b'should not be written', PurePosixPath(old.relative_to(root)): b'new synthetic sentinel'}
            with self.assertRaisesRegex(ValueError, 'overwrite'):
                installer.install_payloads(payloads, root)
            self.assertFalse((root / str(doc)).exists())
            self.assertEqual(old.read_bytes(), b'old synthetic sentinel')

    def test_old_classics_enhanced_and_ntt_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            existing = {
                '_LLAPI/SMS_LLAPI_20250215.rbf': b'classic synthetic sentinel',
                '_LLAPI Enhanced/_Experimental/SNES NTT_LLAPI12_Experimental_20261204.rbf': b'NTT synthetic sentinel',
                '_LLAPI Enhanced/_Console/NeoGeo_Turbo_20261127.rbf': b'Enhanced synthetic sentinel',
            }
            for name, data in existing.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            sms = PurePosixPath(installer.STAGING_DESTINATION) / 'SMS_LLAPI12_Experimental_20261204.rbf'
            installer.install_payloads({sms: b'SMS synthetic sentinel'}, root)
            installer.install_payloads({sms: b'SMS synthetic sentinel'}, root)
            for name, data in existing.items():
                self.assertEqual((root / name).read_bytes(), data)

    def test_symlink_parent_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / 'elsewhere'
            outside.mkdir()
            (root / '_LLAPI Enhanced').symlink_to(outside, target_is_directory=True)
            path = PurePosixPath(installer.STAGING_DESTINATION) / 'SMS.rbf'
            with self.assertRaisesRegex(ValueError, 'unsafe destination parent'):
                installer.install_payloads({path: b'synthetic sentinel'}, root)
            self.assertEqual(list(outside.iterdir()), [])

    def test_direct_classic_payload_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, 'escapes console-refresh destinations'):
                installer.install_payloads({PurePosixPath('_LLAPI/SMS.rbf'): b'synthetic sentinel'}, temporary)

    def compiler_fixture(self):
        log = b'Version 17.0.2 Build 602 SJ Lite Edition\n'
        version = installer.quartus_runner.version_evidence(log.decode())
        build = {'build_image': installer.quartus_runner.BUILD_IMAGE,
                 'expected_build_image': installer.quartus_runner.BUILD_IMAGE,
                 'reported_build_image': installer.quartus_runner.BUILD_IMAGE,
                 'image_pull_returncode': 0, 'version_returncode': 0,
                 'compiler_version_passed': True, 'compiler_version': version}
        reports = {'quartus-version.log': log, 'COMPILER-VERSION.json': installer.encode_json(version)}
        return build, reports

    def test_self_consistent_wrong_compiler_image_is_rejected(self):
        build, reports = self.compiler_fixture()
        installer.verify_compiler(build, reports)
        build['build_image'] = build['expected_build_image'] = 'synthetic-wrong-image'
        with self.assertRaisesRegex(ValueError, 'reviewed Quartus'):
            installer.verify_compiler(build, reports)

    def test_original_version_log_and_version_gate_are_required(self):
        for mutation in ('log', 'gate'):
            with self.subTest(mutation=mutation):
                build, reports = self.compiler_fixture()
                if mutation == 'log':
                    reports['quartus-version.log'] = b'Version 20.1.1 Build 720 Lite Edition\n'
                else:
                    build['compiler_version_passed'] = False
                with self.assertRaisesRegex(ValueError, 'compiler version receipt'):
                    installer.verify_compiler(build, reports)

    def test_upstream_receipt_binds_six_fields_and_full_manifest_hash(self):
        manifest = {key: key for key in installer.PROVENANCE_KEYS}
        manifest['additional_review_notes'] = 'This field is intentionally outside declared_provenance'
        source = installer.encode_json(manifest)
        latest = {'manifest_sha256': installer.sha256(source),
                  'declared_provenance': {key: manifest[key] for key in installer.PROVENANCE_KEYS}}
        installer.verify_declared_provenance(latest, source, installer.sha256(source))
        latest['declared_provenance']['upstream_commit'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'provenance changed'):
            installer.verify_declared_provenance(latest, source, installer.sha256(source))

    def test_unrelated_failure_cannot_be_labeled_negative_timing(self):
        passed = {'accepted': True, 'worst_slack_ns': {'setup': 0.1}}
        with self.assertRaisesRegex(ValueError, 'no measured negative timing'):
            installer.experimental_disposition({'compile_and_timing_passed': False}, passed, passed)
        negative = {'accepted': False, 'worst_slack_ns': {'hold': -0.1},
                    'error': 'At least one reported slack or TNS is negative'}
        self.assertEqual(installer.experimental_disposition(
            {'compile_and_timing_passed': False}, negative, passed), 'diagnostic_timing_failed')


if __name__ == '__main__':
    unittest.main()
