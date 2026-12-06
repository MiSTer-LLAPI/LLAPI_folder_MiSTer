# SPDX-License-Identifier: GPL-3.0-or-later
"""Focused checks of the real, qualified ZIP transport; never execute its contents."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

REPOSITORY = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('llapi_asset_assembler', REPOSITORY / '.github/assemble_llapi_tool_assets.py')
assets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assets)


class AssetAssemblyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='llapi-asset-review-')
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / 'repository'
        self.copy_parts(self.root)
        self.manifest_path = self.root / assets.ASSET_DIRECTORY / 'manifest.json'
        self.manifest = json.loads(self.manifest_path.read_bytes())
        self.destinations = [self.root / name for name in assets.QUALIFIED_FILES]

    def copy_parts(self, root):
        shutil.copytree(REPOSITORY / assets.ASSET_DIRECTORY, root / assets.ASSET_DIRECTORY)

    def save_manifest(self, manifest):
        self.manifest_path.write_text(json.dumps(manifest))

    def assert_no_outputs(self):
        self.assertTrue(all(not path.exists() for path in self.destinations))
        self.assertFalse(any(self.root.rglob('.llapi-asset-*')))

    def test_exact_real_reconstruction_check_only_and_idempotence(self):
        reference = self.root / '.github/LLAPI-Tool-20261205.zip'
        startup = self.root / 'linux/user-startup.sh'
        user_data = self.root / 'LLAPITool/Firmware/logs/helper.log'
        sentinels = {reference: b'original 1.2 archive', startup: b'custom startup', user_data: b'user log'}
        for path, payload in sentinels.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        self.assertEqual(assets.assemble(self.root, check_only=True), [])
        self.assert_no_outputs()
        self.assertFalse((self.root / '.github/releases').exists())
        self.assertEqual(set(assets.assemble(self.root)), set(assets.QUALIFIED_FILES))
        before = {}
        for name, (size, checksum) in assets.QUALIFIED_FILES.items():
            destination = self.root / name
            payload = destination.read_bytes()
            self.assertEqual(len(payload), size)
            self.assertEqual(assets.digest(payload), checksum)
            before[name] = destination.stat().st_mtime_ns
        self.assertEqual(assets.assemble(self.root), [])
        for name, mtime in before.items():
            self.assertEqual((self.root / name).stat().st_mtime_ns, mtime)
        for path, payload in sentinels.items():
            self.assertEqual(path.read_bytes(), payload)
        self.assertFalse(any(self.root.rglob('.llapi-asset-*')))

    def test_corrupt_second_archive_prevents_every_output(self):
        descriptor = self.manifest['files'][1]['parts'][-1]
        part = self.root / assets.ASSET_DIRECTORY / descriptor['name']
        data = bytearray(part.read_bytes())
        data[-1] ^= 1
        part.write_bytes(data)
        with self.assertRaisesRegex(ValueError, 'Part hash differs'):
            assets.assemble(self.root)
        self.assert_no_outputs()
        # Even a rewritten part hash cannot change the whole qualified ZIP.
        descriptor['sha256'] = assets.digest(data)
        self.save_manifest(self.manifest)
        with self.assertRaisesRegex(ValueError, 'differs from qualification'):
            assets.assemble(self.root)
        self.assert_no_outputs()

    def test_missing_extra_and_truncated_parts(self):
        name = self.manifest['files'][0]['parts'][0]['name']
        part = self.root / assets.ASSET_DIRECTORY / name
        original = part.read_bytes()
        part.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing or extra'):
            assets.assemble(self.root)
        self.assert_no_outputs()
        part.write_bytes(original)
        extra = part.with_name('unreviewed.part')
        extra.write_bytes(b'extra')
        with self.assertRaisesRegex(ValueError, 'Missing or extra'):
            assets.assemble(self.root)
        self.assert_no_outputs()
        extra.unlink()
        part.write_bytes(original[:-1])
        with self.assertRaisesRegex(ValueError, 'File size differs'):
            assets.assemble(self.root)
        self.assert_no_outputs()

    def test_strict_manifest_paths_schema_order_and_qualification(self):
        mutations = [
            lambda m: m.update(schema_version=True),
            lambda m: m.update(extra='unreviewed'),
            lambda m: m['files'].pop(),
            lambda m: m['files'].__setitem__(1, m['files'][0]),
            lambda m: m['files'][0].update(path='../outside.zip'),
            lambda m: m['files'][0].update(sha256='0' * 64),
            lambda m: m['files'][0].update(bytes=True),
            lambda m: m['files'][0]['parts'][0].update(name='../outside.part'),
            lambda m: m['files'][0]['parts'][0].update(bytes=1),
            lambda m: m['files'][0]['parts'][0].update(sha256='F' * 64),
            lambda m: m['files'][0]['parts'][0].update(extra=True),
            lambda m: m['files'][0]['parts'].reverse(),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(case=index):
                manifest = json.loads(json.dumps(self.manifest))
                mutate(manifest)
                self.save_manifest(manifest)
                with self.assertRaises(ValueError):
                    assets.assemble(self.root)
                self.assert_no_outputs()
        self.manifest_path.write_text('{"schema_version":1,"schema_version":1,"files":[]}')
        with self.assertRaisesRegex(ValueError, 'Duplicate manifest key'):
            assets.assemble(self.root)
        self.assert_no_outputs()

    def test_conflicting_second_destination_never_writes_first(self):
        conflicting = self.destinations[1]
        conflicting.parent.mkdir(parents=True)
        conflicting.write_bytes(b'preserve this existing file')
        with self.assertRaises(ValueError):
            assets.assemble(self.root)
        self.assertEqual(conflicting.read_bytes(), b'preserve this existing file')
        self.assertFalse(self.destinations[0].exists())
        self.assertFalse(any(self.root.rglob('.llapi-asset-*')))

    def test_symlink_destinations_ancestors_manifest_and_parts(self):
        for kind in ('destination', 'ancestor', 'manifest', 'part', 'asset_directory', 'root'):
            with self.subTest(kind=kind):
                root = self.base / kind
                self.copy_parts(root)
                directory = root / assets.ASSET_DIRECTORY
                outside = self.base / (kind + '-outside')
                outside.mkdir()
                sentinel = outside / 'untouched'
                sentinel.write_bytes(b'user data')
                checked_root = root
                if kind == 'destination':
                    (root / next(iter(assets.QUALIFIED_FILES))).symlink_to(sentinel)
                elif kind == 'ancestor':
                    (root / '.github/releases').symlink_to(outside, target_is_directory=True)
                elif kind in ('manifest', 'part'):
                    path = directory / ('manifest.json' if kind == 'manifest' else self.manifest['files'][0]['parts'][0]['name'])
                    target = outside / path.name
                    path.rename(target)
                    path.symlink_to(target)
                elif kind == 'asset_directory':
                    target = outside / 'parts'
                    directory.rename(target)
                    directory.symlink_to(target, target_is_directory=True)
                else:
                    checked_root = self.base / 'root-alias'
                    checked_root.symlink_to(root, target_is_directory=True)
                with self.assertRaisesRegex(ValueError, 'Symlink'):
                    assets.assemble(checked_root)
                self.assertEqual(sentinel.read_bytes(), b'user data')
                self.assertFalse((root / list(assets.QUALIFIED_FILES)[1]).exists())
                self.assertFalse(any(root.rglob('.llapi-asset-*')))

    def test_non_directory_destination_ancestor_is_preserved(self):
        conflict = self.root / '.github/releases'
        conflict.write_bytes(b'existing non-directory')
        with self.assertRaisesRegex(ValueError, 'Non-directory ancestor'):
            assets.assemble(self.root)
        self.assertEqual(conflict.read_bytes(), b'existing non-directory')
        self.assert_no_outputs()

    def test_concurrent_destination_creation_is_not_overwritten(self):
        original_link = assets.os.link
        target = self.destinations[0]

        def competing_link(source, destination, **kwargs):
            if Path(destination) == target:
                target.write_bytes(b'created concurrently; preserve it')
            return original_link(source, destination, **kwargs)

        with mock.patch.object(assets.os, 'link', side_effect=competing_link):
            with self.assertRaises(ValueError):
                assets.assemble(self.root)
        self.assertEqual(target.read_bytes(), b'created concurrently; preserve it')
        self.assertFalse(self.destinations[1].exists())
        self.assertFalse(any(self.root.rglob('.llapi-asset-*')))


if __name__ == '__main__':
    unittest.main()
