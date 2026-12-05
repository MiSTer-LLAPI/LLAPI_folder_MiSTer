"""Synthetic transport responses, never substitutes for published GitHub evidence."""
from copy import deepcopy
from contextlib import contextmanager
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_experimental as installer
import console_refresh_release as release

DATA = b'synthetic reviewed console bundle'
SOURCE = '1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd'
ARCHIVE = 'LLAPI12-Console-Refresh-Vectrex-Experimental-20261205.zip'
PREFIX = 'https://api.github.com/repos/' + release.REPOSITORY
DOWNLOAD = 'https://github.com/' + release.REPOSITORY + '/releases/download/' + release.TAG + '/' + ARCHIVE
ITEM = {
    'archive': ARCHIVE, 'sha256': installer.sha256(DATA), 'bytes': len(DATA),
    'transport': release.TRANSPORT,
    'release': {'repository': release.REPOSITORY, 'tag': release.TAG, 'source_commit': SOURCE,
                'release_id': 123456, 'asset_id': 789012},
}


@contextmanager
def synthetic_review():
    with mock.patch.dict(release.REVIEWED_RELEASES, {(release.REPOSITORY, release.TAG): {
            'source_commit': SOURCE, **{key: ITEM[key] for key in ('archive', 'sha256', 'bytes')},
    }}, clear=True):
        yield


def metadata():
    asset = {'id': 789012, 'name': ARCHIVE, 'state': 'uploaded', 'size': len(DATA),
             'digest': 'sha256:' + ITEM['sha256'], 'url': PREFIX + '/releases/assets/789012',
             'browser_download_url': DOWNLOAD}
    published = {'id': 123456, 'url': PREFIX + '/releases/123456', 'tag_name': release.TAG,
                 'draft': False, 'prerelease': True, 'assets': [deepcopy(asset)]}
    tag = {'ref': 'refs/tags/' + release.TAG, 'object': {'type': 'commit', 'sha': SOURCE}}
    return {PREFIX + '/releases/123456': published,
            PREFIX + '/releases/assets/789012': asset,
            PREFIX + '/git/ref/tags/' + release.TAG: tag}


class Response(io.BytesIO):
    def __init__(self, data, url=DOWNLOAD, headers=None, status=200):
        super().__init__(data)
        self.url = url
        self.headers = headers or {}
        self.status = status
        self.requested = []

    def geturl(self):
        return self.url

    def read(self, size=-1):
        self.requested.append(size)
        return super().read(size)


