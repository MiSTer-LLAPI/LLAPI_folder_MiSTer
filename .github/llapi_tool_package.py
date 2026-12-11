#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Package and install a build-verified LLAPI Tool without publishing anything.

The embedded timing reader is adapted from LLAPI Test / N64 LLAPI build tooling.
Every install rechecks the original report, build receipt, binary, and complete
staged source hashes. Physical controller validation remains pending.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import tempfile
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

DRIVER_SHA256 = "b03acafd0f92f50ce86f5c838a8c5bf5f6a4474bab43e2cb3181b28a9aadaf02"
LEGACY_DRIVER_SHA256 = "2406eaefbb70e9b03e830ceafca8411b0c466545cce79f5979837eb50865ab10"
TEMPLATE_COMMIT = "d6324f239f43d3b357ddcd82326e10533e32af6e"
DEFAULT_CHANNEL = "llapi12"
EXPERIMENTAL_CHANNEL = "llapi13_experimental"
LAB_CHANNEL = "controller_lab"
# Keep historical packages verifiable while admitting the reviewed
# revisions. The selected version always comes from the original build receipt;
# packaging must never relabel an older binary as the latest revision.
RELOCATED_LAB_VERSIONS = ("1.1.3", "1.2.0")
LAB_VERSIONS = ("1.1", "1.1.1", "1.1.2", *RELOCATED_LAB_VERSIONS)
CHANNEL_PREFIXES = {
    DEFAULT_CHANNEL: "LLAPI_Tool",
    EXPERIMENTAL_CHANNEL: "LLAPI_Tool_13_Experimental",
    LAB_CHANNEL: "Controller_Lab",
}
LAB_CORE_NAMES = ["Controller Lab", "LLAPI Laboratory", "LLAPI Tool", "BlisSTerUpdater"]
V13_DRIVER_SOURCE = "rtl/llapi_enhanced_v13.sv"
LEGACY_DRIVER_SOURCE = "rtl/llapi_legacy_josh.sv"
V13_DRIVER_VERSIONS = ["legacy-josh", "1.2", "1.3-experimental"]
FIRMWARE_SHA256 = "9b1069c149c2712a9e0aa020e58f7626224ff352f0e0df49b705a9a84d660a34"
PROGRAMMER_SHA256 = "98260024c821b3fe7a08188c9edbe0013b88c52c5f8b39508485f3a9ac4c8b3d"
UPDATER_COMMIT = "dc186e4a736ef28dc7af6c59814260fc1d6555ed"
UPDATER_SOURCE_SHA256 = "710b16b4ee6b9a749b02ca384577d4653cabeb924ee6f4e63631ec4e62a2c943"
FIRMWARE_ROOT = PurePosixPath("LLAPITool/Firmware")
FIRMWARE_MANIFEST = str(FIRMWARE_ROOT / "manifest.json")
FIRMWARE_SOURCES = {
    "firmware/host/blisster_updater.py": "LLAPITool/Firmware/host/blisster_updater.py",
    "firmware/install/install.py": "LLAPITool/Firmware/install.py",
    "firmware/install/start.sh": "LLAPITool/Firmware/start.sh",
    "firmware/install/llapi_tool_firmware_install.sh": "Scripts/llapi_tool_firmware_install.sh",
    **{"firmware/" + name: str(FIRMWARE_ROOT / name) for name in (
        "package/3.0.034.1.hex", "package/blisSTer_flash",
        "README.md", "NOTICE.md", "LICENSE", "PROVENANCE.json",
        "reference/FIRMWARE-3.0.034.1.md", "reference/PROTOCOL.md",
        "reference/NOTICE.md", "reference/UPSTREAM_LICENSE.txt", "reference/upstream-source.tar.gz",
    )},
}
MAX_PACKAGE_BYTES = 512 * 1024 * 1024
MAX_SOURCE_BYTES = 256 * 1024 * 1024
STAGING = PurePosixPath("_LLAPI Enhanced/_Utilities")
FINAL = PurePosixPath("_SNAC+LLAPI Enhanced/_Utilities")
RELOCATED_FINAL = PurePosixPath("_Enhanced SNAC+LLAPI/_Utilities")
RELOCATION_INSTALLER_SOURCE = "firmware/install/install.py"
RELOCATION_INSTALLER_RUNTIME = "LLAPITool/Firmware/install.py"
RELOCATION_INSTALLER_ORIGINAL_SHA256 = "0b5ecbea2d3b24d603c7b1d8cfa676d5a9caa1b96e9bca23eaba9a0362536f6a"
RELOCATION_INSTALLER_DERIVED_SHA256 = "3c170bca24efa3c99f163387124962676a49f1bbb67dbddd1c655b9600b1bf35"
RELOCATION_ORIGINAL_LINE = b'CORE_PREFIX = "_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_"\n'
RELOCATION_DERIVED_LINE = b'CORE_PREFIX = "_Enhanced SNAC+LLAPI/_Utilities/Controller_Lab_"\n'
DOCS = PurePosixPath("docs/LLAPI-Tool")
SOURCE_ARCHIVE = "source/LLAPITest-sources.tar.gz"
BUILD_RECEIPT = "evidence/source_identity.json"
TIMING_RECEIPT = "evidence/timing-summary.json"
LICENSES = ("LICENSE", "DRIVER_LICENSE", "MISTER_LICENSE", "NOTICE.md")
REQUIRED_SOURCES = {
    "LLAPITest.sv", "LLAPITest.qsf", "LLAPITest.qpf", "LLAPITest.sdc", "files.qip",
    "BUILD.txt", "provenance/build.py", "provenance/timing.py", "provenance/llapi-test.yml",
    "rtl/llapi_enhanced.sv", "rtl/llapi_usb_input.sv", "rtl/llapi_usb_rumble_test.sv",
    "source_identity.json", *LICENSES,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def relative(value):
    require(isinstance(value, str) and value and "\\" not in value
            and not any(ord(c) < 32 for c in value) and ":" not in value,
            "Invalid relative path")
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts
            and path.as_posix() == value and value != ".", "Unsafe relative path: " + value)
    return path


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(payload):
    return json.loads(payload, object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Non-finite JSON: " + value)))


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def valid_date(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{8}", value), "Invalid release date")
    datetime.strptime(value, "%Y%m%d")
    return value


def channel_prefix(channel):
    require(isinstance(channel, str) and channel in CHANNEL_PREFIXES,
            "Unsupported LLAPI Tool channel")
    return CHANNEL_PREFIXES[channel]


def package_channel(manifest):
    require(isinstance(manifest, dict), "Invalid package manifest schema")
    schema = manifest.get("schema_version")
    require(type(schema) is int and schema in (1, 2, 3), "Unsupported package schema")
    fields = {"schema_version", "project", "source_repository", "source_commit", "date",
              "menu_name", "hardware_validation", "files"}
    if schema in (2, 3):
        fields.add("channel")
    if schema == 3:
        fields.add("version")
    require(set(manifest) == fields, "Invalid package manifest schema")
    # Schema 1 and all of its paths remain the published 1.2 reference format.
    # Schema 2 preserves the historical separately named 1.3 experiment.
    # Schema 3 is the single Controller Lab core, with all three drivers inside.
    channel = DEFAULT_CHANNEL if schema == 1 else manifest["channel"]
    require(schema == 1 or (schema == 2 and channel == EXPERIMENTAL_CHANNEL)
            or (schema == 3 and channel == LAB_CHANNEL),
            "Unsupported LLAPI Tool channel")
    channel_prefix(channel)
    if schema == 3:
        require(isinstance(manifest["version"], str) and manifest["version"] in LAB_VERSIONS,
                "Unexpected Controller Lab revision")
    return channel


def documentation_path(manifest):
    channel = package_channel(manifest)
    root = (PurePosixPath("docs/Controller-Lab") if channel == LAB_CHANNEL
            else DOCS if channel == DEFAULT_CHANNEL else DOCS / channel)
    return root / (manifest["date"] + "-" + manifest["source_commit"][:12])


def final_directory(channel, version=None):
    # Historical channels/revisions keep their exact package and runtime bytes.
    return RELOCATED_FINAL if channel == LAB_CHANNEL and version in RELOCATED_LAB_VERSIONS else FINAL


def relocation_record(menu_name, version):
    require(version in RELOCATED_LAB_VERSIONS, "Unexpected Controller Lab relocation revision")
    return {
        "schema_version": 1, "channel": LAB_CHANNEL, "version": version,
        "legacy_rbf_path": str(FINAL / menu_name),
        "public_rbf_path": str(RELOCATED_FINAL / menu_name),
        "installer_derivation": {
            "source_path": RELOCATION_INSTALLER_SOURCE,
            "runtime_path": RELOCATION_INSTALLER_RUNTIME,
            "original_sha256": RELOCATION_INSTALLER_ORIGINAL_SHA256,
            "derived_sha256": RELOCATION_INSTALLER_DERIVED_SHA256,
            "operation": "replace-one-exact-CORE_PREFIX-line",
            "original_line": RELOCATION_ORIGINAL_LINE.decode().rstrip("\n"),
            "derived_line": RELOCATION_DERIVED_LINE.decode().rstrip("\n"),
        },
    }


def firmware_runtime(manifest, sources, binary):
    """Derive install bytes only from the compiled clean source archive."""
    require(set(FIRMWARE_SOURCES) <= sources.keys(), "Incomplete firmware companion source bundle")
    require(digest(sources["firmware/package/3.0.034.1.hex"]) == FIRMWARE_SHA256
            and digest(sources["firmware/package/blisSTer_flash"]) == PROGRAMMER_SHA256,
            "Historical firmware/programmer pins differ")
    provenance = decode(sources["firmware/PROVENANCE.json"])
    require(provenance.get("repository") == "https://github.com/MiSTer-LLAPI/blisSTer_flash"
            and provenance.get("commit") == UPDATER_COMMIT
            and provenance.get("source_archive") == {
                "path": "reference/upstream-source.tar.gz", "sha256": UPDATER_SOURCE_SHA256}
            and digest(sources["firmware/reference/upstream-source.tar.gz"]) == UPDATER_SOURCE_SHA256,
            "Original firmware-updater source provenance differs")
    runtime = {name: sources[source] for source, name in FIRMWARE_SOURCES.items()}
    channel = package_channel(manifest)
    final = final_directory(channel, manifest.get("version"))
    if final == RELOCATED_FINAL:
        # This reviewed distribution-only derivation never changes the source
        # archive, its receipt, or the compiled RBF. Both exact byte streams
        # are pinned; no archived Python is imported or executed.
        original = sources[RELOCATION_INSTALLER_SOURCE]
        require(digest(original) == RELOCATION_INSTALLER_ORIGINAL_SHA256,
                "Unexpected Controller Lab relocation installer source")
        require(original.count(RELOCATION_ORIGINAL_LINE) == 1,
                "Relocation requires exactly one original CORE_PREFIX line")
        derived = original.replace(RELOCATION_ORIGINAL_LINE, RELOCATION_DERIVED_LINE, 1)
        require(digest(derived) == RELOCATION_INSTALLER_DERIVED_SHA256,
                "Derived Controller Lab relocation installer differs")
        runtime[RELOCATION_INSTALLER_RUNTIME] = derived
    rbf_path = str(final / manifest["menu_name"])
    laboratory = channel == LAB_CHANNEL
    bundle = {
        "schema_version": 1, "project": "Controller Lab Firmware" if laboratory else "LLAPI Tool Firmware",
        "source_commit": manifest["source_commit"], "timing_accepted": True,
        "hardware_validated": False, "firmware_hardware_validated": False,
        "default_mode": "check-only", "target_firmware": "3.0.034.1",
        "supported_core_names": LAB_CORE_NAMES if laboratory else ["LLAPI Tool", "BlisSTerUpdater"],
        "rbf_path": rbf_path,
        "files": {name: digest(payload) for name, payload in runtime.items()},
    }
    if final == RELOCATED_FINAL:
        bundle["distribution"] = relocation_record(manifest["menu_name"], manifest["version"])
    bundle["files"][rbf_path] = digest(binary)
    runtime[FIRMWARE_MANIFEST] = json_bytes(bundle)
    return runtime


def source_files(payload):
    files = {}
    seen = set()
    total = 0
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        for member in archive:
            path = relative(member.name)
            require(path.parts[0] == "LLAPITest" and len(path.parts) > 1,
                    "Unexpected source archive root")
            name = PurePosixPath(*path.parts[1:]).as_posix()
            require(name.casefold() not in seen and member.isfile(),
                    "Duplicate or nonregular source member: " + name)
            seen.add(name.casefold())
            total += member.size
            require(total <= MAX_SOURCE_BYTES, "Expanded source archive too large")
            files[name] = archive.extractfile(member).read()
    require(REQUIRED_SOURCES | {"source_hashes.json"} <= files.keys(),
            "Incomplete staged source/license/provenance archive")
    hashes = decode(files["source_hashes.json"])
    require(isinstance(hashes, dict) and set(hashes) == set(files) - {"source_hashes.json"},
            "Source hash manifest does not cover every archived file")
    for name, value in hashes.items():
        relative(name)
        require(value == digest(files[name]), "Source hash mismatch: " + name)
    require(hashes["rtl/llapi_enhanced.sv"] == DRIVER_SHA256, "Released driver differs from its pin")
    return files


def verify(manifest, files):
    channel = package_channel(manifest)
    project = "Controller Lab" if channel == LAB_CHANNEL else "LLAPI Tool"
    require(manifest["project"] == project and manifest["hardware_validation"] == "pending",
            "Package cannot claim physical validation")
    require(isinstance(manifest["source_repository"], str) and
            re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", manifest["source_repository"]),
            "Invalid source repository")
    require(isinstance(manifest["source_commit"], str) and
            re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"]), "Invalid source commit")
    valid_date(manifest["date"])
    require(manifest["menu_name"] == channel_prefix(channel) + "_" + manifest["date"] + ".rbf",
            "Unexpected utility filename")
    require(isinstance(manifest["files"], dict) and set(manifest["files"]) == set(files),
            "Archive files differ from manifest")
    require(sum(len(data) for data in files.values()) <= MAX_PACKAGE_BYTES, "Package too large")
    seen = set()
    for name, payload in files.items():
        path = relative(name)
        require(name.casefold() not in seen, "Case-colliding archive member")
        seen.add(name.casefold())
        allowed_roots = {"binary", "evidence", "source", "licenses", "documents"}
        if channel in (EXPERIMENTAL_CHANNEL, LAB_CHANNEL):
            allowed_roots.add("runtime")
        require(path.parts[0] in allowed_roots,
                "Unexpected package member: " + name)
        spec = manifest["files"][name]
        require(isinstance(spec, dict) and set(spec) == {"bytes", "sha256"}
                and type(spec["bytes"]) is int and spec["bytes"] == len(payload)
                and spec["sha256"] == digest(payload), "File hash/size mismatch: " + name)
    rbf_name = "binary/" + manifest["menu_name"]
    require({rbf_name, BUILD_RECEIPT, TIMING_RECEIPT, SOURCE_ARCHIVE,
             "evidence/compile.log", "evidence/timing.log", "evidence/quartus-version.txt",
             "documents/README.md"} <= files.keys(), "Missing build/source evidence")
    require({name for name in files if name.lower().endswith(".rbf")} == {rbf_name},
            "Package must contain exactly one RBF")
    build = decode(files[BUILD_RECEIPT])
    timing = decode(files[TIMING_RECEIPT])
    build_projects = {"Controller Lab"} if channel == LAB_CHANNEL else {"LLAPI Test", "LLAPI Tool"}
    require(build["project"] in build_projects
            and build["source_commit"] == manifest["source_commit"]
            and build["source_dirty"] is False, "Wrong or dirty compiled source")
    if channel == LAB_CHANNEL:
        require(build.get("version") == manifest["version"], "Compiled Controller Lab revision differs")
    require(build["physical_hardware_validated"] is False and build["experimental"] is True,
            "Original build does not preserve pending hardware validation")
    require(build["template_commit"] == TEMPLATE_COMMIT
            and build["enhanced_driver_sha256"] == DRIVER_SHA256, "Source pins differ")
    require(all(type(build[key]) is int and build[key] == 0 for key in ("compile_exit", "timing_exit"))
            and build["timing_accepted"] is True, "Compilation and timing must both have passed")
    compiled_prefix = "Controller_Lab_" if channel == LAB_CHANNEL else "LLAPITest_"
    require(files[rbf_name] and build["rbf_sha256"] == digest(files[rbf_name])
            and build["rbf"] == compiled_prefix + manifest["source_commit"][:12] + ".rbf",
            "RBF differs from the original build receipt")
    version = files["evidence/quartus-version.txt"].decode().strip()
    require(version == build["quartus_actual"] and
            re.search(r"Version 20\.1\.1 Build 720.*Lite Edition", version), "Wrong Quartus evidence")
    report_name = relative(timing["report"])
    require(len(report_name.parts) == 1 and str(report_name) == "LLAPITest.sta.rpt",
            "Unexpected timing report name")
    report = files["evidence/reports/" + str(report_name)]
    require(timing["report_sha256"] == digest(report), "Timing report hash mismatch")
    parsed = decode(json_bytes(parse_timing(report.decode(errors="replace"))))
    require(parsed["accepted"] is True, "Original multicorner report failed: " + "; ".join(parsed["errors"]))
    require(all(timing.get(key) == value for key, value in parsed.items()),
            "Timing summary contradicts original report")
    sources = source_files(files[SOURCE_ARCHIVE])
    require(sources["source_identity.json"] == files[BUILD_RECEIPT],
            "Staged sources belong to another build")
    if channel in (EXPERIMENTAL_CHANNEL, LAB_CHANNEL):
        require(build.get("driver_versions") == V13_DRIVER_VERSIONS,
                "Experimental package must retain Legacy, 1.2 and 1.3 driver versions")
        v13_hash = build.get("enhanced_v13_driver_sha256")
        require(isinstance(v13_hash, str) and re.fullmatch(r"[0-9a-f]{64}", v13_hash)
                and V13_DRIVER_SOURCE in sources
                and v13_hash == digest(sources[V13_DRIVER_SOURCE]),
                "Experimental 1.3 driver differs from its build receipt")
        require(build.get("legacy_driver_sha256") == LEGACY_DRIVER_SHA256
                and LEGACY_DRIVER_SOURCE in sources
                and digest(sources[LEGACY_DRIVER_SOURCE]) == LEGACY_DRIVER_SHA256,
                "Legacy driver differs from the preserved reference")
        runtime = {name.removeprefix("runtime/"): payload for name, payload in files.items()
                   if name.startswith("runtime/")}
        require(runtime == firmware_runtime(manifest, sources, files[rbf_name]),
                "Firmware runtime differs from the compiled source and pinned package")
    else:
        require("enhanced_v13_driver_sha256" not in build and V13_DRIVER_SOURCE not in sources,
                "A 1.3 build requires the separate experimental channel")
    for name in LICENSES:
        require(files.get("licenses/" + name) == sources[name] and sources[name],
                "License/notice differs from compiled source: " + name)
    return build, timing


def write_zip(path, date, files):
    require(not path.exists() and not Path(str(path) + ".sha256").exists(),
            "Preserve the existing package/checksum; choose a fresh output")
    stamp = datetime.strptime(valid_date(date), "%Y%m%d")
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "x", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, payload in sorted(files.items()):
            relative(name)
            item = ZipInfo(name, (stamp.year, stamp.month, stamp.day, 0, 0, 0))
            item.compress_type = ZIP_DEFLATED
            item.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(item, payload, compresslevel=9)
    checksum = digest(path.read_bytes())
    Path(str(path) + ".sha256").write_text(checksum + "  " + path.name + "\n")
    return checksum


def package(args):
    artifacts = args.artifacts.resolve()
    require(artifacts.is_dir(), "Missing final artifact directory")
    require(not args.archive.exists() and not Path(str(args.archive) + ".sha256").exists(),
            "Preserve the existing package/checksum; choose a fresh output")
    valid_date(args.date)
    channel = getattr(args, "channel", DEFAULT_CHANNEL)
    prefix = channel_prefix(channel)
    raw = {}
    for path in sorted(artifacts.rglob("*")):
        require(not path.is_symlink(), "Symlink in build artifacts")
        if path.is_file():
            require(path.stat().st_size <= MAX_PACKAGE_BYTES, "Artifact too large")
            raw[path.relative_to(artifacts).as_posix()] = path.read_bytes()
    require(sum(map(len, raw.values())) <= MAX_PACKAGE_BYTES, "Artifacts too large")
    build = decode(raw["source_identity.json"])
    require(build["source_commit"] == args.source, "Artifacts are not the explicitly selected final source")
    rbf = str(relative(build["rbf"]))
    require("/" not in rbf and {name for name in raw if name.lower().endswith(".rbf")} == {rbf},
            "Stale or extra RBF in artifact directory")
    menu_name = prefix + "_" + args.date + ".rbf"
    files = {"binary/" + menu_name: raw.pop(rbf), SOURCE_ARCHIVE: raw.pop("LLAPITest-sources.tar.gz")}
    files.update({"evidence/" + name: payload for name, payload in raw.items()})
    sources = source_files(files[SOURCE_ARCHIVE])
    files.update({"licenses/" + name: sources[name] for name in LICENSES})
    project = "Controller Lab" if channel == LAB_CHANNEL else "LLAPI Tool"
    final = final_directory(channel, build.get("version"))
    files["documents/README.md"] = (
        "# " + project + "\n\n"
        "Standalone controller laboratory for BlisSTer LLAPI and MiSTer USB/HPS input.\n\n"
        "Compilation and all five multicorner timing categories passed for source `" + args.source + "`. "
        "Physical adapter/controller validation remains pending. Build timing does not confirm "
        "button mapping, rumble movement or motor stop on hardware.\n\n"
        "Menu path: `" + str(final / menu_name) + "`.\n\n"
        "The matching staged project, licenses, compiler output and original timing report "
        "are retained here. The source archive includes BUILD.txt for rebuilding with "
        "Quartus Lite 20.1.1 Build 720.\n").encode()
    manifest = {"schema_version": 1, "project": project, "source_repository": args.source_repository,
                "source_commit": args.source, "date": args.date, "menu_name": menu_name,
                "hardware_validation": "pending",
                "files": {name: {"bytes": len(payload), "sha256": digest(payload)} for name, payload in files.items()}}
    if channel in (EXPERIMENTAL_CHANNEL, LAB_CHANNEL):
        manifest.update(schema_version=3 if channel == LAB_CHANNEL else 2, channel=channel)
        if channel == LAB_CHANNEL:
            manifest["version"] = build.get("version")
        files.update({"runtime/" + name: payload for name, payload in
                      firmware_runtime(manifest, sources, files["binary/" + menu_name]).items()})
        manifest["files"] = {name: {"bytes": len(payload), "sha256": digest(payload)}
                             for name, payload in files.items()}
    verify(manifest, files)
    checksum = write_zip(args.archive, args.date, {"MANIFEST.json": json_bytes(manifest), **files})
    print(json.dumps({"archive": str(args.archive), "sha256": checksum,
                      "source_commit": args.source, "menu_path": str(final / menu_name)}, indent=2))


def load_archive(path, checksum_file):
    require(path.is_file() and not path.is_symlink(), "Missing regular package file")
    require(path.stat().st_size <= MAX_PACKAGE_BYTES, "Compressed package too large")
    checksum = checksum_file.read_text().strip().split()
    require(len(checksum) == 2 and re.fullmatch(r"[0-9a-f]{64}", checksum[0])
            and checksum[1] == path.name and checksum[0] == digest(path.read_bytes()),
            "Package checksum/name mismatch")
    files = {}
    seen = set()
    with ZipFile(path) as archive:
        require(sum(member.file_size for member in archive.infolist()) <= MAX_PACKAGE_BYTES,
                "Expanded package too large")
        for member in archive.infolist():
            name = str(relative(member.filename))
            require(name.casefold() not in seen and not member.is_dir() and not (member.flag_bits & 1)
                    and stat.S_IFMT(member.external_attr >> 16) in (0, stat.S_IFREG),
                    "Duplicate or nonregular ZIP member: " + name)
            seen.add(name.casefold())
            files[name] = archive.read(member)
    manifest = decode(files.pop("MANIFEST.json"))
    verify(manifest, files)
    return manifest, files


def install(args):
    manifest, files = load_archive(args.archive, args.sha256_file)
    channel = package_channel(manifest)
    prefix = channel_prefix(channel)
    target = args.target.resolve()
    require(not any((target / final.parts[0]).exists() for final in (FINAL, RELOCATED_FINAL)),
            "Install before the distribution generator renames the Enhanced directory")
    docs = documentation_path(manifest)
    payloads = {docs / "MANIFEST.json": json_bytes(manifest)}
    payloads.update({docs / relative(name): payload for name, payload in files.items()
                     if not name.startswith(("binary/", "runtime/"))})
    runtime = {relative(name.removeprefix("runtime/")): payload for name, payload in files.items()
               if name.startswith("runtime/")}
    payloads.update(runtime)
    payloads[STAGING / manifest["menu_name"]] = files["binary/" + manifest["menu_name"]]
    # A companion update may replace its previously managed bytes only after
    # validating the previous manifest and every existing runtime file. It
    # never executes helper code, changes startup or stops a running service.
    previous_runtime = {}
    previous_manifest_path = target / FIRMWARE_MANIFEST
    if runtime and previous_manifest_path.exists():
        for path in (previous_manifest_path, *previous_manifest_path.parents):
            if path == target:
                break
            require(not path.is_symlink(), "Existing firmware manifest has a symlink ancestor")
        previous = decode(previous_manifest_path.read_bytes())
        previous_rbf = previous.get("rbf_path", "")
        previous_identity = (previous.get("project"), previous.get("supported_core_names"))
        known_identity = previous_identity in (
            ("LLAPI Tool Firmware", ["LLAPI Tool", "BlisSTerUpdater"]),
            ("Controller Lab Firmware", LAB_CORE_NAMES),
        )
        previous_pattern = (r"/Controller_Lab_[0-9]{8}\.rbf" if previous.get("project") == "Controller Lab Firmware"
                            else r"/LLAPI_(?:Tool|Laboratory)_13_Experimental_[0-9]{8}\.rbf")
        previous_finals = ((FINAL, RELOCATED_FINAL)
                           if previous.get("project") == "Controller Lab Firmware" else (FINAL,))
        require(previous.get("schema_version") == 1 and known_identity
                and previous.get("default_mode") == "check-only"
                and previous.get("hardware_validated") is False
                and previous.get("firmware_hardware_validated") is False
                and previous.get("timing_accepted") is True
                and previous.get("target_firmware") == "3.0.034.1"
                and isinstance(previous_rbf, str)
                and any(re.fullmatch(re.escape(str(final)) + previous_pattern, previous_rbf)
                        for final in previous_finals)
                and isinstance(previous.get("files"), dict)
                and set(previous["files"]) == set(FIRMWARE_SOURCES.values()) | {previous_rbf},
                "Existing firmware service is not a complete managed bundle")
        if previous_rbf.startswith(str(RELOCATED_FINAL) + "/"):
            previous_menu = PurePosixPath(previous_rbf).name
            require(any(previous.get("distribution") == relocation_record(previous_menu, version)
                        for version in RELOCATED_LAB_VERSIONS)
                    and previous["files"][RELOCATION_INSTALLER_RUNTIME] == RELOCATION_INSTALLER_DERIVED_SHA256,
                    "Existing relocated companion derivation differs")
        for name in FIRMWARE_SOURCES.values():
            path = target / name
            for parent in (path, *path.parents):
                if parent == target:
                    break
                require(not parent.is_symlink(), "Existing firmware runtime has a symlink ancestor")
            require(path.is_file() and digest(path.read_bytes()) == previous["files"][name],
                    "Existing firmware runtime was edited or is incomplete: " + name)
            previous_runtime[relative(name)] = previous["files"][name]
        previous_runtime[relative(FIRMWARE_MANIFEST)] = digest(previous_manifest_path.read_bytes())
    for name, payload in payloads.items():
        destination = target / name
        require(target in destination.resolve().parents, "Output escapes destination")
        cursor = destination
        while cursor != target:
            require(not cursor.is_symlink(), "Output has a symlink ancestor")
            cursor = cursor.parent
        if destination.exists():
            require(destination.is_file() and (destination.read_bytes() == payload
                    or (name in runtime and digest(destination.read_bytes()) == previous_runtime.get(name))),
                    "Different release content already exists: " + str(name))
    older = []
    pattern = (r"(?:Controller_Lab|LLAPI_(?:Tool|Laboratory)(?:_13_Experimental)?)_([0-9]{8})\.rbf"
               if channel == LAB_CHANNEL else re.escape(prefix) + r"_([0-9]{8})\.rbf")
    for path in (target / STAGING).glob("*.rbf"):
        # Controller Lab supersedes both former catalog variants. Historical
        # package formats still retain their original per-channel replacement.
        # Only exact dated names are managed; unrelated/user-named cores stay.
        match = re.fullmatch(pattern, path.name)
        if match and path.name != manifest["menu_name"]:
            require(not path.is_symlink() and path.is_file()
                    and (match[1] <= manifest["date"] if channel == LAB_CHANNEL else match[1] < manifest["date"]),
                    "Refusing an unsafe/older utility replacement")
            older.append(path)
    if not args.check_only:
        # All hashes and destination conflicts are checked before the first
        # write. Install the RBF last, then remove older copies of this channel.
        for name, payload in payloads.items():
            destination = target / name
            if destination.exists() and destination.read_bytes() == payload:
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(payload)
            try:
                temporary.replace(destination)
            finally:
                if temporary.exists():
                    temporary.unlink()
            require(destination.read_bytes() == payload, "Installed bytes differ")
        for path in older:
            path.unlink()
    print("Verified LLAPI Tool; " + ("no files installed." if args.check_only else
          "installed before the Enhanced rename. Physical hardware validation remains pending."))


def sd_package(args):
    """Produce the user-facing SD-root ZIP through the verified installer."""
    manifest, _ = load_archive(args.archive, args.sha256_file)
    channel = package_channel(manifest)
    prefix = channel_prefix(channel)
    manifest_name = prefix + "_MANIFEST.json"
    require(args.output.name == prefix + "_MiSTer_" + manifest["date"] + ".zip",
            "Unexpected manual-install ZIP name")
    require(not args.output.exists() and not Path(str(args.output) + ".sha256").exists(),
            "Preserve the existing package/checksum; choose a fresh output")
    docs = documentation_path(manifest)
    final = final_directory(channel, manifest.get("version"))
    rbf_path = str(final / manifest["menu_name"])
    with tempfile.TemporaryDirectory(prefix="llapi-tool-sd-") as temporary:
        target = Path(temporary) / "root"
        install(argparse.Namespace(archive=args.archive, sha256_file=args.sha256_file,
                                   target=target, check_only=False))
        require((target / docs / "MANIFEST.json").read_bytes() == json_bytes(manifest),
                "Input package changed while staging the manual installation")
        (target / "_LLAPI Enhanced").rename(target / final.parts[0])
        files = {}
        for path in sorted(target.rglob("*")):
            require(not path.is_symlink(), "Symlink in manual staging")
            if path.is_file():
                files[path.relative_to(target).as_posix()] = path.read_bytes()
    require({name for name in files if name.lower().endswith(".rbf")} == {rbf_path},
            "Manual package must contain exactly the final utility RBF")
    channel_note = ("Mantem LLAPI_Tool_AAAAMMDD.rbf: e a referencia Legacy/1.2 separada.\n"
                    "Keep LLAPI_Tool_YYYYMMDD.rbf: it is the separate Legacy/1.2 reference.\n\n"
                    "Firmware: executa Scripts/llapi_tool_firmware_install uma vez para instalar o assistente.\n"
                    "Firmware: run Scripts/llapi_tool_firmware_install once to install the companion.\n"
                    "Default CHECK-ONLY: checks never execute the programmer.\n"
                    "See LLAPITool/Firmware/README.md for the shared service and explicit bench-flashing gate.\n\n"
                    if channel == EXPERIMENTAL_CHANNEL else "")
    project = "Controller Lab" if channel == LAB_CHANNEL else "LLAPI Tool"
    if channel == LAB_CHANNEL:
        channel_note = (
            f"Controller Lab {manifest['version']}: um unico core com Legacy + Josh, Enhanced 1.2 e Enhanced 1.3 experimental.\n"
            f"Controller Lab {manifest['version']}: one core with Legacy + Josh, Enhanced 1.2 and experimental Enhanced 1.3.\n\n"
            "Update All removes obsolete copies previously managed by its database when allow_delete permits RBF cleanup.\n"
            "For manual installations, keep only the RBF named below in the Utilities folder.\n"
            "Remove dated LLAPI_Tool_YYYYMMDD.rbf, LLAPI_Tool_13_Experimental_YYYYMMDD.rbf,\n"
            "LLAPI_Laboratory_YYYYMMDD.rbf, LLAPI_Laboratory_13_Experimental_YYYYMMDD.rbf\n"
            "and older Controller_Lab_YYYYMMDD.rbf entries there. Keep unrelated cores and settings.\n\n"
            "Firmware: run Scripts/llapi_tool_firmware_install once to install the companion.\n"
            "Default CHECK-ONLY: checks never execute the programmer.\n"
            "See LLAPITool/Firmware/README.md for the firmware procedure.\n\n"
        )
    files[prefix + "_README.txt"] = (
        project + " - instalacao manual / manual installation\n\n"
        "PT\n"
        "1. Extrai o conteudo deste ZIP para a raiz do cartao MiSTer, mantendo as pastas.\n"
        "2. Abre " + final.parts[0] + " > _Utilities > " + project + " no menu MiSTer.\n"
        "3. Se existirem versoes antigas, remove apenas os ficheiros " + prefix + "_AAAAMMDD.rbf "
        "antigos nessa pasta para evitar entradas duplicadas.\n"
        "Compilacao e timing aprovados; validacao fisica de comandos/adaptadores pendente.\n\n"
        "EN\n"
        "1. Extract this ZIP into the root of the MiSTer SD card, preserving its folders.\n"
        "2. Open " + final.parts[0] + " > _Utilities > " + project + " in the MiSTer menu.\n"
        "3. Remove only older " + prefix + "_YYYYMMDD.rbf files from that Utilities folder "
        "if previous releases would create duplicate menu entries.\n"
        "Compilation and timing passed; physical controller/adapter validation remains pending.\n\n"
        + channel_note +
        "Source commit: " + manifest["source_commit"] + "\n"
        "RBF: " + rbf_path + "\n"
        "Sources, licenses, compiler and simulation evidence: " + str(docs) + "/\n"
        + manifest_name + " lists SHA-256 and size for every other ZIP member.\n"
    ).encode()
    sd_manifest = {
        "schema_version": 1, "project": project, "layout": "mister-sd-root",
        "date": manifest["date"], "source_repository": manifest["source_repository"],
        "source_commit": manifest["source_commit"], "hardware_validation": "pending",
        "rbf_path": rbf_path,
        "updater_package": {"name": args.archive.name, "sha256": digest(args.archive.read_bytes())},
        "files": {name: {"bytes": len(payload), "sha256": digest(payload)}
                  for name, payload in files.items()},
    }
    if channel == EXPERIMENTAL_CHANNEL:
        sd_manifest.update(schema_version=2, channel=channel)
    elif channel == LAB_CHANNEL:
        sd_manifest.update(schema_version=3, channel=channel, version=manifest["version"])
    checksum = write_zip(args.output, manifest["date"],
                         {manifest_name: json_bytes(sd_manifest), **files})
    print(json.dumps({"archive": str(args.output), "sha256": checksum,
                      "source_commit": manifest["source_commit"], "menu_path": rbf_path,
                      "layout": "mister-sd-root"}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack = commands.add_parser("package")
    pack.add_argument("--artifacts", type=Path, required=True)
    pack.add_argument("--source", required=True, help="Explicit full commit of the final approved build")
    pack.add_argument("--source-repository", required=True, help="Source owner/repository")
    pack.add_argument("--date", required=True)
    pack.add_argument("--archive", type=Path, required=True)
    pack.add_argument("--channel", choices=tuple(CHANNEL_PREFIXES), default=LAB_CHANNEL,
                      help="Publish Controller Lab; old channels remain for historical package verification")
    unpack = commands.add_parser("install")
    unpack.add_argument("--archive", type=Path, required=True)
    unpack.add_argument("--sha256-file", type=Path, required=True)
    unpack.add_argument("--target", type=Path, default=Path("."))
    unpack.add_argument("--check-only", action="store_true")
    manual = commands.add_parser("sd-package", help="Create a verified manual-install ZIP with the final SD layout")
    manual.add_argument("--archive", type=Path, required=True, help="Original updater package")
    manual.add_argument("--sha256-file", type=Path, required=True)
    manual.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    {"package": package, "install": install, "sd-package": sd_package}[args.command](args)


# The timing reader follows below so this installer has no runtime dependency on
# the source repository and never executes Python code supplied by an archive.
REQUIRED_TIMING = ("setup", "hold", "recovery", "removal", "minimum pulse width")


def finite_number(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"Non-finite timing value: {value}")
    return number


def parse_timing(raw: str) -> dict:
    """Reject absent, incomplete, non-finite, or negative multicorner evidence.

    Read all clock rows in every operating-corner summary. Quartus 20.1 uses
    Clock / Slack / End Point TNS column order, so locate Slack by its header.
    Independently require the five global worst-case summaries.
    """
    result = {"accepted": False, "required_categories": list(REQUIRED_TIMING),
              "corners": {}, "all_global_summary_rows": [], "errors": []}
    try:
        globals_ = [(kind.lower().strip(), finite_number(number))
                    for kind, number in re.findall(
                        r"Worst-case ([A-Za-z ]+?) slack is\s+(\S+)", raw,
                        re.IGNORECASE)]
        result["all_global_summary_rows"] = globals_
        result["global_worst_slack_ns"] = {
            kind: min(value for name, value in globals_ if name == kind)
            for kind in REQUIRED_TIMING if any(name == kind for name, _ in globals_)}
        for kind, number in globals_:
            if number < 0:
                result["errors"].append(f"Global {kind} slack {number:.3f} ns")
        missing = set(REQUIRED_TIMING) - {kind for kind, _ in globals_}
        if missing:
            raise ValueError(f"Missing global timing categories: {sorted(missing)}")
        if not re.search(r"^\s*;\s*Multicorner Timing Analysis Summary\s*;\s*$",
                         raw, re.MULTILINE | re.IGNORECASE):
            raise ValueError("Missing multicorner timing analysis summary")
        current = None
        slack_column = None
        for line in raw.splitlines():
            if not line.lstrip().startswith(";"):
                continue
            cells = [part.strip() for part in line.strip().strip(";").split(";")]
            if len(cells) == 1:
                current = None
                slack_column = None
                match = re.fullmatch(
                    r"((?:Slow|Fast)\s+.+?\s+Model)\s+(.+)", cells[0], re.IGNORECASE)
                if match:
                    corner, panel = match.groups()
                    categories = result["corners"].setdefault(corner, {})
                    for kind in REQUIRED_TIMING:
                        if panel.lower() == kind + " summary":
                            if kind in categories:
                                raise ValueError(f"Duplicate {kind} table for {corner}")
                            categories[kind] = []
                            current = categories[kind]
                continue
            if current is None or not cells:
                continue
            headers = [cell.lower() for cell in cells]
            if "slack" in headers:
                if headers.count("slack") != 1:
                    raise ValueError("Ambiguous slack column in timing table")
                slack_column = headers.index("slack")
                continue
            if slack_column is None or slack_column >= len(cells):
                raise ValueError("Missing slack header or truncated timing table row")
            # A clock may have no paths, but a category still requires a
            # measured path to qualify for acceptance.
            if cells[slack_column].upper() == "N/A":
                continue
            current.append(finite_number(cells[slack_column]))
        corners = result["corners"]
        if len(corners) < 3 or not any(name.lower().startswith("fast ") for name in corners) \
                or not any(name.lower().startswith("slow ") for name in corners):
            raise ValueError("Expected at least three Cyclone V slow/fast operating corners")
        for corner, categories in corners.items():
            missing = set(REQUIRED_TIMING) - categories.keys()
            if missing:
                raise ValueError(f"Missing {sorted(missing)} tables for {corner}")
            for kind, values in categories.items():
                if not values:
                    raise ValueError(f"No finite path slacks for {corner}: {kind}")
                if min(values) < 0:
                    result["errors"].append(f"{corner}: {kind} slack {min(values):.3f} ns")
        result["worst_slack_ns"] = {
            kind: min([value for name, value in globals_ if name == kind]
                      + [value for categories in corners.values() for value in categories[kind]])
            for kind in REQUIRED_TIMING}
        result["accepted"] = not result["errors"]
    except (ValueError, TypeError) as exc:
        result["errors"].append(str(exc))
    return result

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, BadZipFile) as error:
        sys.exit("LLAPI Tool package: " + str(error))
