#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Qualify Controller Lab 1.1.1 packages locally, without publishing or flashing.

Supply the ORIGINAL Actions FPGA/simulation download ZIPs and their independently
obtained IDs/SHA-256 values, plus the two finished installation packages. This
script never contacts GitHub and cannot attest job conclusions, artifact origins,
remote publication or hardware operation. It imports only this checkout's reviewed
package/DB helpers; no code from a downloaded source archive is executed.

All inputs remain read-only. Installation and SD regeneration use fresh temporary
directories. The output is a NEW JSON report, including on validation failure;
existing output files are never replaced. PASS means the stated LOCAL checks only.
"""
from __future__ import annotations

import argparse
import contextlib
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
import zlib
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCE_REPOSITORY = "MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced"
VERSION = "1.1.1"
MAX_BYTES = 512 * 1024 * 1024
MAX_MEMBERS = 10000
PIXELS = "rtl/controller_art_pixels.mem"
PIXEL_MIF = "rtl/controller_art_pixels.mif"
METADATA = "rtl/controller_art_metadata.hex"
HEADER = "rtl/llapi_controller_art_catalog.svh"
REQUIRED_FPGA = {"source_identity.json", "LLAPITest-sources.tar.gz", "compile.log",
                 "timing.log", "timing-summary.json", "quartus-version.txt",
                 "reports/LLAPITest.sta.rpt"}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def local_module(path, name):
    require(path.is_file() and not path.is_symlink(), "Missing regular local helper: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    bytecode = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = bytecode
    return module


def regular_bytes(path):
    require(path.is_file() and not path.is_symlink(), "Missing regular input: " + str(path))
    require(path.stat().st_size <= MAX_BYTES, "Input exceeds size limit: " + str(path))
    return path.read_bytes()


def safe_zip(data, gate):
    """Read and CRC-check regular members, without extracting anything."""
    require(len(data) <= MAX_BYTES, "Compressed ZIP exceeds size limit")
    files, seen = {}, set()
    with ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        require(0 < len(entries) <= MAX_MEMBERS, "Invalid ZIP member count")
        require(sum(entry.file_size for entry in entries) <= MAX_BYTES, "Expanded ZIP exceeds size limit")
        for entry in entries:
            name = str(gate.relative(entry.filename))
            require(not entry.is_dir() and not entry.flag_bits & 1
                    and entry.compress_type in (0, 8)
                    and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                    "Nonregular/encrypted/unsupported ZIP entry: " + name)
            require(name.casefold() not in seen, "Duplicate or case-colliding ZIP entry: " + name)
            seen.add(name.casefold())
            files[name] = archive.read(entry)
            require(len(files[name]) == entry.file_size, "ZIP entry size differs: " + name)
    return files


def artifact(path, expected, artifact_id, expected_bytes, inputs, gate):
    require(re.fullmatch(r"[0-9a-f]{64}", expected), "Expected artifact SHA-256 must be lowercase hex")
    data = regular_bytes(path)
    require(sha256(data) == expected, "Original artifact ZIP SHA-256 differs: " + str(path))
    if expected_bytes is not None:
        require(len(data) == expected_bytes, "Original artifact ZIP size differs")
    inputs[path] = expected
    files = safe_zip(data, gate)
    return files, {"file": path.name, "artifact_id_supplied_by_operator": artifact_id,
                   "sha256": expected, "bytes": len(data), "members": len(files),
                   "expected_byte_count_supplied": expected_bytes,
                   "github_metadata_independently_verified_by_this_script": False}


def package_input(path, sidecar, inputs, gate):
    data, checksum = regular_bytes(path), regular_bytes(sidecar)
    fields = checksum.decode("ascii").strip().split()
    require(len(fields) == 2 and fields[1] == path.name and fields[0] == sha256(data),
            "Package checksum/name mismatch: " + str(path))
    inputs[path], inputs[sidecar] = sha256(data), sha256(checksum)
    return data, safe_zip(data, gate)


def verify_original_fpga(files, source, gate):
    require(REQUIRED_FPGA <= files.keys(),
            "Incomplete original FPGA artifact; missing: " + ", ".join(sorted(REQUIRED_FPGA - files.keys())))
    name = "Controller_Lab_" + source[:12] + ".rbf"
    require({p for p in files if p.lower().endswith(".rbf")} == {name} and files[name],
            "Original FPGA artifact must contain exactly the selected nonempty RBF")
    build = gate.decode(files["source_identity.json"])
    require(build.get("source_commit") == source and build.get("source_dirty") is False,
            "Original FPGA receipt is dirty or belongs to another source")
    require(isinstance(build.get("source_tree"), str) and re.fullmatch(r"[0-9a-f]{40}", build["source_tree"]),
            "Original FPGA receipt lacks a full source-tree identity")
    require(build.get("compile_exit") == 0 and type(build.get("compile_exit")) is int
            and build.get("timing_exit") == 0 and type(build.get("timing_exit")) is int
            and build.get("timing_accepted") is True, "Original FPGA build/timing did not pass")
    return build


def verify_pixel_mif(data, pixels):
    """Parse the reviewed MIF grammar locally; never execute archived code.

    Pixel MEM has already passed its exact five-bit/LF shape check. Comparing
    each complete MIF span against its MEM words establishes equality without
    trusting either the archived generator or an encoder/decoder round trip.
    """
    prefix = (b"WIDTH = 5;\nDEPTH = 860160;\nADDRESS_RADIX = HEX;\n"
              b"DATA_RADIX = BIN;\nCONTENT BEGIN\n")
    suffix = b"END;\n"
    require(data.startswith(prefix) and data.endswith(suffix),
            "Unsupported or incomplete atlas MIF header/footer")
    records = data[len(prefix):-len(suffix)].split(b"\n")
    require(len(records) > 1 and records[-1] == b"", "Atlas MIF records must be LF-ended")
    next_address = 0
    for line in records[:-1]:
        record = re.fullmatch(rb"    (?:([0-9A-F]{5})|\[([0-9A-F]{5})\.\.([0-9A-F]{5})\]) : ([01]{5});", line)
        require(record is not None, "Malformed atlas MIF record")
        first = int(record[1] or record[2], 16)
        last = int(record[1] or record[3], 16)
        require(first == next_address and first <= last < 860160,
                "Atlas MIF has an address gap, overlap, reversal or overflow")
        span = last - first + 1
        require(pixels[first * 6:(last + 1) * 6] == (record[4] + b"\n") * span,
                "Atlas MIF value differs from MEM at span " + str(first) + ".." + str(last))
        next_address = last + 1
    require(next_address == 860160, "Atlas MIF does not cover every pixel address")
    return {"words_compared": next_address, "word_bits": 5,
            "records": len(records) - 1, "equal_to_pixel_mem": True}


def verify_art(sources, build, gate):
    """Independently verify binary width, catalogue bindings and metadata packing."""
    catalog = gate.decode(sources["controller_art.json"])
    require(isinstance(catalog, dict), "Invalid controller atlas catalogue")
    schema = catalog.get("schema_version")
    require(type(schema) is int and schema in (1, 2), "Unsupported controller atlas schema")
    expected_shape = {"sprite_width": 160, "sprite_height": 64, "pixel_bits": 5, "art_count": 84}
    require(all(type(catalog.get(k)) is int and catalog[k] == v for k, v in expected_shape.items()),
            "Unsupported controller atlas shape")
    require(catalog.get("rasterizer") == {"library": "Pillow", "version": "13.0.0"},
            "Unexpected atlas rasterizer")
    require(type(catalog.get("zone_idle_palette")) is int and catalog["zone_idle_palette"] == 7,
            "Unsupported legacy atlas resting palette")
    contract = catalog.get("metadata_contract", {})
    require(type(contract.get("words_per_art")) is int and contract["words_per_art"] == 32
            and type(contract.get("word_bits")) is int and contract["word_bits"] == 16,
            "Unsupported atlas metadata layout")
    declared = catalog.get("generated_files", {})
    generated = (PIXELS, PIXEL_MIF, METADATA, HEADER) if schema == 2 else (PIXELS, METADATA, HEADER)
    require(isinstance(declared, dict) and set(declared) == set(generated),
            "Atlas generated-file inventory differs from its schema")
    require((PIXEL_MIF in sources) == (schema == 2), "Atlas MIF presence differs from its schema")
    require("rtl/controller_art_pixels.hex" not in sources, "Obsolete pixel HEX remains in source archive")
    checked = {}
    for name in generated:
        require(name in sources and declared[name].get("sha256") == sha256(sources[name]),
                "Atlas generated hash mismatch: " + name)
        checked[name] = {"sha256": sha256(sources[name]), "bytes": len(sources[name])}
    pixels = sources[PIXELS]
    require(len(pixels) == 860160 * 6 and re.fullmatch(rb"(?:[01]{5}\n){860160}", pixels),
            "Pixel MEM must contain exactly 860160 five-bit LF-ended binary words")
    mif = verify_pixel_mif(sources[PIXEL_MIF], pixels) if schema == 2 else None
    meta_tokens = sources[METADATA].split()
    require(len(meta_tokens) == 2688 and all(re.fullmatch(rb"[0-9a-fA-F]{1,4}", x) for x in meta_tokens),
            "Metadata HEX must contain exactly 2688 sixteen-bit words")
    word_layouts = [(PIXELS, 860160, 5), (METADATA, 2688, 16)]
    if schema == 2:
        word_layouts.append((PIXEL_MIF, 860160, 5))
    for name, count, bits in word_layouts:
        require(type(declared[name].get("words")) is int and declared[name]["words"] == count
                and type(declared[name].get("word_bits")) is int and declared[name]["word_bits"] == bits,
                "Atlas word declaration mismatch: " + name)
        checked[name].update(words=count, word_bits=bits)
    for symbol, value in ((b"COUNT", b"84"), (b"WIDTH", b"160"), (b"HEIGHT", b"64")):
        definitions = re.findall(rb"^\s*`define\s+LLAPI_CONTROLLER_ART_" + symbol + rb"\s+(\d+)\s*$",
                                 sources[HEADER], re.MULTILINE)
        require(definitions == [value], "Atlas RTL dimensions differ")
    arts = catalog.get("arts", [])
    require(len(arts) == 84 and all(type(a.get("art_id")) is int for a in arts)
            and [a["art_id"] for a in arts] == list(range(84)), "Invalid atlas IDs")
    manual = [p for art in arts for p in art.get("manual_profiles", [])]
    automatic = [p for art in arts for p in art.get("auto_ids", [])]
    require(all(type(p) is int for p in manual + automatic)
            and sorted(manual) == list(range(2, 57))
            and all(p == art["art_id"] for art in arts for p in art.get("manual_profiles", [])),
            "Atlas manual guide coverage/bindings differ")
    profiles = gate.decode(sources["profiles.json"])
    known_ids = {p["id"] for p in profiles["auto_ids"] if p.get("known_id") is True}
    require(len(automatic) == len(set(automatic)) and set(automatic) == known_ids
            and not set(automatic) & {0, 12, 66, 76, 255}, "Atlas automatic identity coverage differs")
    catalogue_ids = {p: art["art_id"] for art in arts for p in art.get("auto_ids", [])}
    selector = sources["rtl/llapi_controller_art_select.sv"]
    pairs = re.findall(rb"8'd(\d+)\s*:\s*art_for_id\s*=\s*7'd(\d+)\s*;", selector)
    selected_ids = {int(p): int(art) for p, art in pairs}
    require(len(pairs) == len(selected_ids) and selected_ids == catalogue_ids
            and catalogue_ids.get(45) == 0, "Atlas catalogue differs from hardware identity selector/RAW exception")
    words = [int(x, 16) for x in meta_tokens]
    for number, art in enumerate(arts):
        palette, controls, axes = art.get("palette", []), art.get("controls", []), art.get("axes", [])
        require(len(palette) == 8 and all(isinstance(c, str) and re.fullmatch(r"[0-9A-Fa-f]{6}", c) for c in palette),
                "Invalid atlas palette")
        require(len(controls) == 24 and all(type(c) is int and 0 <= c <= 32 for c in controls),
                "Invalid atlas canonical controls")
        require(isinstance(axes, list) and len(axes) <= 2, "Invalid atlas axis count")
        packed = sum(int(c, 16) << (24 * i) for i, c in enumerate(palette))
        packed |= sum(c << (192 + 6 * i) for i, c in enumerate(controls))
        for i in range(2):
            axis = axes[i] if i < len(axes) else None
            encoded = (15 << 18) | (15 << 22) | (63 << 26)
            if axis is not None:
                require(set(axis) == {"x", "y", "radius", "x_axis", "y_axis", "click"}, "Invalid axis fields")
                x, y, radius = (axis[k] for k in ("x", "y", "radius"))
                require(all(type(v) is int for v in (x, y, radius)) and 0 < radius < 16
                        and radius <= x < 160 - radius and radius <= y < 64 - radius,
                        "Invalid atlas axis geometry")
                ax, ay, click = (axis[k] for k in ("x_axis", "y_axis", "click"))
                require(all(v is None or (type(v) is int and 0 <= v < 8) for v in (ax, ay))
                        and (click is None or (type(click) is int and click in controls and click < 32)),
                        "Invalid atlas axis/control binding")
                encoded = x | y << 8 | radius << 14 | (15 if ax is None else ax) << 18
                encoded |= (15 if ay is None else ay) << 22 | (63 if click is None else click) << 26
            packed |= encoded << (336 + 32 * i)
        if schema == 2:
            idle = art.get("zone_idle_palette")
            require(isinstance(idle, list) and len(idle) == 24
                    and all(type(index) is int and 0 <= index < 8 for index in idle),
                    "Invalid atlas resting palette indices for art " + str(number))
            packed |= sum(index << (400 + 3 * i) for i, index in enumerate(idle))
            packed |= 1 << 472
        observed = sum(w << (16 * i) for i, w in enumerate(words[number * 32:(number + 1) * 32]))
        if schema == 2:
            require((observed >> 472) & 1 == 1, "Atlas resting palette enable is missing for art " + str(number))
            require(observed >> 473 == 0, "Atlas reserved metadata padding is nonzero for art " + str(number))
        else:
            require(observed >> 400 == 0, "Legacy atlas metadata padding is nonzero for art " + str(number))
        require(observed == packed, "Atlas metadata differs from catalogue for art " + str(number))
        used = {int(v, 2) for v in pixels[number * 61440:(number + 1) * 61440].splitlines()}
        require(used == {0} if number == 0 else bool(used - {0}), "Empty/incorrect RAW atlas sprite")
        require(all(c == 32 or 8 + i in used for i, c in enumerate(controls)), "Atlas hides a declared control")
    receipts = {"catalogue_sha256": "controller_art.json", "generator_sha256": "tools/generate_controller_art.py",
                "license_sha256": "reference/controller-art-LICENSE", "requirements_sha256": "requirements-art.txt"}
    require(all(sources.get(name) for name in receipts.values()), "Missing atlas source/license")
    expected = {key: sha256(sources[name]) for key, name in receipts.items()}
    expected.update(rasterizer=catalog["rasterizer"], art_count=84, sprite_width=160,
                    sprite_height=64, pixel_bits=5, generated_files=checked)
    require(gate.json_bytes(build.get("controller_art")) == gate.json_bytes(expected),
            "Atlas build receipt differs from archived catalogue/ROM")
    return {**expected, "metadata_schema_version": schema, "metadata_repacked_independently": True,
            "pixel_mif_independent_verification": mif,
            "rasterizer_executed_by_this_script": False, "empty_raw_plus_illustrations": [1, 83],
            "manual_guides": len(manual), "automatic_ids_including_raw_exception": len(automatic),
            "selector_sha256": sha256(selector), "catalogue_selector_bindings_verified": True}


def verify_rasters(png, ppm):
    # capture_png.py in this revision writes RGB8 PNG scanlines with filter 0.
    # Validate that exact capture contract without executing archived Python.
    ppm_header = re.match(rb"P6\s+640\s+480\s+255\s", ppm)
    require(ppm_header and len(ppm) - ppm_header.end() == 640 * 480 * 3, "Missing/invalid complete simulation PPM")
    pixels = ppm[ppm_header.end():]
    expected = b"".join(b"\0" + pixels[y * 1920:(y + 1) * 1920] for y in range(480))
    require(png.startswith(b"\x89PNG\r\n\x1a\n"), "Missing simulation PNG signature")
    position, kinds, compressed = 8, [], bytearray()
    while position < len(png):
        require(position + 12 <= len(png), "Truncated simulation PNG chunk")
        length = struct.unpack(">I", png[position:position + 4])[0]
        kind = png[position + 4:position + 8]
        end = position + 12 + length
        require(end <= len(png) and kind in (b"IHDR", b"tEXt", b"IDAT", b"IEND"), "Invalid simulation PNG chunk")
        payload = png[position + 8:end - 4]
        require(struct.unpack(">I", png[end - 4:end])[0] == zlib.crc32(kind + payload) & 0xffffffff,
                "Simulation PNG CRC mismatch")
        kinds.append(kind)
        if kind == b"IHDR":
            require(len(kinds) == 1 and payload == struct.pack(">IIBBBBB", 640, 480, 8, 2, 0, 0, 0), "Unexpected simulation PNG IHDR")
        elif kind == b"IDAT":
            require(b"IDAT" not in kinds[:-1] or kinds[-2] == b"IDAT", "Nonconsecutive simulation PNG IDAT chunks")
            compressed.extend(payload)
        elif kind == b"IEND":
            require(not payload and end == len(png), "Simulation PNG has invalid/trailing IEND data")
        position = end
    require(kinds and kinds[0] == b"IHDR" and kinds[-1] == b"IEND"
            and kinds.count(b"IHDR") == 1 and kinds.count(b"IEND") == 1 and compressed, "Incomplete simulation PNG")
    decoder = zlib.decompressobj()
    rows = decoder.decompress(bytes(compressed), len(expected) + 1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and rows == expected,
            "Simulation PNG pixels differ from the complete PPM capture")


def verify_simulation(files, build, gate):
    markers = {
        "enhanced-regression.log": ["PASS legacy physical-wire polling", "PASS case=3 early=1"],
        "enhanced-v13-regression.log": ["PASS Enhanced 1.3 focused bus-guard cases and unchanged 1.2 compatibility regression"],
        "diagnostic.log": ["PASS: standalone diagnostic suite and simulated dashboard capture",
                           "PASS snac classic:", "snac_psx_tb PASS wire timing", "snac_n64_tb PASS wire timing",
                           "PASS SNAC art:", "PASS emu SNAC ownership:"],
    }
    result = {}
    for name, wanted in markers.items():
        require(files.get(name), "Missing original simulation log: " + name)
        lines = files[name].decode("utf-8").splitlines()
        require(not any(re.match(r"^(?:FAIL|FATAL|ERROR)(?:\s|:)", line) for line in lines), "Simulation failure marker: " + name)
        require(all(any(line.startswith(marker) for line in lines) for marker in wanted), "Missing simulation completion marker: " + name)
        result[name] = {"sha256": sha256(files[name]), "bytes": len(files[name]), "required_markers": wanted}
    stage = gate.decode(files["art-staging.log"])
    identity = ("project", "version", "source_commit", "source_tree", "source_dirty", "template_commit",
                "enhanced_driver_sha256", "legacy_driver_sha256", "enhanced_v13_driver_sha256", "driver_versions",
                "controller_art", "snac", "quartus_expected", "firmware_updater", "experimental", "physical_hardware_validated")
    require(all(key in stage and key in build and gate.json_bytes(stage[key]) == gate.json_bytes(build[key]) for key in identity),
            "Simulation staging receipt differs from FPGA source/template/drivers/artwork/SNAC")
    require(stage.get("source_dirty") is False, "Simulation staging used dirty sources")
    png, ppm = files.get("dashboard.png", b""), files.get("dashboard.ppm", b"")
    verify_rasters(png, ppm)
    return {"logs": result, "staging_receipt_matches_fpga": True,
            "rasters": {n: {"sha256": sha256(files[n]), "bytes": len(files[n])} for n in ("dashboard.png", "dashboard.ppm")},
            "png_crc_and_exact_ppm_pixels_verified": True,
            "remote_job_conclusion_verified": False}


def snapshot(root):
    result = {}
    if root.exists():
        for path in [root, *sorted(root.rglob("*"))]:
            require(not path.is_symlink(), "Symlink appeared in isolated staging")
            info = path.stat()
            result[path.relative_to(root).as_posix()] = (info.st_mode, info.st_size, info.st_mtime_ns,
                                                        info.st_ino, sha256(path.read_bytes()) if path.is_file() else None)
    return result


def verify_installation(args, manifest, files, work, gate):
    target = work / "installation"
    install = argparse.Namespace(archive=args.distribution_zip, sha256_file=args.distribution_sidecar,
                                 target=target, check_only=True)
    with contextlib.redirect_stdout(io.StringIO()):
        gate.install(install)
        require(not target.exists(), "Check-only created a fresh target")
        sentinel = target / "config/controller-lab-unrelated-sentinel.txt"
        sentinel.parent.mkdir(parents=True)
        sentinel.write_bytes(b"Unrelated user data must be preserved.\n")
        old_dir = target / gate.STAGING
        old_dir.mkdir(parents=True)
        for prefix in ("LLAPI_Tool", "LLAPI_Laboratory_13_Experimental"):
            (old_dir / (prefix + "_" + manifest["date"] + ".rbf")).write_bytes(b"old managed test entry\n")
        before = snapshot(target)
        gate.install(install)
        require(snapshot(target) == before, "Check-only modified populated staging")
        install.check_only = False
        gate.install(install)
        after = snapshot(target)
        gate.install(install)
        require(snapshot(target) == after, "Repeat installation was not idempotent")
    require(sentinel.read_bytes() == b"Unrelated user data must be preserved.\n", "Installer changed unrelated sentinel")
    expected = {str(gate.documentation_path(manifest) / "MANIFEST.json"): gate.json_bytes(manifest)}
    expected.update({str(gate.documentation_path(manifest) / name): data for name, data in files.items()
                     if not name.startswith(("binary/", "runtime/"))})
    expected.update({name[len("runtime/"):]: data for name, data in files.items() if name.startswith("runtime/")})
    expected[str(gate.STAGING / manifest["menu_name"])] = files["binary/" + manifest["menu_name"]]
    expected[sentinel.relative_to(target).as_posix()] = sentinel.read_bytes()
    observed = {p.relative_to(target).as_posix(): p.read_bytes() for p in target.rglob("*") if p.is_file()}
    require(observed == expected, "Installed paths/bytes differ from the selected package")
    require({p for p in observed if p.lower().endswith(".rbf")} == {str(gate.STAGING / manifest["menu_name"])},
            "Isolated installation contains more than the one selected core")
    (target / "_LLAPI Enhanced").rename(target / "_SNAC+LLAPI Enhanced")
    return target, {"fresh_check_only_no_writes": True, "populated_check_only_no_writes": True,
                    "idempotent_without_rewrites": True, "unrelated_sentinel_preserved": True,
                    "superseded_test_entries_removed": True, "one_current_rbf": True,
                    "exact_installed_file_count_including_sentinel": len(expected)}


def verify_database(root, source, rbf_path, binary, db):
    class NoSubprocess:
        def __getattr__(self, _name):
            raise ValueError("External command attempted during local DB verification")

    db.subprocess = NoSubprocess()
    options = dict(sha=source, base_files_url="https://example.invalid/local-only/%s/", db_url="https://example.invalid/local-only/db.zip",
                   db_id="controller-lab-local-verification", db_files=["db.zip"], dryrun=True,
                   latest_zip_url="https://example.invalid/local-only/latest.zip", linux_github_repository="", zips_config="")
    previous = Path.cwd()
    try:
        os.chdir(root)
        with contextlib.redirect_stdout(io.StringIO()):
            data = db.create_db(".", options, db.Tags(None))
    finally:
        os.chdir(previous)
    entries = db.to_external_paths(data["files"])
    family = [name for name in entries if re.search(r"/(?:Controller_Lab|LLAPI_(?:Tool|Laboratory)(?:_13_Experimental)?)_[0-9]{8}\.rbf$", name)]
    require(family == [rbf_path], "Local Downloader DB does not contain exactly the selected utility")
    entry = entries[rbf_path]
    require(entry["size"] == len(binary) and entry["hash"] == hashlib.md5(binary).hexdigest(), "Local DB binary size/MD5 differs")
    return {"generated_locally": True, "network_or_publication_used": False, "external_commands_blocked": True, "family_entries": family,
            "entry": entry, "total_files": len(entries), "remote_database_verified": False}


def qualify(args, report, work, gate):
    require(gate.LAB_VERSION == VERSION and gate.LAB_CHANNEL == "controller_lab", "Unexpected local packaging gate revision")
    require(re.fullmatch(r"[0-9a-f]{40}", args.source), "Expected full lowercase source commit")
    require(args.fpga_artifact_id != args.simulation_artifact_id, "FPGA/simulation artifact IDs must differ")
    inputs = {}
    support = (HERE / "llapi_tool_package.py", HERE / "calculate_db.py", Path(__file__).resolve())
    for path in support:
        inputs[path] = sha256(regular_bytes(path))
    report["local_support_sha256"] = {path.name: inputs[path] for path in support}
    fpga, fpga_record = artifact(args.fpga_zip, args.fpga_sha256, args.fpga_artifact_id, args.fpga_zip_bytes, inputs, gate)
    report["original_artifacts"] = {"fpga": fpga_record}
    build = verify_original_fpga(fpga, args.source, gate)
    sim, sim_record = artifact(args.simulation_zip, args.simulation_sha256, args.simulation_artifact_id,
                               args.simulation_zip_bytes, inputs, gate)
    report["original_artifacts"]["simulation"] = sim_record
    report["checks"]["original_artifacts_hashes_safe_members_and_fpga_completion"] = "PASS"
    package_bytes, package_members = package_input(args.distribution_zip, args.distribution_sidecar, inputs, gate)
    sd_bytes, sd_members = package_input(args.sd_zip, args.sd_sidecar, inputs, gate)
    manifest, files = gate.load_archive(args.distribution_zip, args.distribution_sidecar)
    require(manifest["source_commit"] == args.source and manifest["source_repository"] == SOURCE_REPOSITORY
            and manifest.get("channel") == gate.LAB_CHANNEL and manifest.get("version") == VERSION,
            "Installation package is not the selected Controller Lab source/revision")
    require(package_members == {"MANIFEST.json": gate.json_bytes(manifest), **files}, "Noncanonical package manifest")
    require(fpga["source_identity.json"] == files[gate.BUILD_RECEIPT], "Packaged FPGA receipt differs from original")
    destinations = {}
    for name, value in fpga.items():
        destination = "binary/" + manifest["menu_name"] if name == build["rbf"] else gate.SOURCE_ARCHIVE if name == "LLAPITest-sources.tar.gz" else "evidence/" + name
        destinations[destination] = value
    for name, value in sim.items():
        destination = "evidence/simulation/" + name
        require(destination not in destinations, "FPGA/simulation destination collision")
        destinations[destination] = value
    require(all(files.get(name) == value for name, value in destinations.items()), "Original artifact bytes were not retained exactly")
    require({p for p in files if p.startswith("evidence/")} == {p for p in destinations if p.startswith("evidence/")},
            "Package contains evidence outside the selected original artifacts")
    sources = gate.source_files(files[gate.SOURCE_ARCHIVE])
    report["checks"]["package_gate_clean_receipt_source_inventory_template_drivers_snac_and_runtime"] = "PASS"
    report["checks"]["all_original_artifact_members_retained_exactly"] = "PASS"
    parsed = gate.parse_timing(fpga["reports/LLAPITest.sta.rpt"].decode(errors="replace"))
    require(parsed.get("accepted") is True, "Independent original STA parse rejected timing")
    report["timing"] = {**parsed, "original_report_sha256": sha256(fpga["reports/LLAPITest.sta.rpt"])}
    report["controller_art"] = verify_art(sources, build, gate)
    report["simulation"] = verify_simulation(sim, build, gate)
    report["checks"].update(independent_original_sta_parse="PASS", independent_atlas_validation="PASS",
                            original_simulation_markers_receipt_and_raster="PASS")
    regenerated = work / args.sd_zip.name
    with contextlib.redirect_stdout(io.StringIO()):
        gate.sd_package(argparse.Namespace(archive=args.distribution_zip, sha256_file=args.distribution_sidecar, output=regenerated))
    require(safe_zip(regenerated.read_bytes(), gate) == sd_members, "SD ZIP entries/layout/manifest differ from helper-derived package")
    sd_manifest_name = "Controller_Lab_MANIFEST.json"
    sd_manifest = gate.decode(sd_members[sd_manifest_name])
    for name, spec in sd_manifest["files"].items():
        require(spec == {"sha256": sha256(sd_members[name]), "bytes": len(sd_members[name])}, "SD manifest hash/size differs: " + name)
    require(set(sd_manifest["files"]) == set(sd_members) - {sd_manifest_name}, "SD manifest does not cover every member")
    rbf_path = str(gate.FINAL / manifest["menu_name"])
    binary = files["binary/" + manifest["menu_name"]]
    require({p for p in sd_members if p.lower().endswith(".rbf")} == {rbf_path}
            and sd_members[rbf_path] == binary == fpga[build["rbf"]], "RBF is not unique/identical across all artifacts/packages")
    target, report["installation"] = verify_installation(args, manifest, files, work, gate)
    db = local_module(HERE / "calculate_db.py", "controller_lab_local_database")
    report["local_database"] = verify_database(target, args.source, rbf_path, binary, db)
    report["checks"].update(exact_sd_entries_manifest_and_rbf="PASS", installation_and_idempotence="PASS", local_database="PASS")
    report.update(build_receipt=build, native_snac=build["snac"],
                  source_archive={"sha256": sha256(files[gate.SOURCE_ARCHIVE]), "bytes": len(files[gate.SOURCE_ARCHIVE]), "files": len(sources)},
                  rbf={"path": rbf_path, "sha256": sha256(binary), "md5": hashlib.md5(binary).hexdigest(), "bytes": len(binary)},
                  packages={"distribution": {"file": args.distribution_zip.name, "sha256": sha256(package_bytes), "bytes": len(package_bytes), "members": len(package_members)},
                            "manual_sd": {"file": args.sd_zip.name, "sha256": sha256(sd_bytes), "bytes": len(sd_bytes), "members": len(sd_members)}},
                  local_support_sha256={path.name: inputs[path] for path in support})
    require(all(sha256(regular_bytes(path)) == digest for path, digest in inputs.items()), "An input/helper changed during qualification")
    report["checks"]["original_inputs_and_local_helpers_unchanged"] = "PASS"


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("Must be positive")
    return number


def parser():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--source", required=True, help="Exact full final source SHA")
    cli.add_argument("--ci-run", required=True, type=positive_int, help="Operator-supplied Actions run ID; not remotely checked")
    for name in ("fpga", "simulation"):
        cli.add_argument("--" + name + "-zip", type=Path, required=True, help="Original unmodified Actions download ZIP")
        cli.add_argument("--" + name + "-artifact-id", type=positive_int, required=True)
        cli.add_argument("--" + name + "-sha256", required=True)
        cli.add_argument("--" + name + "-zip-bytes", type=positive_int, help="Optional independently obtained original ZIP size")
    cli.add_argument("--distribution-zip", type=Path, required=True)
    cli.add_argument("--distribution-sidecar", type=Path, help="Defaults to distribution ZIP path + .sha256")
    cli.add_argument("--sd-zip", type=Path, required=True)
    cli.add_argument("--sd-sidecar", type=Path, help="Defaults to SD ZIP path + .sha256")
    cli.add_argument("--output", type=Path, required=True, help="New report path; never overwritten")
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    args.distribution_sidecar = args.distribution_sidecar or Path(str(args.distribution_zip) + ".sha256")
    args.sd_sidecar = args.sd_sidecar or Path(str(args.sd_zip) + ".sha256")
    for name, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, name, value.absolute())
    require(not args.output.exists() and not args.output.is_symlink(), "Refusing to overwrite an existing report")
    inputs = [p for key, p in vars(args).items() if isinstance(p, Path) and key != "output"]
    require(args.output.resolve() not in {p.resolve() for p in inputs}, "Output overlaps an input")
    gate = local_module(HERE / "llapi_tool_package.py", "controller_lab_package_gate")
    report = {"schema_version": 1, "project": "Controller Lab", "version": VERSION, "status": "FAIL",
              "scope": "local artifact/package qualification only", "created_utc": datetime.now(timezone.utc).isoformat(),
              "source_commit": args.source, "ci_run_supplied_by_operator": args.ci_run, "checks": {},
              "remote_job_conclusions_verified": False, "github_artifact_metadata_verified": False,
              "remote_publication_verified": False, "physical_hardware_validated": False,
              "firmware_helper_executed": False, "firmware_flashing_executed": False,
              "remaining_external_checks": ["Exact commit and required GitHub jobs succeeded", "Original artifact IDs, sizes and digests match GitHub metadata",
                                            "Published package/RBF bytes and Downloader database match", "Physical adapter/controller validation remains separate"]}
    try:
        with tempfile.TemporaryDirectory(prefix="controller-lab-qualification-") as temporary:
            qualify(args, report, Path(temporary), gate)
        report["status"] = "PASS"
    except Exception as error:
        report["error"] = type(error).__name__ + ": " + str(error)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(gate.json_bytes(report))
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, args.output)  # Atomic no-overwrite, including a concurrent writer.
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(json.dumps({"status": report["status"], "report": str(args.output), "error": report.get("error")}, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        sys.exit(2)
