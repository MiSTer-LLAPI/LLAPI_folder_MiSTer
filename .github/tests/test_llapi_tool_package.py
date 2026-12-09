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

    def read_sources(self):
        path = self.artifacts / 'LLAPITest-sources.tar.gz'
        with tarfile.open(fileobj=io.BytesIO(path.read_bytes())) as archive:
            return {member.name.split('/', 1)[1]: archive.extractfile(member).read()
                    for member in archive}

    def write_sources(self, sources):
        sources = dict(sources)
        sources['source_hashes.json'] = encoded({name: sha(payload) for name, payload in sources.items()
                                                if name != 'source_hashes.json'})
        (self.artifacts / 'LLAPITest-sources.tar.gz').write_bytes(tar_bytes(sources))

    def configure_experimental(self):
        sources = self.read_sources()
        (self.artifacts / self.build['rbf']).unlink()
        self.source = 'b' * 40
        self.binary = b'SYNTHETIC 1.3 RBF TEST BYTES; NEVER A RELEASE\n'
        self.driver_v13 = b'SYNTHETIC 1.3 DRIVER; NEVER A RELEASE\n'
        self.legacy_driver = b'SYNTHETIC LEGACY DRIVER; NEVER A RELEASE\n'
        patcher = mock.patch.object(pkg, 'LEGACY_DRIVER_SHA256', sha(self.legacy_driver))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.build.update(source_commit=self.source,
                          rbf='LLAPITest_' + self.source[:12] + '.rbf',
                          rbf_sha256=sha(self.binary),
                          enhanced_v13_driver_sha256=sha(self.driver_v13),
                          legacy_driver_sha256=sha(self.legacy_driver),
                          driver_versions=['legacy-josh', '1.2', '1.3-experimental'])
        (self.artifacts / self.build['rbf']).write_bytes(self.binary)
        (self.artifacts / 'source_identity.json').write_bytes(encoded(self.build))
        sources[pkg.V13_DRIVER_SOURCE] = self.driver_v13
        sources[pkg.LEGACY_DRIVER_SOURCE] = self.legacy_driver
        for name in pkg.FIRMWARE_SOURCES:
            sources[name] = ('SYNTHETIC COMPANION FIXTURE; NEVER A RELEASE: ' + name + '\n').encode()
        for constant, source in (
            ('FIRMWARE_SHA256', 'firmware/package/3.0.034.1.hex'),
            ('PROGRAMMER_SHA256', 'firmware/package/blisSTer_flash'),
            ('UPDATER_SOURCE_SHA256', 'firmware/reference/upstream-source.tar.gz'),
        ):
            patcher = mock.patch.object(pkg, constant, sha(sources[source]))
            patcher.start()
            self.addCleanup(patcher.stop)
        sources['firmware/PROVENANCE.json'] = encoded({
            'repository': 'https://github.com/MiSTer-LLAPI/blisSTer_flash',
            'commit': pkg.UPDATER_COMMIT,
            'source_archive': {'path': 'reference/upstream-source.tar.gz',
                               'sha256': pkg.UPDATER_SOURCE_SHA256}})
        sources['source_identity.json'] = encoded(self.build)
        self.write_sources(sources)
        self.archive = self.root / 'LLAPI-Tool-13-Experimental-20261205.zip'
        self.args.archive = self.archive
        self.args.source = self.source
        self.args.channel = pkg.EXPERIMENTAL_CHANNEL

    def configure_controller_lab(self, version='1.1', date='20261208', source='c' * 40):
        self.configure_experimental()
        sources = self.read_sources()
        (self.artifacts / self.build['rbf']).unlink()
        self.source = source
        self.binary = ('SYNTHETIC CONTROLLER LAB ' + version + '; NEVER A RELEASE\n').encode()
        self.build.update(project='Controller Lab', version=version,
                          source_commit=self.source,
                          rbf='Controller_Lab_' + self.source[:12] + '.rbf',
                          rbf_sha256=sha(self.binary))
        (self.artifacts / self.build['rbf']).write_bytes(self.binary)
        (self.artifacts / 'source_identity.json').write_bytes(encoded(self.build))
        sources['source_identity.json'] = encoded(self.build)
        self.write_sources(sources)
        self.archive = self.root / ('Controller-Lab-' + date + '.zip')
        self.args.archive = self.archive
        self.args.source = self.source
        self.args.date = date
        self.args.channel = pkg.LAB_CHANNEL

    def test_controller_lab_replaces_both_old_names_and_keeps_unrelated_files(self):
        self.configure_controller_lab()
        self.package()
        utilities = self.target / pkg.STAGING
        utilities.mkdir(parents=True)
        old_names = (
            'LLAPI_Tool_20261205.rbf', 'LLAPI_Tool_13_Experimental_20261205.rbf',
            'LLAPI_Laboratory_20261205.rbf', 'LLAPI_Laboratory_13_Experimental_20261208.rbf',
            'Controller_Lab_20261207.rbf',
        )
        unrelated = ('Other_Utility.rbf', 'LLAPI_Tool_Custom.rbf', 'Controller_Lab_Backup.rbf')
        for name in old_names + unrelated:
            (utilities / name).write_bytes(name.encode())
        self.install(check=True)
        self.assertEqual({p.name for p in utilities.iterdir()}, set(old_names + unrelated))
        self.assertFalse((self.target / pkg.FIRMWARE_MANIFEST).exists())
        self.install()
        self.install()  # The single-release operation is idempotent.
        self.assertEqual({p.name for p in utilities.iterdir()},
                         set(unrelated) | {'Controller_Lab_20261208.rbf'})
        self.assertEqual((utilities / 'Controller_Lab_20261208.rbf').read_bytes(), self.binary)
        for name in unrelated:
            self.assertEqual((utilities / name).read_bytes(), name.encode())
        manifest, _ = pkg.load_archive(self.archive, Path(str(self.archive) + '.sha256'))
        self.assertEqual((manifest['schema_version'], manifest['project'], manifest['version']),
                         (3, 'Controller Lab', '1.1'))
        companion = json.loads((self.target / pkg.FIRMWARE_MANIFEST).read_bytes())
        self.assertEqual(companion['project'], 'Controller Lab Firmware')
        self.assertEqual(companion['supported_core_names'], pkg.LAB_CORE_NAMES)
        self.assertEqual(companion['rbf_path'], str(pkg.FINAL / 'Controller_Lab_20261208.rbf'))
        self.assertEqual(companion['files'][companion['rbf_path']], sha(self.binary))

    def test_controller_lab_migrates_the_published_laboratory_companion(self):
        self.configure_experimental()
        self.package()
        self.install()
        utilities = self.target / pkg.STAGING
        old_name = 'LLAPI_Tool_13_Experimental_20261205.rbf'
        catalog_name = 'LLAPI_Laboratory_13_Experimental_20261205.rbf'
        (utilities / old_name).rename(utilities / catalog_name)
        bundle_path = self.target / pkg.FIRMWARE_MANIFEST
        bundle = json.loads(bundle_path.read_bytes())
        old_path = bundle['rbf_path']
        bundle['rbf_path'] = str(pkg.FINAL / catalog_name)
        bundle['files'][bundle['rbf_path']] = bundle['files'].pop(old_path)
        # The catalog-only rename changed the installer and recorded its hash.
        installer_name = 'LLAPITool/Firmware/install.py'
        installer_path = self.target / installer_name
        installer_path.write_bytes(b'SYNTHETIC PUBLISHED LABORATORY INSTALLER\n')
        bundle['files'][installer_name] = sha(installer_path.read_bytes())
        bundle_path.write_bytes(encoded(bundle))
        self.configure_controller_lab()
        self.package()
        self.install()
        self.assertEqual({p.name for p in utilities.glob('*.rbf')}, {'Controller_Lab_20261208.rbf'})
        self.assertEqual(json.loads(bundle_path.read_bytes())['project'], 'Controller Lab Firmware')
        self.assertEqual(installer_path.read_bytes(), self.read_sources()['firmware/install/install.py'])

    def test_controller_lab_requires_the_compiled_revision_and_all_drivers(self):
        self.configure_controller_lab()
        original_sources = self.read_sources()
        for changed, message in (
            ({'version': None}, 'Unexpected Controller Lab revision'),
            ({'version': '1.0'}, 'Unexpected Controller Lab revision'),
            ({'version': '1.2'}, 'Unexpected Controller Lab revision'),
            ({'version': '1.1.1 '}, 'Unexpected Controller Lab revision'),
            ({'version': '1.1.2 '}, 'Unexpected Controller Lab revision'),
            ({'version': '1.1.3'}, 'Unexpected Controller Lab revision'),
            ({'version': 1.1}, 'Unexpected Controller Lab revision'),
            ({'project': 'LLAPI Tool'}, 'Wrong or dirty compiled source'),
            ({'source_commit': 'd' * 40}, 'explicitly selected final source'),
            ({'driver_versions': ['1.2', '1.3-experimental']}, 'retain Legacy, 1.2 and 1.3'),
            ({'enhanced_v13_driver_sha256': '0' * 64}, '1.3 driver differs'),
            ({'legacy_driver_sha256': '0' * 64}, 'Legacy driver differs'),
            ({'timing_accepted': False}, 'Compilation and timing must both have passed'),
        ):
            with self.subTest(changed=changed):
                receipt = dict(self.build, **changed)
                sources = dict(original_sources, **{'source_identity.json': encoded(receipt)})
                self.write_sources(sources)
                (self.artifacts / 'source_identity.json').write_bytes(encoded(receipt))
                with self.assertRaisesRegex(ValueError, message):
                    self.package()
                self.assertFalse(self.archive.exists())

    def test_controller_lab_requires_the_actual_compiled_artifact_name(self):
        self.configure_controller_lab()
        original_rbf = self.build['rbf']
        self.build['rbf'] = 'LLAPITest_' + self.source[:12] + '.rbf'
        (self.artifacts / original_rbf).rename(self.artifacts / self.build['rbf'])
        (self.artifacts / 'source_identity.json').write_bytes(encoded(self.build))
        sources = self.read_sources()
        sources['source_identity.json'] = encoded(self.build)
        self.write_sources(sources)
        with self.assertRaisesRegex(ValueError, 'RBF differs from the original build receipt'):
            self.package()
        self.assertFalse(self.archive.exists())

    def test_controller_lab_refuses_newer_and_symlinked_entries_before_writes(self):
        self.configure_controller_lab()
        self.package()
        for case in ('newer', 'symlink'):
            with self.subTest(case=case):
                target = self.root / case
                utilities = target / pkg.STAGING
                utilities.mkdir(parents=True)
                old = utilities / 'LLAPI_Tool_20261205.rbf'
                old.write_bytes(b'old release')
                if case == 'newer':
                    (utilities / 'Controller_Lab_20261209.rbf').write_bytes(b'newer release')
                else:
                    (utilities / 'LLAPI_Laboratory_20261205.rbf').symlink_to(old)
                before = {p.name for p in utilities.iterdir()}
                with self.assertRaisesRegex(ValueError, 'unsafe/older utility replacement'):
                    pkg.install(SimpleNamespace(archive=self.archive,
                                                sha256_file=Path(str(self.archive) + '.sha256'),
                                                target=target, check_only=False))
                self.assertEqual({p.name for p in utilities.iterdir()}, before)
                self.assertEqual(old.read_bytes(), b'old release')
                self.assertFalse((target / pkg.FIRMWARE_MANIFEST).exists())

    def test_controller_lab_manual_archive_has_one_named_core_and_revision(self):
        self.configure_controller_lab()
        self.package()
        output = self.sd_package(self.root / 'Controller_Lab_MiSTer_20261208.zip')
        with ZipFile(output) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(contents['Controller_Lab_MANIFEST.json'])
        self.assertEqual((manifest['project'], manifest['version'], manifest['schema_version']),
                         ('Controller Lab', '1.1', 3))
        self.assertEqual({name for name in contents if name.endswith('.rbf')},
                         {str(pkg.FINAL / 'Controller_Lab_20261208.rbf')})
        readme = contents['Controller_Lab_README.txt'].decode()
        self.assertIn('one core with Legacy + Josh, Enhanced 1.2', readme)
        self.assertNotIn('Keep LLAPI_Tool_YYYYMMDD.rbf', readme)
        self.assertIn('previously managed by its database', readme)
        self.assertIn('LLAPI_Laboratory_13_Experimental_YYYYMMDD.rbf', readme)

    def test_controller_lab_patch_revision_preserves_compiled_identity_and_manual_zip(self):
        self.configure_controller_lab(version='1.1.1', date='20261209', source='d' * 40)
        original_artifacts = {p.relative_to(self.artifacts): p.read_bytes()
                              for p in self.artifacts.rglob('*') if p.is_file()}
        self.package()
        manifest, files = pkg.load_archive(self.archive, Path(str(self.archive) + '.sha256'))
        self.assertEqual((manifest['version'], manifest['source_commit'], manifest['menu_name']),
                         ('1.1.1', self.source, 'Controller_Lab_20261209.rbf'))
        self.assertEqual(files[pkg.BUILD_RECEIPT], original_artifacts[Path('source_identity.json')])
        self.assertEqual(pkg.source_files(files[pkg.SOURCE_ARCHIVE])['source_identity.json'],
                         original_artifacts[Path('source_identity.json')])
        self.assertEqual(files['binary/Controller_Lab_20261209.rbf'], self.binary)
        output = self.sd_package(self.root / 'Controller_Lab_MiSTer_20261209.zip')
        with ZipFile(output) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        manual = json.loads(contents['Controller_Lab_MANIFEST.json'])
        self.assertEqual((manual['schema_version'], manual['version'], manual['source_commit']),
                         (3, '1.1.1', self.source))
        self.assertEqual({name for name in contents if name.endswith('.rbf')},
                         {str(pkg.FINAL / 'Controller_Lab_20261209.rbf')})
        self.assertEqual(contents[manual['rbf_path']], self.binary)
        self.assertIn('Controller Lab 1.1.1: one core', contents['Controller_Lab_README.txt'].decode())
        self.assertEqual(set(manual['files']), set(contents) - {'Controller_Lab_MANIFEST.json'})
        for name, entry in manual['files'].items():
            self.assertEqual(entry, {'bytes': len(contents[name]), 'sha256': sha(contents[name])})
        self.assertEqual({p.relative_to(self.artifacts): p.read_bytes()
                          for p in self.artifacts.rglob('*') if p.is_file()}, original_artifacts)

    def test_controller_lab_supported_revisions_cannot_relabel_each_other(self):
        for version, date, other in (('1.1', '20261208', '1.1.1'),
                                     ('1.1', '20261208', '1.1.2'),
                                     ('1.1.1', '20261209', '1.1'),
                                     ('1.1.1', '20261209', '1.1.2'),
                                     ('1.1.2', '20261209', '1.1'),
                                     ('1.1.2', '20261209', '1.1.1')):
            with self.subTest(version=version, relabelled=other):
                self.configure_controller_lab(version=version, date=date)
                self.archive = self.root / (version + '-as-' + other) / self.archive.name
                self.args.archive = self.archive
                self.package()
                # Even a recomputed outer ZIP digest cannot make an allowed
                # version label describe a different original compiled receipt.
                self.rewrite_zip(lambda entries: [
                    (member, encoded(dict(json.loads(data), version=other))
                     if member.filename == 'MANIFEST.json' else data)
                    for member, data in entries])
                with self.assertRaisesRegex(ValueError, 'Compiled Controller Lab revision differs'):
                    self.install(check=True)
                self.assertFalse(self.target.exists())

    def test_controller_lab_same_day_patch_requires_fresh_outputs_and_staging(self):
        self.configure_controller_lab(version='1.1.1', date='20261209', source='d' * 40)
        self.package()
        self.install()
        old_archive = self.archive
        old_checksum = Path(str(old_archive) + '.sha256')
        old_manual = self.sd_package(self.root / '1.1.1' / 'Controller_Lab_MiSTer_20261209.zip')
        historical_outputs = {path: path.read_bytes() for path in (
            old_archive, old_checksum, old_manual, Path(str(old_manual) + '.sha256'))}
        installed_before = {path.relative_to(self.target): path.read_bytes()
                            for path in self.target.rglob('*') if path.is_file()}

        self.configure_controller_lab(version='1.1.2', date='20261209', source='e' * 40)
        original_artifacts = {path.relative_to(self.artifacts): path.read_bytes()
                              for path in self.artifacts.rglob('*') if path.is_file()}
        # A patch on the same day must not rewrite the previous reviewed ZIP.
        with self.assertRaisesRegex(ValueError, 'Preserve the existing'):
            self.package()
        self.archive = self.root / 'Controller-Lab-1.1.2-20261209.zip'
        self.args.archive = self.archive
        self.package()
        manifest, files = pkg.load_archive(self.archive, Path(str(self.archive) + '.sha256'))
        self.assertEqual((manifest['version'], manifest['source_commit'], manifest['menu_name']),
                         ('1.1.2', self.source, 'Controller_Lab_20261209.rbf'))
        self.assertEqual(files[pkg.BUILD_RECEIPT], original_artifacts[Path('source_identity.json')])
        self.assertEqual(pkg.source_files(files[pkg.SOURCE_ARCHIVE])['source_identity.json'],
                         original_artifacts[Path('source_identity.json')])
        self.assertEqual(files['binary/Controller_Lab_20261209.rbf'], self.binary)

        # Existing same-name RBFs still require identical bytes, even when the
        # new package has a supported later revision and valid source evidence.
        for check in (True, False):
            with self.subTest(check_only=check):
                with self.assertRaisesRegex(ValueError, 'Different release content'):
                    self.install(check=check)
                self.assertEqual({path.relative_to(self.target): path.read_bytes()
                                  for path in self.target.rglob('*') if path.is_file()},
                                 installed_before)

        self.target = self.root / 'fresh-1.1.2-distribution'
        self.install(check=True)
        self.assertFalse(self.target.exists())
        self.install()
        self.install()
        self.assertEqual({path.name for path in (self.target / pkg.STAGING).glob('*.rbf')},
                         {'Controller_Lab_20261209.rbf'})
        companion = json.loads((self.target / pkg.FIRMWARE_MANIFEST).read_bytes())
        self.assertEqual(companion['source_commit'], self.source)
        self.assertEqual(companion['files'][companion['rbf_path']], sha(self.binary))
        self.assertEqual((self.target / pkg.documentation_path(manifest) / 'MANIFEST.json').read_bytes(),
                         pkg.json_bytes(manifest))

        with self.assertRaisesRegex(ValueError, 'Preserve the existing'):
            self.sd_package(old_manual)
        output = self.sd_package(self.root / '1.1.2' / 'Controller_Lab_MiSTer_20261209.zip')
        with ZipFile(output) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        manual = json.loads(contents['Controller_Lab_MANIFEST.json'])
        self.assertEqual((manual['schema_version'], manual['version'], manual['source_commit']),
                         (3, '1.1.2', self.source))
        self.assertEqual({name for name in contents if name.endswith('.rbf')},
                         {str(pkg.FINAL / 'Controller_Lab_20261209.rbf')})
        self.assertEqual(contents[manual['rbf_path']], self.binary)
        self.assertIn('Controller Lab 1.1.2: one core', contents['Controller_Lab_README.txt'].decode())
        self.assertEqual(set(manual['files']), set(contents) - {'Controller_Lab_MANIFEST.json'})
        for name, entry in manual['files'].items():
            self.assertEqual(entry, {'bytes': len(contents[name]), 'sha256': sha(contents[name])})
        self.assertEqual({path.relative_to(self.artifacts): path.read_bytes()
                          for path in self.artifacts.rglob('*') if path.is_file()}, original_artifacts)
        self.assertEqual({path: path.read_bytes() for path in historical_outputs}, historical_outputs)
        historical, _ = pkg.load_archive(old_archive, old_checksum)
        self.assertEqual(historical['version'], '1.1.1')

    def test_controller_lab_patch_upgrade_keeps_old_release_until_verified_install(self):
        self.configure_controller_lab()
        self.package()
        old_archive = self.archive
        old_archive_bytes = old_archive.read_bytes()
        self.install()
        old_rbf = self.target / pkg.STAGING / 'Controller_Lab_20261208.rbf'
        old_binary = old_rbf.read_bytes()
        old_manifest = json.loads((self.target / pkg.FIRMWARE_MANIFEST).read_bytes())

        self.configure_controller_lab(version='1.1.1', date='20261209', source='d' * 40)
        self.package()
        self.install(check=True)
        self.assertEqual(old_rbf.read_bytes(), old_binary)
        self.assertEqual(json.loads((self.target / pkg.FIRMWARE_MANIFEST).read_bytes()), old_manifest)
        self.assertFalse((self.target / pkg.STAGING / 'Controller_Lab_20261209.rbf').exists())
        self.install()
        self.install()
        self.assertEqual({p.name for p in (self.target / pkg.STAGING).glob('*.rbf')},
                         {'Controller_Lab_20261209.rbf'})
        self.assertEqual((self.target / pkg.STAGING / 'Controller_Lab_20261209.rbf').read_bytes(), self.binary)
        companion = json.loads((self.target / pkg.FIRMWARE_MANIFEST).read_bytes())
        self.assertEqual(companion['source_commit'], self.source)
        self.assertEqual(companion['files'][companion['rbf_path']], sha(self.binary))
        self.assertEqual(old_archive.read_bytes(), old_archive_bytes)
        historical, _ = pkg.load_archive(old_archive, Path(str(old_archive) + '.sha256'))
        self.assertEqual(historical['version'], '1.1')

    def test_reference_and_experimental_install_in_either_order(self):
        self.package()
        reference_archive = self.archive
        reference_binary = self.binary
        reference_bytes = reference_archive.read_bytes()
        reference_manifest, _ = pkg.load_archive(reference_archive, Path(str(reference_archive) + '.sha256'))
        self.assertEqual(reference_manifest['schema_version'], 1)
        self.assertNotIn('channel', reference_manifest)
        self.configure_experimental()
        self.package()
        experimental_manifest, _ = pkg.load_archive(self.archive, Path(str(self.archive) + '.sha256'))
        self.assertEqual(experimental_manifest['schema_version'], 2)
        self.assertEqual(experimental_manifest['channel'], 'llapi13_experimental')
        for index, order in enumerate(((reference_archive, self.archive), (self.archive, reference_archive))):
            with self.subTest(order=[path.name for path in order]):
                target = self.root / ('install-order-' + str(index))
                utilities = target / pkg.STAGING
                utilities.mkdir(parents=True)
                old_reference = utilities / 'LLAPI_Tool_20261204.rbf'
                old_reference.write_bytes(b'old reference')
                old_experiment = utilities / 'LLAPI_Tool_13_Experimental_20261204.rbf'
                old_experiment.write_bytes(b'old experiment')
                other = utilities / 'Other_Utility.rbf'
                other.write_bytes(b'unrelated utility')
                with redirect_stdout(io.StringIO()):
                    for archive in order + order:
                        pkg.install(SimpleNamespace(archive=archive, sha256_file=Path(str(archive) + '.sha256'),
                                                    target=target, check_only=False))
                self.assertEqual((utilities / 'LLAPI_Tool_20261205.rbf').read_bytes(), reference_binary)
                self.assertEqual((utilities / 'LLAPI_Tool_13_Experimental_20261205.rbf').read_bytes(), self.binary)
                self.assertFalse(old_reference.exists())
                self.assertFalse(old_experiment.exists())
                self.assertEqual(other.read_bytes(), b'unrelated utility')
                self.assertTrue((target / pkg.documentation_path(reference_manifest) / 'MANIFEST.json').is_file())
                self.assertTrue((target / pkg.documentation_path(experimental_manifest) / 'MANIFEST.json').is_file())
        self.assertEqual(reference_archive.read_bytes(), reference_bytes)

    def test_experimental_receipts_require_all_three_preserved_drivers(self):
        self.configure_experimental()
        original_sources = self.read_sources()
        for changed, source_changes, message in (
            ({'driver_versions': ['legacy-josh', '1.3-experimental']}, {}, 'retain Legacy, 1.2 and 1.3'),
            ({'enhanced_v13_driver_sha256': None}, {}, '1.3 driver differs'),
            ({'enhanced_v13_driver_sha256': '0' * 64}, {}, '1.3 driver differs'),
            ({}, {pkg.V13_DRIVER_SOURCE: None}, '1.3 driver differs'),
            ({}, {pkg.V13_DRIVER_SOURCE: b'changed 1.3 driver'}, '1.3 driver differs'),
            ({'legacy_driver_sha256': '0' * 64}, {}, 'Legacy driver differs'),
            ({}, {pkg.LEGACY_DRIVER_SOURCE: None}, 'Legacy driver differs'),
            ({}, {pkg.LEGACY_DRIVER_SOURCE: b'changed legacy driver'}, 'Legacy driver differs'),
        ):
            with self.subTest(changed=changed, sources=source_changes):
                receipt = dict(self.build, **changed)
                sources = dict(original_sources, **{'source_identity.json': encoded(receipt)})
                for name, value in source_changes.items():
                    if value is None:
                        sources.pop(name)
                    else:
                        sources[name] = value
                self.write_sources(sources)
                (self.artifacts / 'source_identity.json').write_bytes(encoded(receipt))
                with self.assertRaisesRegex(ValueError, message):
                    self.package()
                self.assertFalse(self.archive.exists())
                self.assertFalse(Path(str(self.archive) + '.sha256').exists())

    def test_experimental_build_cannot_replace_reference_channel(self):
        self.configure_experimental()
        self.args.channel = pkg.DEFAULT_CHANNEL
        with self.assertRaisesRegex(ValueError, 'requires the separate experimental channel'):
            self.package()
        self.assertFalse(self.archive.exists())

    def test_experimental_channel_and_menu_paths_are_strict(self):
        self.configure_experimental()
        self.package()
        original = self.archive.read_bytes()
        for update in ({'channel': '../escape'}, {'channel': ['llapi13_experimental']},
                       {'channel': 'llapi12'}, {'schema_version': 1}, {'schema_version': True},
                       {'menu_name': 'LLAPI_Tool_20261205.rbf'},
                       {'menu_name': '../LLAPI_Tool_13_Experimental_20261205.rbf'}):
            with self.subTest(update=update):
                self.archive.write_bytes(original)
                self.rewrite_zip(lambda entries: [
                    (member, encoded(dict(json.loads(data), **update))
                     if member.filename == 'MANIFEST.json' else data) for member, data in entries])
                with self.assertRaises(ValueError):
                    self.install()
                self.assertFalse(self.target.exists())

    def test_experimental_conflict_and_downgrade_leave_reference_untouched(self):
        self.configure_experimental()
        self.package()
        utilities = self.target / pkg.STAGING
        utilities.mkdir(parents=True)
        reference = utilities / 'LLAPI_Tool_20261206.rbf'
        reference.write_bytes(b'reviewed reference must survive')
        conflict = utilities / 'LLAPI_Tool_13_Experimental_20261205.rbf'
        conflict.write_bytes(b'different reviewed experiment')
        with self.assertRaisesRegex(ValueError, 'Different release content'):
            self.install()
        self.assertEqual(conflict.read_bytes(), b'different reviewed experiment')
        self.assertEqual(reference.read_bytes(), b'reviewed reference must survive')
        self.assertFalse((self.target / 'docs').exists())
        conflict.unlink()
        newer = utilities / 'LLAPI_Tool_13_Experimental_20261206.rbf'
        newer.write_bytes(b'newer reviewed experiment')
        with self.assertRaisesRegex(ValueError, 'unsafe/older utility replacement'):
            self.install()
        self.assertEqual(newer.read_bytes(), b'newer reviewed experiment')
        self.assertEqual(reference.read_bytes(), b'reviewed reference must survive')
        self.assertFalse((self.target / 'docs').exists())

    def test_experimental_manual_zip_preserves_reference_files_and_metadata(self):
        self.package()
        reference_zip = self.sd_package()
        with ZipFile(reference_zip) as archive:
            reference = {name: archive.read(name) for name in archive.namelist()}
        self.configure_experimental()
        self.package()
        output = self.root / 'LLAPI_Tool_13_Experimental_MiSTer_20261205.zip'
        self.sd_package(output)
        with ZipFile(output) as archive:
            experiment = {name: archive.read(name) for name in archive.namelist()}
        self.assertTrue(set(reference).isdisjoint(experiment))
        manifest_name = 'LLAPI_Tool_13_Experimental_MANIFEST.json'
        manifest = json.loads(experiment[manifest_name])
        self.assertEqual(manifest['channel'], 'llapi13_experimental')
        self.assertEqual(manifest['schema_version'], 2)
        self.assertEqual(set(manifest['files']), set(experiment) - {manifest_name})
        for name, value in manifest['files'].items():
            self.assertEqual(value, {'bytes': len(experiment[name]), 'sha256': sha(experiment[name])})
        self.assertEqual(experiment[manifest['rbf_path']], self.binary)
        readme = experiment['LLAPI_Tool_13_Experimental_README.txt'].decode()
        self.assertIn('Keep LLAPI_Tool_YYYYMMDD.rbf', readme)
        self.assertIn('older LLAPI_Tool_13_Experimental_YYYYMMDD.rbf', readme)
        companion = json.loads(experiment['LLAPITool/Firmware/manifest.json'])
        self.assertEqual(companion['default_mode'], 'check-only')
        self.assertEqual(companion['supported_core_names'], ['LLAPI Tool', 'BlisSTerUpdater'])
        self.assertEqual(companion['source_commit'], self.source)
        self.assertEqual(companion['files'][manifest['rbf_path']], sha(self.binary))
        for name, digest in companion['files'].items():
            self.assertEqual(sha(experiment[name]), digest)
        for index, order in enumerate(((reference_zip, output), (output, reference_zip))):
            target = self.root / ('manual-order-' + str(index))
            for path in order:
                with ZipFile(path) as archive:
                    archive.extractall(target)
            for name, payload in {**reference, **experiment}.items():
                self.assertEqual((target / name).read_bytes(), payload)

    def test_experimental_firmware_pins_and_provenance_cannot_be_substituted(self):
        self.configure_experimental()
        original_sources = self.read_sources()
        for name, payload, message in (
            ('firmware/package/3.0.034.1.hex', b'other firmware', 'firmware/programmer pins differ'),
            ('firmware/package/blisSTer_flash', b'other programmer', 'firmware/programmer pins differ'),
            ('firmware/reference/upstream-source.tar.gz', b'other sources', 'source provenance differs'),
            ('firmware/PROVENANCE.json', encoded({'commit': 'c' * 40}), 'source provenance differs'),
        ):
            with self.subTest(name=name):
                sources = dict(original_sources, **{name: payload})
                self.write_sources(sources)
                with self.assertRaisesRegex(ValueError, message):
                    self.package()
                self.assertFalse(self.archive.exists())

    def test_runtime_tamper_cannot_hide_behind_updated_outer_hashes(self):
        self.configure_experimental()
        self.package()
        def tamper(entries):
            runtime_name = 'runtime/Scripts/llapi_tool_firmware_install.sh'
            payload = b'changed helper launcher'
            changed = []
            for member, data in entries:
                if member.filename == runtime_name:
                    data = payload
                elif member.filename == 'MANIFEST.json':
                    manifest = json.loads(data)
                    manifest['files'][runtime_name] = {'bytes': len(payload), 'sha256': sha(payload)}
                    data = encoded(manifest)
                changed.append((member, data))
            return changed
        self.rewrite_zip(tamper)
        with self.assertRaisesRegex(ValueError, 'Firmware runtime differs'):
            self.install()
        self.assertFalse(self.target.exists())

    def test_managed_companion_upgrade_preserves_reference_and_user_edits_are_rejected(self):
        self.configure_experimental()
        self.package()
        self.install()
        reference = self.target / pkg.STAGING / 'LLAPI_Tool_20261205.rbf'
        reference.write_bytes(b'preserved original 1.2 RBF')
        sources = self.read_sources()
        helper_source = 'firmware/host/blisster_updater.py'
        old_helper = sources[helper_source]
        new_helper = old_helper + b'new reviewed test helper revision\n'
        sources[helper_source] = new_helper
        self.write_sources(sources)
        self.args.date = '20261206'
        self.archive = self.root / 'LLAPI-Tool-13-Experimental-20261206.zip'
        self.args.archive = self.archive
        self.package()
        helper = self.target / pkg.FIRMWARE_SOURCES[helper_source]
        helper.write_bytes(b'user-edited helper')
        with self.assertRaisesRegex(ValueError, 'runtime was edited'):
            self.install()
        self.assertEqual(helper.read_bytes(), b'user-edited helper')
        self.assertFalse((self.target / pkg.STAGING / 'LLAPI_Tool_13_Experimental_20261206.rbf').exists())
        helper.write_bytes(old_helper)
        self.install()
        self.assertEqual(helper.read_bytes(), new_helper)
        self.assertEqual(reference.read_bytes(), b'preserved original 1.2 RBF')
        self.assertFalse((self.target / pkg.STAGING / 'LLAPI_Tool_13_Experimental_20261205.rbf').exists())
        self.assertTrue((self.target / pkg.STAGING / 'LLAPI_Tool_13_Experimental_20261206.rbf').exists())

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
