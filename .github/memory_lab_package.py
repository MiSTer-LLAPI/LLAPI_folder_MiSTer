#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage only the verified experimental Memory Lab package after folder migration."""
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import sys
import zipfile

PIN = "eeec0564ca5cee2dadd6666d9b5ff021962e23ebdcafd0647895a8efd2ca2f24"
SOURCE = "e309111cca1ec3df9430812a1a839eb9991afb5e"
CORE = "_Enhanced SNAC+LLAPI/_Utilities/Memory_Lab_20261210.rbf"
DOC = "docs/Memory-Lab/20261210-e309111cca1e/"
REPORT = DOC + "evidence/Memory_Lab.sta.summary"
QUAL = DOC + "evidence/qualification.json"
NAMES = {CORE} | {DOC + name for name in (
    'LICENSE',
    'MISTER_LICENSE',
    'README.md',
    'evidence/Memory_Lab.fit.summary',
    'evidence/Memory_Lab.sta.rpt',
    'evidence/Memory_Lab.sta.summary',
    'evidence/fixed-detail.txt',
    'evidence/qualification.json',
    'evidence/simulation.log',
    'evidence/timing-gate.txt',
    'evidence/worst-setup.txt',
    'source/MemoryLab-sources.tar.gz',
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
    require(sha(data) == PIN, "Memory Lab package digest mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        require(len(entries) == len(NAMES) and set(z.namelist()) == NAMES,
                "Unexpected Memory Lab archive inventory")
        require(all(stat.S_ISREG(x.external_attr >> 16) and x.file_size > 0 and not x.flag_bits & 1 for x in entries)
                and sum(x.file_size for x in entries) < 64*1024*1024, "Unsafe archive members")
        files = {k: z.read(k) for k in NAMES}
    q = json.loads(files[QUAL])
    require(q["source"] == SOURCE and q["hardware_verified"] is False and q["simulation_passed"] is True
            and q["timing_passed"] is True and q["tns_zero"] is True and q["artifact"] == 16444046243,
            "Incorrect qualification or source")
    require(set(q["files"]) == NAMES - {QUAL}, "Incomplete qualification inventory")
    for k, meta in q["files"].items():
        require(meta == {"bytes": len(files[k]), "sha256": sha(files[k])}, "Incorrect file digest: " + k)
    require(len(files[CORE]) == 2814476 and sha(files[CORE]) == "660423a06326d1b8489d32efa9875b9a320a497925b1a3db423c8f3dcbccc519", "RBF differs from original")
    report = files[REPORT].decode()
    rows = re.findall(r"^Type\s*:\s*(.*?) Model (Setup|Hold|Recovery|Removal|Minimum Pulse Width) '([^']+)'\s*\nSlack\s*:\s*([-+]?\d+(?:\.\d+)?)\s*\nTNS\s*:\s*([-+]?\d+(?:\.\d+)?)\s*$", report, re.M)
    require(len(rows) == len(re.findall(r"^Type\s*:", report, re.M)), "Unparsed TimeQuest row")
    require({(a,b) for a,b,*_ in rows} == {(a,b) for a in MODELS for b in CATEGORIES}, "Incomplete multicorner timing")
    require(all(float(r[3]) >= 0 and float(r[4]) == 0 for r in rows), "TimeQuest violation")
    require(all(any(r[0] == m and r[1] == c and "emu|clock_unit|pll|" in r[2] for r in rows)
                for m in MODELS for c in ("Setup","Hold")), "Missing core clock timing")
    simulation = files[DOC+"evidence/simulation.log"].decode()
    require(all(t in simulation for t in ("PASS JT 48 MHz", "PASS JT 96 MHz",
            "PASS brief PLL loss", "PASS automatic mode", "PASS ml_mem disabled",
            "PASS MemTest default", "All simulation checks passed")), "Incomplete simulation")
    require(q["seed"] == 1 and q["attempt"] == 1 and q["run"] == 48620486784
            and q["rows"] == len(rows) == 164, "Source qualification mismatch")
    require(b"PASS timing gate" in files[DOC+"evidence/timing-gate.txt"], "Timing gate failed")
    return files

def install(archive, root):
    files = verified(archive)
    require(root.is_dir(), "Missing target root")
    for k, b in files.items():
        p = root / k
        require(not p.is_symlink() and all(not x.is_symlink() for x in p.parents if x != root.parent), "Unsafe target path")
        require(not p.exists() or (p.is_file() and p.read_bytes() == b), "Refuse to replace another file: " + k)
    existing = [p for p in (root / "_Enhanced SNAC+LLAPI/_Utilities").glob("*.rbf")
                if "memory_lab" in p.name.lower()]
    require(all(p == root / CORE for p in existing), "Another Memory Lab RBF exists")
    for k, b in files.items():
        p = root / k
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            p.write_bytes(b)
    print("PASS Memory Lab original RBF, timing, source and experimental evidence staged:", len(files))

if __name__ == "__main__":
    install(Path(sys.argv[1]), Path(sys.argv[2]).resolve())
