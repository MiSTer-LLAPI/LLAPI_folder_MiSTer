#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage only the verified experimental Display Lab package after folder migration."""
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import sys
import zipfile

PIN = "819c9f1b9c1ea657846c40dbb5d1afbc9bf7b0e33c350aaf26e2334c00380a1c"
SOURCE = "badb06aa018e7d864d71f2dbdfad298cd150bf63"
CORE = "_Enhanced SNAC+LLAPI/_Utilities/Display_Lab_20261210.rbf"
DOC = "docs/Display-Lab/20261210-badb06aa018e/"
REPORT = DOC + "evidence/DisplayLab.sta.summary"
QUAL = DOC + "evidence/qualification.json"
NAMES = {CORE, QUAL, REPORT} | {DOC + suffix for suffix in (
    "README.md", "LICENSE", "MISTER_LICENSE", "FONT_LICENSE",
    "source/DisplayLab-sources.tar.gz", "evidence/DisplayLab.fit.summary",
    "evidence/DisplayLab.sta.rpt", "evidence/simulation.log", "evidence/timing-gate.txt",
)}
MODELS = {"Slow 1100mV 100C", "Slow 1100mV -40C", "Fast 1100mV 100C", "Fast 1100mV -40C"}
CATEGORIES = {"Setup", "Hold", "Recovery", "Removal", "Minimum Pulse Width"}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def verified(path):
    data = path.read_bytes()
    require(sha(data) == PIN, "Display Lab package digest mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        require(len(entries) == len(NAMES) and set(z.namelist()) == NAMES,
                "Unexpected Display Lab archive inventory")
        require(all(stat.S_ISREG(x.external_attr >> 16) and x.file_size > 0 and not x.flag_bits & 1 for x in entries)
                and sum(x.file_size for x in entries) < 64*1024*1024, "Unsafe archive members")
        files = {k: z.read(k) for k in NAMES}
    q = json.loads(files[QUAL])
    require(q["source"] == SOURCE and q["hardware_verified"] is False and q["simulation_passed"] is True
            and q["timing_passed"] is True and q["tns_zero"] is True and q["artifact"] == 16388195246,
            "Incorrect qualification or source")
    require(set(q["files"]) == NAMES - {QUAL}, "Incomplete qualification inventory")
    for k, meta in q["files"].items():
        require(meta == {"bytes": len(files[k]), "sha256": sha(files[k])}, "Incorrect file digest: " + k)
    require(len(files[CORE]) == 2424232 and sha(files[CORE]) == "27366fd36848a8485eb797566b68f41989473cc371c3d45e7f49e59af36ebfff", "RBF differs from original")
    report = files[REPORT].decode()
    rows = re.findall(r"^Type\s*:\s*(.*?) Model (Setup|Hold|Recovery|Removal|Minimum Pulse Width) '([^']+)'\s*\nSlack\s*:\s*([-+]?\d+(?:\.\d+)?)\s*\nTNS\s*:\s*([-+]?\d+(?:\.\d+)?)\s*$", report, re.M)
    require(len(rows) == len(re.findall(r"^Type\s*:", report, re.M)), "Unparsed TimeQuest row")
    require({(a,b) for a,b,*_ in rows} == {(a,b) for a in MODELS for b in CATEGORIES}, "Incomplete multicorner timing")
    require(all(float(r[3]) >= 0 and float(r[4]) == 0 for r in rows), "TimeQuest violation")
    require(all(any(r[0] == m and r[1] == c and "emu|pll" in r[2] for r in rows)
                for m in MODELS for c in ("Setup","Hold")), "Missing core clock timing")
    simulation = files[DOC+"evidence/simulation.log"].decode()
    require(all(t in simulation for t in ("PASS Laggy presence, synchronized trigger, timing, statistics, average, pause, timeout, disconnect",
                                        "PASS raster", "PASS sequential decimal conversion", "PASS emu elaboration")), "Incomplete simulation")
    return files

def install(archive, root):
    files = verified(archive)
    require(root.is_dir(), "Missing target root")
    for k, b in files.items():
        p = root / k
        require(not p.is_symlink() and all(not x.is_symlink() for x in p.parents if x != root.parent), "Unsafe target path")
        require(not p.exists() or (p.is_file() and p.read_bytes() == b), "Refuse to replace another file: " + k)
    existing = [p for p in (root / "_Enhanced SNAC+LLAPI/_Utilities").glob("*.rbf")
                if "display_lab" in p.name.lower()]
    require(all(p == root / CORE for p in existing), "Another Display Lab RBF exists")
    for k, b in files.items():
        p = root / k
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            p.write_bytes(b)
    print("PASS Display Lab original RBF, timing, source and experimental evidence staged:", len(files))

if __name__ == "__main__":
    install(Path(sys.argv[1]), Path(sys.argv[2]).resolve())
