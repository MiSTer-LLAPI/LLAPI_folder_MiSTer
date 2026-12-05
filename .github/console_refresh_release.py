"""Bounded public GitHub Release transport for explicitly reviewed console bundles."""
import os
import re
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from controller_profiles_experimental import json_bytes, require, sha256

TRANSPORT = 'github-release'
MAX_ARCHIVE_BYTES = 40_000_000
MAX_API_BYTES = 2_000_000
CDN_HOSTS = frozenset({'release-assets.githubusercontent.com', 'objects.githubusercontent.com'})
REPOSITORY = 'MiSTer-LLAPI/Vectrex_MiSTer'
TAG = 'llapi12-experimental-20261205'

# The source tag and complete bundle are reviewed independently of the release
# and asset IDs, which are populated in the catalog only after publication.
# No repository-wide wildcard or arbitrary external download URL is accepted.
REVIEWED_RELEASES = {
    (REPOSITORY, TAG): {
        'source_commit': '1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd',
        'archive': 'LLAPI12-Console-Refresh-Vectrex-Experimental-20261205.zip',
        'bytes': 31094863,
        'sha256': '04337001b0d75976b19f1a557c676cbc8e021cb373e71d1e26545fa025b8774d',
    },
}


def safe_download_url(url, original):
    parsed = urlsplit(url)
    return (parsed.scheme == 'https' and not parsed.fragment and
            (parsed.netloc in CDN_HOSTS or
             (url == original and parsed.netloc == 'github.com' and
              parsed.path.startswith('/' + REPOSITORY + '/releases/download/' + TAG + '/'))))


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('GitHub metadata redirected away from its exact API endpoint')


