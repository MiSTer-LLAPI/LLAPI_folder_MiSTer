"""Offline publication-gate tests; every compiler artifact here is synthetic."""
from contextlib import redirect_stdout
from copy import deepcopy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import warnings
from zipfile import ZipFile, ZipInfo

SCRIPT = Path(__file__).resolve().parents[1] / 'llapi_tool_package.py'
spec = importlib.util.spec_from_file_location('llapi_tool_package', SCRIPT)
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data, indent=2, allow_nan=False) + '\n').encode()


def report_fixture():
    categories = ('setup', 'hold', 'recovery', 'removal', 'minimum pulse width')
    lines = ['Worst-case ' + kind + ' slack is 0.125' for kind in categories]
    lines.append('; Multicorner Timing Analysis Summary ;')
    for corner in ('Slow 1100mV 100C Model', 'Slow 1100mV -40C Model', 'Fast 1100mV -40C Model'):
        for kind in categories:
            lines += ['; ' + corner + ' ' + kind.title() + ' Summary ;',
                      '; Clock ; Slack ; End Point TNS ;', '; clk ; 0.125 ; 0.000 ;']
    return ('\n'.join(lines) + '\n').encode()


def tar_bytes(files):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w:gz') as archive:
        for name, payload in sorted(files.items()):
            info = tarfile.TarInfo('LLAPITest/' + name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return stream.getvalue()


class ToolPackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.artifacts = self.root / 'artifacts'
        self.artifacts.mkdir()
        self.archive = self.root / 'LLAPI-Tool-20261205.zip'
        self.target = self.root / 'distribution'
        self.driver = b'SYNTHETIC TEST DRIVER; NEVER A RELEASE\n'
        # This substitutes only the trust-anchor fixture, not any validation
        # branch. The production pin remains a fixed released-driver SHA-256.
        patcher = mock.patch.object(pkg, 'DRIVER_SHA256', sha(self.driver))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.source = 'a' * 40
        self.binary = b'SYNTHETIC RBF TEST BYTES\n'
        self.version = 'Quartus Prime Shell\nVersion 20.1.1 Build 720 11/11/2020 SJ Lite Edition'
        self.build = {
            'project': 'LLAPI Test', 'source_commit': self.source, 'source_dirty': False,
            'physical_hardware_validated': False, 'experimental': True,
            'template_commit': pkg.TEMPLATE_COMMIT, 'enhanced_driver_sha256': sha(self.driver),
            'compile_exit': 0, 'timing_exit': 0, 'timing_accepted': True,
            'rbf': 'LLAPITest_' + self.source[:12] + '.rbf',
            'rbf_sha256': sha(self.binary), 'quartus_actual': self.version,
        }
        raw = report_fixture()
        timing = pkg.parse_timing(raw.decode())
        timing.update(report='LLAPITest.sta.rpt', report_sha256=sha(raw))
        values = {'source_identity.json': encoded(self.build), 'timing-summary.json': encoded(timing),
                  self.build['rbf']: self.binary, 'compile.log': b'synthetic compile success\n',
                  'timing.log': b'synthetic STA success\n', 'quartus-version.txt': self.version.encode(),
                  'reports/LLAPITest.sta.rpt': raw}
        sources = {name: ('synthetic source: ' + name + '\n').encode() for name in pkg.REQUIRED_SOURCES}
        sources['rtl/llapi_enhanced.sv'] = self.driver
        sources['source_identity.json'] = values['source_identity.json']
        sources['source_hashes.json'] = encoded({name: sha(payload) for name, payload in sources.items()})
        values['LLAPITest-sources.tar.gz'] = tar_bytes(sources)
        for name, payload in values.items():
            path = self.artifacts / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        self.args = SimpleNamespace(artifacts=self.artifacts, source=self.source,
                                    source_repository='example/LLAPI-Tool', date='20261205', archive=self.archive)

    def package(self):
        with redirect_stdout(io.StringIO()):
            pkg.package(self.args)

    def install(self, check=False):
        with redirect_stdout(io.StringIO()):
            pkg.install(SimpleNamespace(archive=self.archive, sha256_file=Path(str(self.archive)+'.sha256'),
                                        target=self.target, check_only=check))

    def sd_package(self, output=None):
        output = output or self.root / 'LLAPI_Tool_MiSTer_20261205.zip'
        with redirect_stdout(io.StringIO()):
            pkg.sd_package(SimpleNamespace(archive=self.archive,
                                           sha256_file=Path(str(self.archive)+'.sha256'), output=output))
        return output

    def rewrite_zip(self, transform):
        with ZipFile(self.archive) as source:
            entries = [(member, source.read(member)) for member in source.infolist()]
        entries = transform(entries)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with ZipFile(self.archive, 'w') as destination:
                for member, data in entries:
                    destination.writestr(member, data)
        Path(str(self.archive)+'.sha256').write_text(sha(self.archive.read_bytes())+'  '+self.archive.name+'\n')

    def test_install_idempotence_upgrade_and_exact_final_location(self):
        self.package()
        utilities = self.target / pkg.STAGING
        utilities.mkdir(parents=True)
        older = utilities / 'LLAPI_Tool_20261204.rbf'
        older.write_bytes(b'old tool')
        other = utilities / 'Other_Utility.rbf'
        other.write_bytes(b'preserve this unrelated utility')
        self.install()
        self.install()
        installed = utilities / 'LLAPI_Tool_20261205.rbf'
        self.assertEqual(installed.read_bytes(), self.binary)
        self.assertFalse(older.exists())
        self.assertEqual(other.read_bytes(), b'preserve this unrelated utility')
        self.assertEqual(len(list(utilities.glob('LLAPI_Tool_*.rbf'))), 1)
        evidence = self.target / pkg.DOCS / ('20261205-' + self.source[:12])
        self.assertTrue((evidence / pkg.SOURCE_ARCHIVE).is_file())
        self.assertEqual((evidence / pkg.BUILD_RECEIPT).read_bytes(), encoded(self.build))
        (self.target / '_LLAPI Enhanced').rename(self.target / '_SNAC+LLAPI Enhanced')
        self.assertEqual((self.target / pkg.FINAL / installed.name).read_bytes(), self.binary)
        with self.assertRaisesRegex(ValueError, 'before.*renames'):
            self.install()

    def test_check_only_writes_nothing(self):
        self.package()
        self.install(check=True)
        self.assertFalse(self.target.exists())

    def test_manual_zip_extracts_at_sd_root_with_complete_manifest_and_evidence(self):
        simulation = self.artifacts / 'simulation'
        simulation.mkdir()
        evidence = {'diagnostic.log': b'SYNTHETIC diagnostic evidence\n',
                    'enhanced-regression.log': b'SYNTHETIC regression evidence\n',
                    'validation.json': encoded({'fixture': True, 'not_real_hardware': True})}
        for name, payload in evidence.items():
            (simulation / name).write_bytes(payload)
        self.package()
        original_package = self.archive.read_bytes()
        manual = self.sd_package()
        self.assertEqual(self.archive.read_bytes(), original_package)
        with ZipFile(manual) as archive:
            names = archive.namelist()
            self.assertEqual(len(names), len(set(names)))
            self.assertFalse(any(name.startswith(('_LLAPI Enhanced/', 'binary/')) for name in names))
            manifest = json.loads(archive.read('LLAPI_Tool_MANIFEST.json'))
            self.assertEqual(manifest['layout'], 'mister-sd-root')
            self.assertEqual(manifest['source_commit'], self.source)
            self.assertEqual(manifest['hardware_validation'], 'pending')
            self.assertEqual(manifest['updater_package']['sha256'], sha(original_package))
            self.assertEqual(set(manifest['files']), set(names)-{'LLAPI_Tool_MANIFEST.json'})
            for name, entry in manifest['files'].items():
                payload = archive.read(name)
                self.assertEqual(entry, {'bytes': len(payload), 'sha256': sha(payload)})
            installed = self.root / 'sd-card'
            archive.extractall(installed)
        self.assertEqual((installed / '_SNAC+LLAPI Enhanced/_Utilities/LLAPI_Tool_20261205.rbf').read_bytes(), self.binary)
        self.assertEqual(manifest['rbf_path'], '_SNAC+LLAPI Enhanced/_Utilities/LLAPI_Tool_20261205.rbf')
        documentation = installed / 'docs/LLAPI-Tool' / ('20261205-'+self.source[:12])
        for name, payload in evidence.items():
            self.assertEqual((documentation / 'evidence/simulation' / name).read_bytes(), payload)
        self.assertEqual((documentation / pkg.BUILD_RECEIPT).read_bytes(), encoded(self.build))
        self.assertTrue((documentation / pkg.SOURCE_ARCHIVE).is_file())
        for name in pkg.LICENSES:
            self.assertTrue((documentation / 'licenses' / name).is_file())
        self.assertIn('root of the MiSTer SD card', (installed / 'LLAPI_Tool_README.txt').read_text())
        self.assertIn('validation remains pending', (installed / 'LLAPI_Tool_README.txt').read_text())
        checksum = Path(str(manual)+'.sha256').read_text().split()
        self.assertEqual(checksum, [sha(manual.read_bytes()), manual.name])

    def test_manual_package_refuses_bad_input_before_output(self):
        self.package()
        checksum = Path(str(self.archive)+'.sha256')
        checksum.write_text('0'*64+'  '+self.archive.name+'\n')
        output = self.root / 'LLAPI_Tool_MiSTer_20261205.zip'
        with self.assertRaisesRegex(ValueError, 'Package checksum'):
            self.sd_package(output)
        self.assertFalse(output.exists())
        self.assertFalse(Path(str(output)+'.sha256').exists())

    def test_manual_package_preserves_existing_output_and_checks_name(self):
        self.package()
        wrong_name = self.root / 'LLAPI-Tool-20261205.zip.manual'
        with self.assertRaisesRegex(ValueError, 'manual-install ZIP name'):
            self.sd_package(wrong_name)
        self.assertFalse(wrong_name.exists())
        output = self.root / 'LLAPI_Tool_MiSTer_20261205.zip'
        output.write_bytes(b'preserve reviewed manual ZIP')
        with self.assertRaisesRegex(ValueError, 'Preserve the existing'):
            self.sd_package(output)
        self.assertEqual(output.read_bytes(), b'preserve reviewed manual ZIP')

    def test_wrong_final_source_does_not_create_package(self):
        self.args.source = 'b' * 40
        with self.assertRaisesRegex(ValueError, 'explicitly selected final source'):
            self.package()
        self.assertFalse(self.archive.exists())

    def test_failed_or_unqualified_receipts_are_rejected(self):
        receipt = self.artifacts / 'source_identity.json'
        for key, value, message in (
            ('compile_exit', 1, 'Compilation and timing'), ('timing_exit', 1, 'Compilation and timing'),
            ('compile_exit', False, 'Compilation and timing'), ('timing_accepted', False, 'Compilation and timing'),
            ('source_dirty', True, 'dirty compiled source'),
            ('physical_hardware_validated', True, 'pending hardware validation'),
            ('enhanced_driver_sha256', '0'*64, 'Source pins'),
        ):
            with self.subTest(key=key, value=value):
                changed = dict(self.build, **{key: value})
                receipt.write_bytes(encoded(changed))
                with self.assertRaisesRegex(ValueError, message):
                    self.package()
                self.assertFalse(self.archive.exists())
        receipt.write_bytes(encoded(self.build))

    def test_changed_binary_and_additional_stale_binary_are_rejected(self):
        binary = self.artifacts / self.build['rbf']
        binary.write_bytes(b'not the compiled bytes')
        with self.assertRaisesRegex(ValueError, 'RBF differs'):
            self.package()
        binary.write_bytes(self.binary)
        (self.artifacts / 'older.rbf').write_bytes(b'old')
        with self.assertRaisesRegex(ValueError, 'Stale or extra RBF'):
            self.package()

    def test_negative_or_missing_raw_corner_rejected_even_with_forged_pass_summary(self):
        report = self.artifacts / 'reports/LLAPITest.sta.rpt'
        receipt = self.artifacts / 'timing-summary.json'
        original = report_fixture()
        for raw in (original.replace(b'; clk ; 0.125 ;', b'; clk ; -0.001 ;', 1),
                    original.split(b'; Fast 1100mV')[0]):
            with self.subTest(raw=raw[-40:]):
                report.write_bytes(raw)
                timing = pkg.parse_timing(original.decode())
                timing.update(report='LLAPITest.sta.rpt', report_sha256=sha(raw))
                receipt.write_bytes(encoded(timing))
                with self.assertRaisesRegex(ValueError, 'Original multicorner report failed'):
                    self.package()

    def test_timing_report_hash_mismatch(self):
        report = self.artifacts / 'reports/LLAPITest.sta.rpt'
        report.write_bytes(report.read_bytes() + b'altered\n')
        with self.assertRaisesRegex(ValueError, 'Timing report hash mismatch'):
            self.package()

    def test_zip_duplicate_and_path_traversal_are_rejected_before_writes(self):
        self.package()
        original = self.archive.read_bytes()
        for member in ('../escape', '/absolute', 'binary\\escape', 'MANIFEST.json'):
            with self.subTest(member=member):
                self.archive.write_bytes(original)
                self.rewrite_zip(lambda entries: entries + [(ZipInfo(member), b'bad')])
                with self.assertRaises(ValueError):
                    self.install()
                self.assertFalse(self.target.exists())

    def test_zip_symlink_and_payload_tamper_are_rejected(self):
        self.package()
        original = self.archive.read_bytes()
        info = ZipInfo('documents/link')
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.rewrite_zip(lambda entries: entries + [(info, b'/tmp/escape')])
        with self.assertRaisesRegex(ValueError, 'nonregular ZIP'):
            self.install()
        self.archive.write_bytes(original)
        self.rewrite_zip(lambda entries: [(member, b'tampered' if member.filename.startswith('binary/') else data)
                                          for member, data in entries])
        with self.assertRaisesRegex(ValueError, 'hash/size mismatch'):
            self.install()
        self.assertFalse(self.target.exists())

    def test_outer_checksum_and_output_conflict(self):
        self.package()
        checksum = Path(str(self.archive)+'.sha256')
        original = checksum.read_text()
        checksum.write_text('0'*64+'  '+self.archive.name+'\n')
        with self.assertRaisesRegex(ValueError, 'Package checksum'):
            self.install()
        checksum.write_text(original)
        utility = self.target / pkg.STAGING / 'LLAPI_Tool_20261205.rbf'
        utility.parent.mkdir(parents=True)
        utility.write_bytes(b'other reviewed content')
        with self.assertRaisesRegex(ValueError, 'Different release content'):
            self.install()
        self.assertEqual(utility.read_bytes(), b'other reviewed content')
        self.assertFalse((self.target / 'docs').exists())

    def test_output_symlink_and_source_manifest_tamper(self):
        self.package()
        self.target.mkdir()
        outside = self.root / 'outside'
        outside.mkdir()
        (self.target / '_LLAPI Enhanced').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(list(outside.iterdir()), [])
        self.archive.unlink()
        Path(str(self.archive)+'.sha256').unlink()
        source = self.artifacts / 'LLAPITest-sources.tar.gz'
        with tarfile.open(fileobj=io.BytesIO(source.read_bytes())) as archive:
            files = {member.name.split('/',1)[1]: archive.extractfile(member).read() for member in archive}
        files['LLAPITest.sv'] += b'tampered HDL\n'
        source.write_bytes(tar_bytes(files))
        with self.assertRaisesRegex(ValueError, 'Source hash mismatch'):
            self.package()

    def test_source_receipt_from_another_build_is_rejected(self):
        source = self.artifacts / 'LLAPITest-sources.tar.gz'
        with tarfile.open(fileobj=io.BytesIO(source.read_bytes())) as archive:
            files = {member.name.split('/',1)[1]: archive.extractfile(member).read() for member in archive}
        files['source_identity.json'] = encoded(dict(self.build, source_commit='b'*40))
        files['source_hashes.json'] = encoded({name: sha(payload) for name,payload in files.items()
                                             if name != 'source_hashes.json'})
        source.write_bytes(tar_bytes(files))
        with self.assertRaisesRegex(ValueError, 'another build'):
            self.package()


if __name__ == '__main__':
    unittest.main()
