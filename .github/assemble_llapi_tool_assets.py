#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reassemble the two exact qualified LLAPI Tool ZIPs from transport chunks.

This changes storage in the source branch only. It never unpacks a ZIP,
executes package code, starts a helper, or changes the qualified archive bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

CHUNK_BYTES = 262144
ASSET_DIRECTORY = Path('.github/llapi-tool-13-assets')
QUALIFIED_FILES = {
    '.github/LLAPI-Tool-13-Experimental-20261205.zip': (
        3137067, 'f903f75902078070dcfe07bf77a5ecc0902a29a4fd089ae18d77c1247870032c'),
    '.github/releases/LLAPI_Tool_13_Experimental_MiSTer_20261205.zip': (
        3146417, '013ad8cbb3f07364e05a0095564eb120c9bdb2bec92bf7ef503a7f1192296e41'),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate manifest key: ' + key)
        result[key] = value
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def guard_path(path, root):
    """Reject symbolic paths, including broken links and intermediate files."""
    require(path == root or root in path.parents, 'Path escapes repository root')
    cursor = path
    while True:
        require(not cursor.is_symlink(), 'Symlink path refused: ' + str(cursor))
        if cursor != path and cursor.exists():
            require(cursor.is_dir(), 'Non-directory ancestor: ' + str(cursor))
        if cursor == root:
            break
        cursor = cursor.parent


def read_regular(path, root, size):
    guard_path(path, root)
    require(path.is_file(), 'Missing regular file: ' + str(path))
    with path.open('rb') as handle:
        data = handle.read(size + 1)
    require(len(data) == size, 'File size differs: ' + str(path))
    return data


def assemble(root, check_only=False):
    root = Path(os.path.abspath(root))
    for ancestor in (root, *root.parents):
        require(not ancestor.is_symlink(), 'Symlink repository ancestor refused: ' + str(ancestor))
    require(root.is_dir(), 'Missing repository root')
    directory = root / ASSET_DIRECTORY
    manifest_path = directory / 'manifest.json'
    guard_path(manifest_path, root)
    require(manifest_path.is_file(), 'Missing transport manifest')
    require(manifest_path.stat().st_size <= 65536, 'Transport manifest too large')
    manifest = json.loads(manifest_path.read_bytes(), object_pairs_hook=unique_object)
    require(isinstance(manifest, dict) and set(manifest) == {'schema_version', 'files'},
            'Unexpected manifest schema')
    require(type(manifest['schema_version']) is int and manifest['schema_version'] == 1,
            'Unsupported manifest version')
    entries = manifest['files']
    require(isinstance(entries, list) and len(entries) == len(QUALIFIED_FILES),
            'Manifest must contain exactly the two qualified ZIPs')
    descriptors = {}
    expected_members = {'manifest.json'}
    for entry in entries:
        require(isinstance(entry, dict) and set(entry) == {'path', 'bytes', 'sha256', 'parts'},
                'Unexpected file descriptor schema')
        name = entry['path']
        require(isinstance(name, str) and name in QUALIFIED_FILES and name not in descriptors,
                'Unexpected or duplicate ZIP destination')
        size, checksum = QUALIFIED_FILES[name]
        require(type(entry['bytes']) is int and entry['bytes'] == size and entry['sha256'] == checksum,
                'Qualified ZIP size/hash differs: ' + name)
        parts = entry['parts']
        require(isinstance(parts, list) and len(parts) == (size + CHUNK_BYTES - 1) // CHUNK_BYTES,
                'Unexpected part count: ' + name)
        for index, part in enumerate(parts):
            require(isinstance(part, dict) and set(part) == {'name', 'bytes', 'sha256'},
                    'Unexpected part descriptor schema')
            expected_name = Path(name).name + '.part' + format(index, '03d')
            expected_size = min(CHUNK_BYTES, size - index * CHUNK_BYTES)
            require(part['name'] == expected_name and type(part['bytes']) is int
                    and part['bytes'] == expected_size,
                    'Unexpected part name/order/size: ' + expected_name)
            checksum = part['sha256']
            require(isinstance(checksum, str) and len(checksum) == 64
                    and all(c in '0123456789abcdef' for c in checksum),
                    'Invalid part SHA-256: ' + expected_name)
            require(expected_name not in expected_members, 'Duplicate part name')
            expected_members.add(expected_name)
        descriptors[name] = entry
    require(set(descriptors) == set(QUALIFIED_FILES), 'Missing qualified ZIP descriptor')
    require({path.name for path in directory.iterdir()} == expected_members,
            'Missing or extra transport members')

    # Verify both complete archives and every destination before any filesystem
    # mutation. A corrupt second archive cannot leave the first one installed.
    payloads = {}
    for name in QUALIFIED_FILES:
        pieces = []
        for part in descriptors[name]['parts']:
            piece = read_regular(directory / part['name'], root, part['bytes'])
            require(digest(piece) == part['sha256'], 'Part hash differs: ' + part['name'])
            pieces.append(piece)
        payload = b''.join(pieces)
        size, checksum = QUALIFIED_FILES[name]
        require(len(payload) == size and digest(payload) == checksum,
                'Reassembled ZIP differs from qualification: ' + name)
        destination = root / name
        guard_path(destination, root)
        if destination.exists():
            require(read_regular(destination, root, size) == payload,
                    'Conflicting existing ZIP: ' + name)
        payloads[name] = payload
    if check_only:
        return []

    written = []
    for name, payload in payloads.items():
        destination = root / name
        guard_path(destination, root)
        if destination.exists():
            require(read_regular(destination, root, len(payload)) == payload,
                    'Conflicting existing ZIP: ' + name)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        guard_path(destination, root)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent, prefix='.llapi-asset-', delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            temporary.chmod(0o644)
            guard_path(destination, root)
            # Atomic publication without replacing a concurrently created file.
            # The temporary and destination are on the same filesystem.
            try:
                os.link(temporary, destination, follow_symlinks=False)
                written.append(name)
            except FileExistsError:
                require(read_regular(destination, root, len(payload)) == payload,
                        'Conflicting ZIP appeared during assembly: ' + name)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).absolute().parents[1])
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    written = assemble(args.root, args.check_only)
    print('Verified both exact qualified LLAPI Tool ZIPs; ' +
          ('no writes requested.' if args.check_only else str(len(written)) + ' archive(s) assembled.'))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, UnicodeError) as error:
        raise SystemExit('LLAPI asset assembly stopped: ' + str(error))
