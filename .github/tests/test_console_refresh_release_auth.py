"""Credential routing tests using synthetic tokens and no network access."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import console_refresh_release as release
from test_console_refresh_release import DATA, DOWNLOAD, PREFIX, Response

TOKEN = 'synthetic-token-never-a-real-secret'
API_URL = PREFIX + '/releases/123456'


class ReleaseAuthenticationChecks(unittest.TestCase):
    def test_api_uses_optional_token_as_a_non_forwarded_header(self):
        for token in (None, '', TOKEN):
            environment = {} if token is None else {'GITHUB_TOKEN': token}
            opener = SimpleNamespace(open=mock.Mock(
                return_value=Response(b'{"id":123456}', url=API_URL)))
            with self.subTest(token_present=bool(token)), \
                    mock.patch.dict(os.environ, environment, clear=True), \
                    mock.patch.object(release, 'build_opener', return_value=opener) as factory:
                self.assertEqual(release.read_api(API_URL), {'id': 123456})
            request = opener.open.call_args[0][0]
            self.assertEqual(request.full_url, API_URL)
            self.assertEqual(request.get_header('Authorization'),
                             'Bearer ' + token if token else None)
            self.assertNotIn('Authorization', request.headers)
            self.assertIsInstance(factory.call_args[0][0], release.NoRedirects)

    def test_release_and_each_allowed_cdn_never_receive_the_token(self):
        opener = SimpleNamespace(open=mock.Mock(return_value=Response(DATA)))
        with mock.patch.dict(os.environ, {'GITHUB_TOKEN': TOKEN}, clear=True), \
                mock.patch.object(release, 'build_opener', return_value=opener) as factory:
            self.assertEqual(release.read_bounded(
                DOWNLOAD, len(DATA), exact_bytes=len(DATA), download=True), DATA)
        request = opener.open.call_args[0][0]
        self.assertIsNone(request.get_header('Authorization'))
        handler = factory.call_args[0][0]
        self.assertIsInstance(handler, release.ReleaseRedirects)
        for host in sorted(release.CDN_HOSTS):
            url = 'https://' + host + '/asset?signature=synthetic'
            request = handler.redirect_request(request, None, 302, 'Found', {}, url)
            self.assertEqual(request.full_url, url)
            self.assertIsNone(request.get_header('Authorization'))

    def test_wrong_origins_and_all_api_redirects_are_rejected(self):
        unreviewed = (
            API_URL.replace('https://', 'http://'),
            API_URL.replace('api.github.com', 'api.github.com.evil.example'),
            API_URL.replace('api.github.com', 'api.github.com@evil.example'),
            API_URL.replace('api.github.com', 'evil@api.github.com'),
            API_URL.replace('api.github.com', 'api.github.com:444'),
            API_URL.replace(release.REPOSITORY, 'other/repository'),
            DOWNLOAD,
        )
        with mock.patch.dict(os.environ, {'GITHUB_TOKEN': TOKEN}, clear=True), \
                mock.patch.object(release, 'build_opener') as factory:
            for url in unreviewed:
                with self.subTest(origin=url), self.assertRaises(ValueError):
                    release.read_api(url)
            factory.assert_not_called()

        for target in (PREFIX + '/releases/654321', DOWNLOAD,
                       'https://release-assets.githubusercontent.com/asset',
                       'https://evil.example/metadata'):
            def redirect(handler):
                def open_request(request, **kwargs):
                    self.assertEqual(request.get_header('Authorization'), 'Bearer ' + TOKEN)
                    return handler.redirect_request(request, None, 302, 'Found', {}, target)
                return SimpleNamespace(open=open_request)

            with self.subTest(redirect=target), \
                    mock.patch.dict(os.environ, {'GITHUB_TOKEN': TOKEN}, clear=True), \
                    mock.patch.object(release, 'build_opener', side_effect=redirect), \
                    self.assertRaisesRegex(ValueError, 'metadata redirected'):
                release.read_api(API_URL)


if __name__ == '__main__':
    unittest.main()
