#!/usr/bin/env python3
"""Rename the catalog entries while retaining the qualified package and core IDs."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = '_SNAC+LLAPI Enhanced/_Utilities'
OLD = 'LLAPI_Tool'
NEW = 'LLAPI_Laboratory'
INSTALLER = 'LLAPITool/Firmware/install.py'
MANIFEST = 'LLAPITool/Firmware/manifest.json'


def rename(root):
    utilities = root / ROOT
    moves = {
        path: path.with_name(NEW + path.name[len(OLD):])
        for path in utilities.glob(f'{OLD}_*.rbf')
        if re.fullmatch(r'LLAPI_Tool_(?:13_Experimental_)?[0-9]{8}\.rbf', path.name)
    }
    if not moves:
        return
    if any(not source.is_file() or source.is_symlink() or destination.exists()
           or destination.is_symlink() for source, destination in moves.items()):
        raise ValueError('Unsafe or conflicting LLAPI Laboratory destination')

    manifest_path = root / MANIFEST
    if manifest_path.is_file():
        bundle = json.loads(manifest_path.read_text())
        previous = root / bundle['rbf_path']
        new_path = moves.get(previous)
        if new_path:
            installer_path = root / INSTALLER
            installer = installer_path.read_bytes()
            files = bundle['files']
            if hashlib.sha256(installer).hexdigest() != files[INSTALLER]:
                raise ValueError('Firmware installer checksum mismatch')
            old_prefix = b'/LLAPI_Tool_13_Experimental_'
            if installer.count(old_prefix) != 2:
                raise ValueError('Unexpected firmware installer core-path checks')
            installer = installer.replace(old_prefix, b'/LLAPI_Laboratory_13_Experimental_')
            bundle['rbf_path'] = new_path.relative_to(root).as_posix()
            files[bundle['rbf_path']] = files.pop(previous.relative_to(root).as_posix())
            files[INSTALLER] = hashlib.sha256(installer).hexdigest()
            installer_path.write_bytes(installer)
            manifest_path.write_text(json.dumps(bundle, indent=2, sort_keys=True) + '\n')

    for source, destination in moves.items():
        source.rename(destination)


if __name__ == '__main__':
    rename(Path(sys.argv[1]).resolve())
