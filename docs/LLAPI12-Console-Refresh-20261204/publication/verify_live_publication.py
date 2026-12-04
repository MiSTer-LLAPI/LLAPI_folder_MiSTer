#!/usr/bin/env python3
"""Verify the served Update All catalogue against a reviewed console package."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import io
import json
from pathlib import Path
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = 'MiSTer-LLAPI/LLAPI_folder_MiSTer'
DB_URL = f'https://raw.githubusercontent.com/{REPOSITORY}/main/llapidb.json.zip'


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'LLAPI-console-refresh-verification'})
    with urllib.request.urlopen(request, timeout=45) as response:
        return response.read(), response.geturl()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--distribution', required=True, type=Path)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--run-id', required=True, type=int)
    parser.add_argument('--develop-commit', required=True)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--label', required=True, choices=('SMS', 'ColecoVision'))
    args = parser.parse_args()
    require(not args.output.exists(), 'Refusing to overwrite an earlier publication receipt')
    sys.path.insert(0, str(args.distribution.resolve() / '.github'))
    verifier = importlib.import_module('console_refresh_experimental')
    manifest, staged, summaries = verifier.validate_package(args.archive.read_bytes(), args.sha256)
    payloads = {}
    for path, data in staged.items():
        name = str(path)
        if name.startswith(verifier.STAGING_DESTINATION + '/'):
            name = verifier.DESTINATION + name[len(verifier.STAGING_DESTINATION):]
        payloads[name] = data
    expected = {('|' + path if path.startswith('docs/') else path): (path, data)
                for path, data in payloads.items()}

    run_raw, _ = fetch(f'https://api.github.com/repos/{REPOSITORY}/actions/runs/{args.run_id}')
    jobs_raw, _ = fetch(f'https://api.github.com/repos/{REPOSITORY}/actions/runs/{args.run_id}/jobs?per_page=100')
    run, jobs = json.loads(run_raw), json.loads(jobs_raw)
    require(run['id'] == args.run_id and run['head_sha'] == args.develop_commit and
            run['status'] == 'completed' and run['conclusion'] == 'success',
            'Distribution run is incomplete, failed or belongs to a different source')
    require(jobs['jobs'] and jobs['total_count'] == len(jobs['jobs']) and all(
        job['run_id'] == args.run_id and job['head_sha'] == args.develop_commit and
        job['status'] == 'completed' and job['conclusion'] == 'success' for job in jobs['jobs']),
        'Distribution jobs are incomplete or did not pass')

    raw_refs = subprocess.check_output([
        'git', 'ls-remote', f'https://github.com/{REPOSITORY}.git',
        'refs/heads/main', 'refs/heads/develop'], text=True, timeout=45)
    refs = {ref: sha for sha, ref in (line.split() for line in raw_refs.splitlines())}
    require(refs['refs/heads/develop'] == args.develop_commit, 'Develop changed after publication')
    db_zip, served = fetch(DB_URL)
    require(served == DB_URL, 'Unexpected Update All database redirect')
    with zipfile.ZipFile(io.BytesIO(db_zip)) as archive:
        names = [name for name in archive.namelist() if name.endswith('.json')]
        require(len(names) == 1, 'Ambiguous database archive')
        db = json.loads(archive.read(names[0]))
    require(db['db_id'] == 'llapi_folder' and db['db_url'] == DB_URL, 'Wrong distribution database')
    before = json.loads(args.baseline.read_bytes())['files']
    after = db['files']
    removed = sorted(before.keys() - after.keys())
    changed = sorted(path for path in before.keys() & after.keys()
                     if any(before[path][key] != after[path][key] for key in ('hash', 'size')))
    added = sorted(after.keys() - before.keys())
    require(not removed and not changed, f'Previously served content changed: removed={removed}, changed={changed}')
    require(set(added) == set(expected), 'Added catalogue entries differ from the reviewed package')
    for key, (path, data) in expected.items():
        entry = after[key]
        require(entry['size'] == len(data) and entry['hash'] == hashlib.md5(data).hexdigest(),
                'Catalogue size/hash mismatch: ' + path)

    downloads = []
    for key, (path, expected_data) in expected.items():
        if not (path.endswith('.rbf') or Path(path).name in ('MANIFEST.json', 'README.pt.md', 'VERIFIED-SUMMARY.json')):
            continue
        entry = after[key]
        base = db['zips'][entry['zip_id']]['base_files_url'] if 'zip_id' in entry else db['base_files_url']
        url = entry.get('url', base + urllib.parse.quote(path, safe='/'))
        actual, final_url = fetch(url)
        require(actual == expected_data, 'Served bytes differ from reviewed package: ' + path)
        downloads.append({'path': path, 'url': final_url, 'bytes': len(actual), 'sha256': sha256(actual)})

    receipt = {
        'verified_at': datetime.now(timezone.utc).isoformat(),
        'repository': REPOSITORY, 'published': True, 'live_catalog_verified': True,
        'source_package_sha256': args.sha256, 'destination': verifier.DESTINATION,
        'develop_publication_commit': args.develop_commit, 'live_refs': refs,
        'distribution_run_id': args.run_id,
        'distribution_run_url': f'https://github.com/{REPOSITORY}/actions/runs/{args.run_id}',
        'database': {'url': served, 'sha256': sha256(db_zip), 'bytes': len(db_zip),
                     'exact_update_all_endpoint_verified': True, 'base_files_url': db['base_files_url']},
        'catalogue': {'before_entries': len(before), 'after_entries': len(after),
                      'added_paths': added, 'removed_paths': removed, 'changed_preexisting_paths': changed,
                      'unchanged_preexisting_files': len(before),
                      'unchanged_preexisting_rbfs': sum(path.endswith('.rbf') for path in before)},
        'served_downloads': downloads, 'cores': summaries,
        'hardware_validation': 'pending', 'stable_accepted': False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_name(f'distribution-{args.label}-run-api.json').write_bytes(run_raw)
    args.output.with_name(f'distribution-{args.label}-jobs-api.json').write_bytes(jobs_raw)
    args.output.with_name(f'catalog-after-{args.label}.json.zip').write_bytes(db_zip)
    args.output.with_name(f'catalog-after-{args.label}.json').write_text(json.dumps(db, indent=2) + '\n')
    args.output.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({key: receipt[key] for key in ('published', 'live_catalog_verified', 'destination',
          'develop_publication_commit', 'live_refs', 'database', 'catalogue', 'served_downloads')}, indent=2))


if __name__ == '__main__':
    main()