class ReleaseRedirects(HTTPRedirectHandler):
    max_redirections = 3
    max_repeats = 1

    def __init__(self, original):
        super().__init__()
        self.original = original

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require(safe_download_url(newurl, self.original), 'unreviewed Release download redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read_bounded(url, maximum, *, exact_bytes=None, download=False):
    require(type(maximum) is int and maximum > 0, 'invalid download bound')
    prefix = ('https://github.com/' + REPOSITORY + '/releases/download/' + TAG + '/' if download else
              'https://api.github.com/repos/' + REPOSITORY + '/')
    require(url.startswith(prefix) and not urlsplit(url).fragment,
            'download must start at the reviewed repository over HTTPS')
    handler = ReleaseRedirects(url) if download else NoRedirects()
    request = Request(url, headers={
        'Accept': 'application/octet-stream' if download else 'application/vnd.github+json',
        'Accept-Encoding': 'identity', 'User-Agent': 'LLAPI-Console-Refresh/1.0',
        'X-GitHub-Api-Version': '2022-11-28',
    })
    # The exact HTTPS API prefix was checked above, and metadata redirects
    # are refused. Never attach credentials to public Release/CDN downloads.
    if not download:
        token = os.environ.get('GITHUB_TOKEN')
        if token:
            request.add_unredirected_header('Authorization', 'Bearer ' + token)
    with build_opener(handler).open(request, timeout=30) as response:
        require(response.status == 200, 'GitHub response was not a completed download')
        final_url = response.geturl()
        require(safe_download_url(final_url, url) if download else final_url == url,
                'GitHub response URL differs from the reviewed endpoint')
        require(response.headers.get('Content-Encoding', 'identity') == 'identity',
                'unexpected HTTP content encoding')
        length = response.headers.get('Content-Length')
        if length is not None:
            require(re.fullmatch('[0-9]+', length) is not None and int(length) <= maximum,
                    'GitHub response exceeds the download bound')
            if exact_bytes is not None:
                require(int(length) == exact_bytes, 'Release Content-Length differs from its pinned size')
        data = response.read(maximum + 1)
        require(len(data) <= maximum, 'GitHub response exceeds the download bound')
        if exact_bytes is not None:
            require(len(data) == exact_bytes, 'Release archive is truncated or has changed size')
        return data


def read_api(url):
    result = json_bytes(read_bounded(url, MAX_API_BYTES))
    require(isinstance(result, dict), 'GitHub API response is not an object')
    return result


def reviewed_entry(item):
    require(set(item) == {'archive', 'sha256', 'bytes', 'transport', 'release'} and
            item['transport'] == TRANSPORT, 'unsupported Release catalog record')
    release = item['release']
    require(isinstance(release, dict) and set(release) == {
        'repository', 'tag', 'source_commit', 'release_id', 'asset_id'},
        'incomplete or unknown Release identity')
    require(isinstance(release['repository'], str) and isinstance(release['tag'], str),
            'invalid Release repository/tag')
    reviewed = REVIEWED_RELEASES.get((release['repository'], release['tag']))
    require(reviewed is not None and all(
        item.get(key) == reviewed[key] for key in ('archive', 'sha256', 'bytes')) and
        release['source_commit'] == reviewed['source_commit'],
        'Release bundle differs from its explicitly reviewed identity')
    require(type(item['bytes']) is int and 0 < item['bytes'] < MAX_ARCHIVE_BYTES and
            isinstance(item['sha256'], str) and re.fullmatch('[0-9a-f]{64}', item['sha256']),
            'Release bundle size/hash is still pending or invalid')
    require(all(type(release[key]) is int and release[key] > 0
                for key in ('release_id', 'asset_id')), 'Release/asset IDs are still pending or invalid')
    return release


def verify_asset_metadata(asset, item, release):
    prefix = 'https://api.github.com/repos/' + release['repository']
    download = ('https://github.com/' + release['repository'] + '/releases/download/' +
                release['tag'] + '/' + item['archive'])
    require(isinstance(asset, dict) and type(asset.get('id')) is int and
            asset['id'] == release['asset_id'] and asset.get('name') == item['archive'] and
            asset.get('state') == 'uploaded' and type(asset.get('size')) is int and
            asset['size'] == item['bytes'] and asset.get('digest') == 'sha256:' + item['sha256'] and
            asset.get('url') == prefix + '/releases/assets/' + str(release['asset_id']) and
            asset.get('browser_download_url') == download,
            'Release asset ID/name/state/size/digest/URL differs from the reviewed bundle')
    return download


def download_package(item):
    release = reviewed_entry(item)
    prefix = 'https://api.github.com/repos/' + release['repository']
    release_url = prefix + '/releases/' + str(release['release_id'])
    observed_release = read_api(release_url)
    require(type(observed_release.get('id')) is int and observed_release['id'] == release['release_id'] and
            observed_release.get('url') == release_url and observed_release.get('tag_name') == release['tag'] and
            observed_release.get('draft') is False and observed_release.get('prerelease') is True and
            isinstance(observed_release.get('assets'), list),
            'Release ID/tag or published experimental status differs from the catalog')
    assets = [asset for asset in observed_release['assets']
              if isinstance(asset, dict) and asset.get('id') == release['asset_id']]
    require(len(assets) == 1, 'pinned asset is absent or ambiguous in its Release')
    download = verify_asset_metadata(assets[0], item, release)
    observed_asset = read_api(prefix + '/releases/assets/' + str(release['asset_id']))
    require(verify_asset_metadata(observed_asset, item, release) == download,
            'Release asset metadata disagrees across API endpoints')
    # GitHub's target_commitish can name a moving branch. Resolve the actual tag
    # instead, accepting a lightweight tag or one annotated tag with a commit target.
    tag = read_api(prefix + '/git/ref/tags/' + release['tag'])
    require(tag.get('ref') == 'refs/tags/' + release['tag'] and isinstance(tag.get('object'), dict),
            'Release tag identity differs from the catalog')
    target = tag['object']
    if target.get('type') == 'tag':
        require(isinstance(target.get('sha'), str) and re.fullmatch('[0-9a-f]{40}', target['sha']),
                'invalid annotated tag object')
        annotated = read_api(prefix + '/git/tags/' + target['sha'])
        require(annotated.get('sha') == target['sha'] and annotated.get('tag') == release['tag'] and
                isinstance(annotated.get('object'), dict), 'annotated tag metadata mismatch')
        target = annotated['object']
    require(target.get('type') == 'commit' and target.get('sha') == release['source_commit'],
            'Release tag no longer resolves to the exact compiled source')
    data = read_bounded(download, item['bytes'], exact_bytes=item['bytes'], download=True)
    require(sha256(data) == item['sha256'], 'Release archive SHA256 differs from the pinned catalog')
    return data
