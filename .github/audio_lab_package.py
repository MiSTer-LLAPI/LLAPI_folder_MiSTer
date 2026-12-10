#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate a pinned Audio Lab SD archive and stage only its managed files.

No package code is imported or executed. Never writes the live menu directory.
One RBF is staged before update_distribution.sh's two Enhanced directory moves.
"""
import argparse
import datetime
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tempfile
import zipfile

from llapi_tool_package import parse_timing

FINAL = "_Enhanced SNAC+LLAPI/_Utilities"
STAGE = "_LLAPI Enhanced/_Utilities"
RUNTIME = "games/AudioLab"
MANIFEST = RUNTIME + "/manifest.json"
APP = RUNTIME + "/audiolab"
LAUNCH = {
    "Scripts/Audio_Lab.sh": "package/Audio_Lab.sh",
    "Scripts/Audio_Lab_Autostart.sh": "package/Audio_Lab_Autostart.sh",
    RUNTIME + "/audio_lab_launch.sh": "package/audio_lab_launch.sh",
}
DEMOS = {
    RUNTIME + "/Demos/Photon Drift.mod": "3d1f71ac198cec21051e6e18cf08459e607b5ab6750748409949e93b6a045046",
    RUNTIME + "/Demos/Photon Drift.mid": "13dd3712272f145360b40d270cfff6eaba455a416a139bc99197e48833cc65d7",
}
MAX_BYTES = 256 * 1024 * 1024
MAX_FILES = 8192
REPORTS = {"AudioLab.sta.rpt", "AudioLab.fit.rpt", "AudioLab.sta.summary",
           "AudioLab.fit.summary", "AudioLab.flow.rpt", "AudioLab.map.rpt",
           "compile.log", "sta.log", "timing.log", "quartus-version.txt",
           "hardware-evidence.json", "qualification.json"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(data):
    return {"bytes": len(data), "sha256": sha(data)}


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=unique)


def safe(name):
    p = PurePosixPath(name)
    require(name and name == str(p) and not p.is_absolute() and ".." not in p.parts
            and "\\" not in name and ":" not in name and not any(ord(c) < 32 for c in name),
            "Unsafe archive path: " + repr(name))
    return name


def unpack(path, pinned):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= MAX_BYTES,
            "Unsafe archive or size")
    payload = path.read_bytes()
    require(re.fullmatch("[a-f0-9]{64}", pinned) and sha(payload) == pinned,
            "Audio Lab ZIP differs from its release pin")
    files, seen = {}, set()
    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        require(0 < len(zf.infolist()) <= 64 and sum(x.file_size for x in zf.infolist()) <= MAX_BYTES,
                "Unexpected archive size")
        for entry in zf.infolist():
            name = safe(entry.filename)
            require(entry.orig_filename == name and name.casefold() not in seen
                    and stat.S_ISREG(entry.external_attr >> 16) and entry.file_size > 0
                    and not entry.flag_bits & 1, "Nonregular, duplicate or encrypted member: " + name)
            seen.add(name.casefold())
            files[name] = zf.read(entry)
    return files


def check_sources(payload, manifest, files, docs):
    src, seen, total = {}, set(), 0
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as tar:
        for member in tar:
            name = safe(member.name)
            total += member.size
            require(name.startswith("AudioLab/") and member.isfile() and not member.issparse()
                    and name.casefold() not in seen and total <= MAX_BYTES and len(seen) < MAX_FILES,
                    "Unsafe or oversized source archive")
            seen.add(name.casefold())
            src[name[len("AudioLab/"):]] = tar.extractfile(member).read()
    text = src.pop("SOURCE_MANIFEST.json")
    require(sha(text) == manifest["source_manifest_sha256"], "Wrong source inventory digest")
    inventory = decode(text)
    require(inventory["source"] == manifest["source"] and set(inventory["files"]) == set(src),
            "Source inventory does not match release")
    for name, data in src.items():
        r = inventory["files"][name]
        git_blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\x00" + data).hexdigest()
        require(r["bytes"] == len(data) and r["sha256"] == sha(data) and r["git_blob"] == git_blob
                and r["git_mode"] in {"100644", "100755"}, "Unverified source: " + name)
    required = {"native/core/AudioLab.sv", "native/core/LICENSE", "native/player/CMakeLists.txt",
                "native/player/src/main.c", "native/player/LICENSE", "native/hybrid/rtl/hybrid_host.sv",
                "native/hybrid/hps/LICENSE", "native/hybrid/LICENSE", "native/hybrid/rtl/jtopl/LICENSE",
                "native/vendor/libxmp/docs/COPYING", "tools/qualify_native.py",
                "tools/package_audio_lab.py", ".github/workflows/native.yml", "LICENSE", "package/INSTALL.md",
                "tests/eq_tb.sv", "native/player/test/fixtures.py"}
    require(required <= src.keys(), "Corresponding sources or licenses incomplete")
    for runtime, source_name in LAUNCH.items():
        require(files[runtime] == src[source_name], "Launcher differs from source: " + runtime)
    for runtime, pin in DEMOS.items():
        source_name = "package/" + runtime.removeprefix(RUNTIME + "/")
        require(files[runtime] == src[source_name] and sha(files[runtime]) == pin,
                "Original demo differs from pinned source: " + runtime)
    require(files[docs + "INSTALL.md"] == src["package/INSTALL.md"] and files[docs + "LICENSE"] == src["LICENSE"],
            "Install guide or license differs from source")
    for name, data in files.items():
        if name.startswith(docs + "guide/"):
            require(any(PurePosixPath(k).name == PurePosixPath(name).name and data == v for k, v in src.items()),
                    "Guide is not part of corresponding source")


def check_timing(text):
    parsed = parse_timing(text)
    require(parsed["accepted"], "TimeQuest did not pass all five categories: " + repr(parsed["errors"]))
    # TimeQuest 17/20 use Clock; Slack; End Point TNS, with mixed N/A rows.
    # Count only measured paths in per-corner panels; all must have zero TNS.
    panel = None
    indices = None
    measured = set()
    for line in text.splitlines():
        if not line.lstrip().startswith(";"):
            continue
        cells = [s.strip() for s in line.strip().strip(";").split(";")]
        if len(cells) == 1:
            panel = None
            indices = None
            m = re.fullmatch(r"((?:Slow|Fast)\s+.+?\s+Model)\s+(Setup|Hold|Recovery|Removal|Minimum Pulse Width) Summary",
                             cells[0], re.I)
            if m:
                panel = (m.group(1), m.group(2).lower())
            continue
        if panel is None:
            continue
        headers = [s.lower() for s in cells]
        if "slack" in headers:
            tns = [i for i, h in enumerate(headers) if h == "tns" or h.endswith(" tns")]
            require(len(tns) == 1, "Missing or ambiguous TNS column")
            indices = (headers.index("slack"), tns[0])
            continue
        require(indices is not None and max(indices) < len(cells), "Incomplete TNS row")
        slack, value = (cells[i] for i in indices)
        if slack.upper() == "N/A":
            continue
        require(value.upper() != "N/A" and math.isfinite(float(value)) and float(value) == 0,
                "TNS not zero in " + repr(panel))
        measured.add(panel)
    required = {(corner, category) for corner, cats in parsed["corners"].items() for category in cats}
    require(required == measured, "Missing TNS evidence at one or more corners")


def validate(files, source):
    manifest = decode(files[MANIFEST])
    require(manifest["schema"] == 1 and manifest["project"] == "Audio Lab"
            and manifest["core_name"] == "AudioLab" and manifest["app_path"] == APP,
            "Not an Audio Lab release")
    require(re.fullmatch("[0-9a-f]{40}", source) and manifest["source"] == source, "Wrong audio source pin")
    require(re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+(?:[-.][a-zA-Z0-9]+)*", manifest["version"]), "Bad version")
    date = manifest["date"]
    require(datetime.datetime.strptime(date, "%Y%m%d").strftime("%Y%m%d") == date, "Bad date")
    core = FINAL + "/Audio_Lab_" + date + ".rbf"
    docs = "docs/Audio-Lab/" + date + "-" + source[:12] + "/"
    require(manifest["rbf_path"] == core and files[RUNTIME + "/core.path"] == (core + "\n").encode(),
            "Incorrect RBF location")
    require(set(manifest["files"]) == set(files) - {MANIFEST}, "Manifest coverage mismatch")
    required = {core, APP, RUNTIME + "/core.path", docs + "INSTALL.md", docs + "LICENSE",
                docs + "source/AudioLab-sources.tar.gz", docs + "evidence/qualification.json",
                docs + "evidence/AudioLab.sta.rpt", docs + "evidence/AudioLab.fit.rpt", *LAUNCH, *DEMOS}
    require(required <= files.keys(), "Incomplete Audio Lab release")
    guides = set()
    for name, spec in manifest["files"].items():
        require(record(files[name]) == spec and type(spec["bytes"]) is int, "Wrong file hash/size: " + name)
        if name in required:
            continue
        if name in {docs + "evidence/" + r for r in REPORTS}:
            continue
        if re.fullmatch(re.escape(docs) + r"guide/[A-Za-z0-9_.-]+[.](?:md|txt|pdf)", name, re.I):
            guides.add(name)
            continue
        raise ValueError("Unexpected release path: " + name)
    require(guides, "Missing user guide")
    app = files[APP]
    require(1024 * 1024 <= len(files[core]) <= 8 * 1024 * 1024 and len(app) >= 512
            and app[:6] == bytes.fromhex("7f454c460101") and app[18:20] == b"\x28\x00",
            "Invalid RBF size or non-ARM app")
    gate = decode(files[docs + "evidence/qualification.json"])
    require(gate["source"] == source and gate["version"] == manifest["version"]
            and gate["rbf_sha256"] == sha(files[core]) and gate["app_sha256"] == sha(app)
            and gate["simulation_passed"] is True and gate["timing_passed"] is True,
            "Qualification receipt does not match the distributed artifacts")
    require(type(gate["hardware_verified"]) is bool and gate["hardware_verified"] is manifest["hardware_verified"]
            and manifest["channel"] in {"experimental", "stable"}, "Ambiguous release status")
    if manifest["channel"] == "stable":
        require(gate["hardware_verified"] and gate["hardware_evidence_sha256"] ==
                sha(files[docs + "evidence/hardware-evidence.json"]), "Missing verified physical evidence")
    check_timing(files[docs + "evidence/AudioLab.sta.rpt"].decode(errors="replace"))
    check_sources(files[docs + "source/AudioLab-sources.tar.gz"], manifest, files, docs)
    return manifest


def install(args):
    files = unpack(args.archive, args.sha256)
    manifest = validate(files, args.source)
    target = args.target.resolve(strict=True)
    require(target.is_dir() and not args.target.is_symlink(), "Unsafe staging directory")
    require(not any((target / d).exists() for d in ("_SNAC+LLAPI Enhanced", "_Enhanced SNAC+LLAPI")),
            "Must install before the Enhanced directory moves")
    rbf = manifest["rbf_path"]
    core = STAGE + "/" + PurePosixPath(rbf).name
    files[core] = files.pop(rbf)
    # There must be exactly one dated Audio Lab core. Never remove a user's
    # renamed build or an older distribution blindly: this is fresh staging.
    if (target / STAGE).is_dir():
        for child in (target / STAGE).iterdir():
            if re.fullmatch(r"Audio_Lab_[0-9]{8}[.]rbf", child.name, re.I):
                require(child.name == PurePosixPath(core).name, "Unexpected Audio Lab predecessor in staging")
    for name, payload in files.items():
        path = target / name
        require(target in path.resolve().parents, "Destination escapes staging directory")
        p = path
        while p != target:
            require(not p.is_symlink(), "Symlink collision: " + str(p))
            require(p == path or not p.exists() or p.is_dir(), "Non-directory ancestor: " + str(p))
            p = p.parent
        if path.exists():
            require(path.is_file() and path.read_bytes() == payload, "Refusing to overwrite: " + name)
    if not args.check_only:
        for name, payload in files.items():
            path = target / name
            if path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                temporary = Path(f.name)
                f.write(payload)
            try:
                temporary.chmod(0o755 if name in LAUNCH or name == APP else 0o644)
                os.link(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
            require(path.read_bytes() == payload, "Read-back failed: " + name)
    return {"source": args.source, "version": manifest["version"], "channel": manifest["channel"],
            "hardware_verified": manifest["hardware_verified"], "check_only": args.check_only,
            "files": len(files), "staging": core, "public": rbf}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install"])
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="Reviewed SHA-256 of the exact SD-root ZIP")
    parser.add_argument("--source", required=True, help="Reviewed full source commit")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(install(args), sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, EOFError, tarfile.TarError, zipfile.BadZipFile) as exc:
        parser.exit(1, "Audio Lab install: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