class ReleaseTransportChecks(unittest.TestCase):
    def test_explicit_transport_keeps_local_and_release_limits_separate(self):
        self.assertEqual(installer.package_limit('local'), 25_000_000)
        self.assertEqual(installer.package_limit(release.TRANSPORT), 40_000_000)
        with self.assertRaises(ValueError):
            installer.package_limit('https://unreviewed.example/package.zip')
        with self.assertRaisesRegex(ValueError, 'local transport limit'):
            installer.validate_package(b'x' * 25_000_000, '0' * 64)
        with self.assertRaisesRegex(ValueError, 'github-release transport limit'):
            installer.validate_package(b'x' * 40_000_000, '0' * 64, release.TRANSPORT)

    def test_pending_or_changed_catalog_identity_never_requests_the_network(self):
        for field in ('archive', 'sha256', 'bytes', 'transport', 'repository', 'tag',
                      'source_commit', 'release_id', 'asset_id', 'unknown'):
            changed = deepcopy(ITEM)
            if field in ('repository', 'tag', 'source_commit'):
                changed['release'][field] = 'unreviewed'
            elif field in ('release_id', 'asset_id'):
                changed['release'][field] = None
            elif field == 'bytes':
                changed[field] += 1
            else:
                changed[field] = 'unreviewed'
            with synthetic_review(), mock.patch.object(release, 'read_api') as network:
                with self.subTest(field=field), self.assertRaises(ValueError):
                    release.download_package(changed)
                network.assert_not_called()
        for bad in (True, 0, -1, '123456'):
            changed = deepcopy(ITEM); changed['release']['release_id'] = bad
            with synthetic_review(), self.subTest(bad_id=bad), self.assertRaises(ValueError):
                release.reviewed_entry(changed)

    def test_published_metadata_binds_asset_to_release_tag_and_compiled_source(self):
        observed = metadata()
        with synthetic_review(), mock.patch.object(release, 'read_api', side_effect=observed.__getitem__), \
                mock.patch.object(release, 'read_bounded', return_value=DATA) as download:
            self.assertEqual(release.download_package(ITEM), DATA)
            download.assert_called_once_with(DOWNLOAD, len(DATA), exact_bytes=len(DATA), download=True)

    def test_release_changes_and_asset_replacements_are_rejected(self):
        actions = ('release_id', 'release_url', 'tag', 'draft', 'stable', 'missing_asset', 'duplicate_asset',
                   'replacement_id', 'name', 'state', 'size', 'digest', 'asset_url', 'download_url',
                   'asset_api_id', 'asset_api_digest', 'moved_tag', 'wrong_ref', 'noncommit_tag')
        for action in actions:
            observed = metadata()
            pub = observed[PREFIX + '/releases/123456']; asset = pub['assets'][0]
            direct = observed[PREFIX + '/releases/assets/789012']
            tag = observed[PREFIX + '/git/ref/tags/' + release.TAG]
            if action == 'release_id': pub['id'] += 1
            if action == 'release_url': pub['url'] = 'https://api.github.com/repos/other/repo/releases/123456'
            if action == 'tag': pub['tag_name'] = 'other'
            if action == 'draft': pub['draft'] = True
            if action == 'stable': pub['prerelease'] = False
            if action == 'missing_asset': pub['assets'] = []
            if action == 'duplicate_asset': pub['assets'].append(deepcopy(asset))
            if action == 'replacement_id': asset['id'] += 1
            if action == 'name': asset['name'] = 'substitute.zip'
            if action == 'state': asset['state'] = 'starter'
            if action == 'size': asset['size'] += 1
            if action == 'digest': asset['digest'] = 'sha256:' + '0' * 64
            if action == 'asset_url': asset['url'] = 'https://unreviewed.example/asset'
            if action == 'download_url': asset['browser_download_url'] = 'http://github.com/unsafe'
            if action == 'asset_api_id': direct['id'] += 1
            if action == 'asset_api_digest': direct['digest'] = None
            if action == 'moved_tag': tag['object']['sha'] = '0' * 40
            if action == 'wrong_ref': tag['ref'] = 'refs/heads/master'
            if action == 'noncommit_tag': tag['object']['type'] = 'tree'
            with synthetic_review(), mock.patch.object(release, 'read_api', side_effect=observed.__getitem__), \
                    mock.patch.object(release, 'read_bounded') as download:
                with self.subTest(action=action), self.assertRaises(ValueError):
                    release.download_package(ITEM)
                download.assert_not_called()

    def test_annotated_tag_requires_its_exact_object_and_commit_target(self):
        observed = metadata(); object_sha = 'a' * 40
        observed[PREFIX + '/git/ref/tags/' + release.TAG]['object'] = {'type': 'tag', 'sha': object_sha}
        annotated = {'sha': object_sha, 'tag': release.TAG, 'object': {'type': 'commit', 'sha': SOURCE}}
        observed[PREFIX + '/git/tags/' + object_sha] = annotated
        with synthetic_review(), mock.patch.object(release, 'read_api', side_effect=observed.__getitem__), \
                mock.patch.object(release, 'read_bounded', return_value=DATA):
            self.assertEqual(release.download_package(ITEM), DATA)
            for field in ('sha', 'tag', 'object'):
                old = annotated[field]; annotated[field] = {'type': 'tag', 'sha': SOURCE} if field == 'object' else 'wrong'
                with self.subTest(field=field), self.assertRaises(ValueError):
                    release.download_package(ITEM)
                annotated[field] = old

    def test_archive_sha_is_checked_after_the_original_metadata(self):
        with synthetic_review(), mock.patch.object(release, 'read_api', side_effect=metadata().__getitem__), \
                mock.patch.object(release, 'read_bounded', return_value=b'x' * len(DATA)):
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                release.download_package(ITEM)

    def test_download_size_header_body_and_http_status_fail_closed(self):
        cases = [('short', DATA[:-1], {}, 200), ('long', DATA + b'x', {}, 200),
                 ('header_long', DATA, {'Content-Length': str(len(DATA) + 1)}, 200),
                 ('header_short', DATA, {'Content-Length': str(len(DATA) - 1)}, 200),
                 ('bad_header', DATA, {'Content-Length': 'nan'}, 200),
                 ('encoded', DATA, {'Content-Encoding': 'gzip'}, 200),
                 ('partial', DATA, {}, 206)]
        for name, body, headers, status in cases:
            response = Response(body, headers=headers, status=status)
            with mock.patch.object(release, 'build_opener', return_value=SimpleNamespace(open=lambda *a, **k: response)):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    release.read_bounded(DOWNLOAD, len(DATA), exact_bytes=len(DATA), download=True)
            self.assertTrue(all(size == len(DATA) + 1 for size in response.requested))
        response = Response(DATA, url='https://release-assets.githubusercontent.com/a?signature=synthetic',
                            headers={'Content-Length': str(len(DATA))})
        with mock.patch.object(release, 'build_opener', return_value=SimpleNamespace(open=lambda *a, **k: response)):
            self.assertEqual(release.read_bounded(DOWNLOAD, len(DATA), exact_bytes=len(DATA), download=True), DATA)

    def test_only_https_github_release_cdn_redirects_are_permitted(self):
        handler = release.ReleaseRedirects(DOWNLOAD)
        for host in sorted(release.CDN_HOSTS):
            url = 'https://' + host + '/asset?signature=synthetic'
            self.assertEqual(handler.redirect_request(Request(DOWNLOAD), None, 302, 'Found', {}, url).full_url, url)
        for url in ('http://release-assets.githubusercontent.com/a', 'https://github.com/other/repo/a',
                    'https://release-assets.githubusercontent.com.evil.example/a',
                    'https://evil@release-assets.githubusercontent.com/a',
                    'https://release-assets.githubusercontent.com:444/a', 'file:///tmp/archive.zip'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                handler.redirect_request(Request(DOWNLOAD), None, 302, 'Found', {}, url)
        with self.assertRaises(ValueError):
            release.NoRedirects().redirect_request(Request(PREFIX), None, 302, 'Found', {}, DOWNLOAD)

    def test_metadata_is_bounded_and_must_be_an_object(self):
        with mock.patch.object(release, 'read_bounded', return_value=b'[]') as read:
            with self.assertRaises(ValueError):
                release.read_api(PREFIX + '/releases/123456')
            read.assert_called_once_with(PREFIX + '/releases/123456', release.MAX_API_BYTES)

    def test_catalog_keeps_local_archives_and_per_record_transport(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); (root/'local.zip').write_bytes(b'local archive')
            catalog = {'schema_version': 1, 'destination': installer.DESTINATION,
                       'packages': [{'archive': 'local.zip', 'sha256': '0' * 64}, ITEM]}
            path = root/'catalog.json'; path.write_text(json.dumps(catalog))
            with mock.patch.object(release, 'download_package', return_value=DATA) as download:
                self.assertEqual(list(installer.package_inputs(path)),
                                 [(b'local archive', '0' * 64, 'local'), (DATA, ITEM['sha256'], release.TRANSPORT)])
                download.assert_called_once_with(ITEM)
            catalog['packages'][0]['transport'] = release.TRANSPORT
            path.write_text(json.dumps(catalog))
            with self.assertRaises(ValueError):
                list(installer.package_inputs(path))

    def test_download_failure_cannot_install_even_previously_validated_packages(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); (root/'local.zip').write_bytes(b'local archive')
            catalog = {'schema_version': 1, 'destination': installer.DESTINATION,
                       'packages': [{'archive': 'local.zip', 'sha256': '0' * 64}, ITEM]}
            path = root/'catalog.json'; path.write_text(json.dumps(catalog))
            with mock.patch.object(sys, 'argv', ['verify', 'install', '--catalog', str(path), '--target', str(root/'target')]), \
                    mock.patch.object(installer, 'validate_package', return_value=({}, {Path('safe.rbf'): b'data'}, [])), \
                    mock.patch.object(release, 'download_package', side_effect=ValueError('synthetic download failure')), \
                    mock.patch.object(installer, 'install_payloads') as install:
                with self.assertRaisesRegex(ValueError, 'synthetic download failure'):
                    installer.main()
                install.assert_not_called()


if __name__ == '__main__':
    unittest.main()
