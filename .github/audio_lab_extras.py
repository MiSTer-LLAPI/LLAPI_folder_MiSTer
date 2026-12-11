#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate and stage only the approved Audio Lab starter content."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from audio_lab_package import unpack, require, record, decode

MANIFEST="docs/Audio-Lab/Extras-20261211.json"
BANK="games/AudioLab/SoundFonts/GeneralUser-GS.sf2"
PROBE="games/AudioLab/MT32-ARM-Test/mt32-arm-test"
SCRIPT="Scripts/MT32_ARM_Test.sh"
ALLOWED={
    MANIFEST,BANK,PROBE,SCRIPT,
    "docs/Audio-Lab/0.3.0-RELEASE.txt",
    "docs/Audio-Lab/GeneralUser-GS-LICENSE.txt",
    "docs/Audio-Lab/GeneralUser-GS-README.txt",
    "docs/Audio-Lab/SID-TESTS-README.txt",
}
ALLOWED.update("docs/MT32-ARM-Test/"+n for n in [
    "LEIA-ME.md","Munt-AUTHORS.txt","Munt-COPYING.LESSER.txt","Munt-COPYING.txt","SHA256SUMS.txt",
    "source/LICENSE","source/munt-2.8.4.tar.gz","source/native/player/LICENSE",
    "source/native/player/src/midifile.c","source/native/player/src/midifile.h",
    "source/tools/MT32_ARM_Test.sh","source/tools/build_mt32_probe.sh","source/tools/mt32_arm_probe.c"])
for name in ("Single SID","Dual SID","Triple SID"):
    ALLOWED.update("games/AudioLab/Demos/SID Tests/"+name+s for s in (".sid",".sid.demo.txt",".sid.demo.a8"))

def install(archive,target,pin):
    files=unpack(archive,pin)
    require(set(files)==ALLOWED,"Unexpected or missing supplemental file")
    manifest=decode(files[MANIFEST])
    require(manifest["schema"]==1 and manifest["version"]=="0.3.0" and manifest["channel"]=="experimental" and manifest["hardware_verified"] is False,"Incorrect extras manifest")
    require(manifest["sid_source"]=="fe81a7f6ba8ba837e48f4c9ec1f82463caac6bbb" and manifest["mt32_source"]=="36d84e1ac592a1048afadd7c0bcb4f16e8026175","Wrong source revision")
    require(manifest["files"]=={k:record(v) for k,v in files.items() if k!=MANIFEST},"Extras file hash mismatch")
    require(record(files[BANK])["sha256"]=="9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe","Wrong SoundFont")
    require(record(files[PROBE])["sha256"]=="c7e3e158cc2b9b1d23c5ebc75b28dab7887446c6a06dc2b9399a8e5afdc0c46a","Wrong Munt binary")
    require(files[SCRIPT]==files["docs/MT32-ARM-Test/source/tools/MT32_ARM_Test.sh"],"Script source mismatch")
    root=target.resolve(strict=True)
    require(root.is_dir() and not target.is_symlink(),"Unsafe target")
    # Fail before any write on any conflict. Only fresh distribution staging is used here.
    for name,payload in files.items():
        path=root/name
        require(root in path.resolve().parents,"Escaping destination")
        p=path
        while p!=root:
            require(not p.is_symlink(),"Symlink collision")
            require(p==path or not p.exists() or p.is_dir(),"Non-directory ancestor")
            p=p.parent
        if path.exists():
            require(path.is_file() and path.read_bytes()==payload,"Refusing to overwrite: "+name)
    for name,payload in files.items():
        path=root/name
        if path.exists():continue
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            temporary=Path(f.name);f.write(payload)
        try:
            temporary.chmod(0o755 if name in (PROBE,SCRIPT) else 0o644)
            os.link(temporary,path)
        finally:
            temporary.unlink(missing_ok=True)
        require(path.read_bytes()==payload,"Readback failed")
    return len(files)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True,type=Path)
    p.add_argument("--target",required=True,type=Path)
    p.add_argument("--sha256",required=True)
    a=p.parse_args()
    print("Audio Lab extras:",install(a.archive,a.target,a.sha256),"verified files")
