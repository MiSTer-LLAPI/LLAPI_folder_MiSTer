#!/usr/bin/env python3
"""Package and install the two reviewed N64 LLAPI 1.2 experimental builds."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

REPOSITORY = "MiSTer-LLAPI/N64_MiSTer"
DRIVER_SHA256 = "b03acafd0f92f50ce86f5c838a8c5bf5f6a4474bab43e2cb3181b28a9aadaf02"
CATEGORIES = {"setup", "hold", "recovery", "removal", "minimum pulse width"}
DOCS = PurePosixPath("docs/N64-LLAPI12-Rumble-Experimental")
PREFIXES = {"normal": "N64", "turbo": "N64_80MHz"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative(value):
    require(isinstance(value, str) and value and "\\" not in value, "Invalid relative path")
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts and path.as_posix() == value
            and value != ".", "Unsafe relative path: " + value)
    return path


def json_bytes(value):
    return (json.dumps(value, indent=2, allow_nan=False, sort_keys=True) + "\n").encode()


def validate_variant(variant, entry, files):
    """Preserve original pass/fail receipts; the publication channel is separate."""
    require(set(entry) == {"source_commit", "run_id", "run_attempt", "menu_name", "rbf",
                           "report_root", "candidate_accepted", "timing_accepted"},
            "Invalid variant record: " + variant)
    require(re.fullmatch(r"[0-9a-f]{40}", entry["source_commit"] or ""), "Invalid source commit")
    require(all(isinstance(entry[key], str) and re.fullmatch(r"[1-9][0-9]*", entry[key])
                for key in ("run_id", "run_attempt")), "Invalid Actions run identity")
    root = relative(entry["report_root"])
    require(str(root) == variant + "/reports", "Wrong report root")
    build = json.loads(files[str(root / "BUILD.json")])
    timing = json.loads(files[str(root / "TIMING.json")])
    require(build["schema_version"] == 1 and build["variant"] == variant and build["revision"] == "N64",
            "BUILD variant mismatch")
    require(all(build[key] == entry[key] for key in ("source_commit", "run_id", "run_attempt")),
            "BUILD provenance differs from the reviewed source/run")
    require(build["driver_version"] == "1.2" and build["hardware_validation"] == "pending",
            "Unexpected driver or hardware-validation state")
    require(build["source_files_sha256"].get("rtl/llapi_enhanced.sv") == DRIVER_SHA256,
            "Compiled source does not use the pinned driver 1.2")
    require(build["compile_success"] is True and build["compile_returncode"] == 0,
            "Only a successfully compiled RBF can be packaged")
    require(type(build["candidate_accepted"]) is bool and type(timing["accepted"]) is bool,
            "Invalid acceptance flags")
    require(entry["candidate_accepted"] is build["candidate_accepted"]
            and entry["timing_accepted"] is timing["accepted"]
            and build["five_category_timing_passed"] is timing["accepted"],
            "Publication metadata changes the original acceptance flags")
    if timing["accepted"]:
        slack = timing.get("worst_slack_ns", {})
        require(set(slack) == CATEGORIES and set(timing["required_categories"]) == CATEGORIES
                and all(type(value) in (int, float) and math.isfinite(value) and value >= 0
                        for value in slack.values())
                and build["multicorner_sta_success"] is True,
                "A timing pass lacks complete nonnegative multicorner evidence")
    else:
        require(isinstance(timing.get("errors"), list) and bool(timing["errors"]),
                "Rejected timing needs its original failure explanation")
    if build["candidate_accepted"]:
        require(timing["accepted"] and build["multicorner_sta_success"] is True,
                "Candidate acceptance contradicts timing results")
    rbf_path = relative(entry["rbf"])
    require(rbf_path.parts[:2] == (variant, "binary") and rbf_path.suffix == ".rbf",
            "Invalid RBF path")
    rbf = files[str(rbf_path)]
    require(build["compiled_rbf"] == {"name": rbf_path.name, "bytes": len(rbf), "sha256": digest(rbf)}
            and len(rbf) > 0, "RBF differs from the compiler receipt")
    hashes = build["report_files_sha256"]
    for name in hashes:
        relative(name)
        if PurePosixPath(name).parts[0] not in {"candidate", "experimental"}:
            require(str(root / name) in files, "Missing original report/settings file: " + name)
    for path, data in files.items():
        if path.startswith(str(root) + "/"):
            name = str(PurePosixPath(path).relative_to(root))
            if name != "BUILD.json":
                require(hashes.get(name) == digest(data), "Report differs from BUILD: " + path)
    for required in ("TIMING.json", "compile.original.log", "compile-reports/N64.flow.rpt",
                     "compile-reports/N64.fit.rpt"):
        require(str(root / required) in files, "Missing original evidence: " + required)
    report_sha = timing.get("report_sha256")
    if timing["accepted"]:
        require(isinstance(report_sha, str) and re.fullmatch(r"[0-9a-f]{64}", report_sha),
                "A timing pass needs the original report hash")
    if report_sha:
        sta = str(root / "multicorner-reports/N64.sta.rpt")
        require(sta in files and digest(files[sta]) == report_sha, "TIMING report hash mismatch")
    return build, timing


def verify(manifest, files):
    require(set(manifest) == {"schema_version", "channel", "source_repository", "driver_version",
                              "driver_sha256", "date", "hardware_validation", "stable_accepted",
                              "variants", "files"}, "Invalid package manifest schema")
    require(manifest["schema_version"] == 1 and manifest["channel"] == "experimental"
            and manifest["stable_accepted"] is False and manifest["hardware_validation"] == "pending",
            "Package must remain experimental and hardware untested")
    require(manifest["source_repository"] == REPOSITORY and manifest["driver_version"] == "1.2"
            and manifest["driver_sha256"] == DRIVER_SHA256, "Unexpected source/driver identity")
    require(re.fullmatch(r"20[0-9]{6}", manifest["date"] or ""), "Invalid publication date")
    require(set(manifest["variants"]) == set(PREFIXES), "Both normal and Turbo builds are required")
    require(set(manifest["files"]) == set(files), "Archive has missing or unpinned files")
    require({name for name in files if name.startswith("documents/")} ==
            {"documents/README.md", "documents/LICENSE", "documents/DRIVER_LICENSE.txt"},
            "README and both licenses are required")
    require({name for name in files if "/binary/" in name} ==
            {entry["rbf"] for entry in manifest["variants"].values()},
            "Package must contain exactly the two declared binaries")
    for name, spec in manifest["files"].items():
        relative(name)
        require(set(spec) == {"bytes", "sha256"} and type(spec["bytes"]) is int
                and spec["bytes"] >= 0 and isinstance(spec["sha256"], str)
                and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"]), "Invalid file record")
        require(len(files[name]) == spec["bytes"] and digest(files[name]) == spec["sha256"],
                "Hash/size mismatch: " + name)
        require(name.startswith(("normal/reports/", "normal/binary/", "turbo/reports/",
                                 "turbo/binary/", "documents/")), "Unexpected archive file: " + name)
    results = {}
    for variant, prefix in PREFIXES.items():
        entry = manifest["variants"][variant]
        require(entry["menu_name"] == f"{prefix}_LLAPI12_Rumble_Experimental_{manifest['date']}.rbf",
                "Unexpected experimental menu filename")
        results[variant] = validate_variant(variant, entry, files)
        build = results[variant][0]
        require(build["source_files_sha256"].get("LICENSE") == digest(files["documents/LICENSE"]),
                "Core license differs from compiled source")
        require(build["source_files_sha256"].get("llapi/DRIVER_LICENSE.txt") ==
                digest(files["documents/DRIVER_LICENSE.txt"]), "Driver license differs from compiled source")
    return results


def readme(manifest, results, files):
    lines = ["# N64 LLAPI 1.2 rumble — experimental", "",
             "These normal and Turbo builds are published for experimental testing. "
             "Physical controller, adapter and game validation remains pending.", "",
             "| Variant | Compilation | Multicorner timing | Candidate acceptance | Source | Actions run |",
             "|---|---|---|---|---|---|"]
    for variant in PREFIXES:
        entry = manifest["variants"][variant]
        build, timing = results[variant]
        lines.append(f"| {variant} | Passed | {'Passed' if timing['accepted'] else 'Failed or incomplete'} "
                     f"| {'Passed' if build['candidate_accepted'] else 'Rejected'} "
                     f"| [{entry['source_commit'][:8]}](https://github.com/{REPOSITORY}/tree/{entry['source_commit']}) "
                     f"| [{entry['run_id']}](https://github.com/{REPOSITORY}/actions/runs/{entry['run_id']}) |")
    lines += ["", "Each variant retains its original BUILD.json, TIMING.json, compiler logs, "
              "settings and timing reports. The manifest pins every included file by size and SHA-256. "
              "Experimental publication does not change any original acceptance result.", ""]
    for variant, (build, timing) in results.items():
        lines += ["## " + variant.title(), "",
                  "Menu file: `" + manifest["variants"][variant]["menu_name"] + "`.", ""]
        root = manifest["variants"][variant]["report_root"]
        if not build["multicorner_sta_success"]:
            lines += ["The additional multicorner STA command failed (exit code "
                      + str(build.get("multicorner_sta_returncode", "unavailable"))
                      + "). This run has no completed multicorner analysis.", ""]
            log = files.get(root + "/multicorner-sta.original.log", b"").decode(errors="replace")
            errors = [line.strip() for line in log.splitlines() if line.startswith("Error")]
            if errors:
                lines += ["Original command error:", "", "```text", *errors, "```", ""]
            original = files.get(root + "/compile-reports/N64.sta.rpt")
            extra = files.get(root + "/multicorner-reports/N64.sta.rpt")
            if original is not None and extra == original:
                lines += ["The original workflow copied the existing compiler report into "
                          "`multicorner-reports/` after that command failed. Its `N64.sta.rpt` "
                          "is byte-identical to `compile-reports/N64.sta.rpt`; it is not a new "
                          "multicorner result. The recorded slacks below are the original "
                          "single-corner compilation results.", ""]
        values = timing.get("worst_slack_ns", timing.get("global_worst_slack_ns", {}))
        if values:
            lines += ["Recorded worst slacks (ns): " + "; ".join(f"{key}: {value}" for key, value in values.items())
                      + ". See the original receipt for coverage and completeness.", ""]
        if timing.get("errors"):
            lines += ["Original timing rejection reasons:", ""] + ["- " + str(reason) for reason in timing["errors"]] + [""]
        if build.get("error"):
            lines += ["Build acceptance error: " + str(build["error"]), ""]
    lines += ["## Testing", "", "Select RumblePak for the emulated controller in the N64 menu. "
              "Check rumble-capable games on P1, P2, P2 alone, simultaneous players, OSD open/close, "
              "reset and reconnect, while confirming that buttons and analogue input remain responsive.", "",
              "The implementation refreshes finite constant-jolt commands while rumble is asserted. "
              "Stopping requests relies on adapter firmware expiry; a completed serial command does not "
              "prove physical motor operation. Existing mixed LLAPI/USB feedback mapping and physical "
              "SNAC routing are not validated by these builds.", ""]
    return "\n".join(lines).encode()


def package(args):
    files, variants = {}, {}
    for variant, prefix in PREFIXES.items():
        report_root = getattr(args, variant).resolve()
        require(report_root.is_dir(), "Missing build-report directory: " + str(report_root))
        for path in sorted(report_root.rglob("*")):
            require(not path.is_symlink(), "Symlink in build reports: " + str(path))
            if path.is_file():
                name = path.relative_to(report_root)
                if name.parts[0] not in {"candidate", "experimental"}:
                    files[f"{variant}/reports/{name.as_posix()}"] = path.read_bytes()
        rbf = getattr(args, variant + "_rbf")
        require(rbf.is_file() and not rbf.is_symlink(), "Missing regular RBF file")
        rbf_name = f"{variant}/binary/{rbf.name}"
        files[rbf_name] = rbf.read_bytes()
        build = json.loads(files[f"{variant}/reports/BUILD.json"])
        timing = json.loads(files[f"{variant}/reports/TIMING.json"])
        variants[variant] = {"source_commit": getattr(args, variant + "_source"),
                             "run_id": getattr(args, variant + "_run"),
                             "run_attempt": getattr(args, variant + "_attempt"),
                             "menu_name": f"{prefix}_LLAPI12_Rumble_Experimental_{args.date}.rbf",
                             "rbf": rbf_name, "report_root": f"{variant}/reports",
                             "candidate_accepted": build["candidate_accepted"],
                             "timing_accepted": timing["accepted"]}
    files["documents/LICENSE"] = args.license.read_bytes()
    files["documents/DRIVER_LICENSE.txt"] = args.driver_license.read_bytes()
    manifest = {"schema_version": 1, "channel": "experimental", "source_repository": REPOSITORY,
                "driver_version": "1.2", "driver_sha256": DRIVER_SHA256, "date": args.date,
                "hardware_validation": "pending", "stable_accepted": False, "variants": variants}
    # Validate actual receipts before generating any publication description.
    results = {variant: validate_variant(variant, entry, files) for variant, entry in variants.items()}
    files["documents/README.md"] = readme(manifest, results, files)
    manifest["files"] = {name: {"bytes": len(data), "sha256": digest(data)} for name, data in files.items()}
    verify(manifest, files)
    require(not args.archive.exists(), "Archive already exists; preserve the reviewed package")
    args.archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.archive, "x", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted({"MANIFEST.json": json_bytes(manifest), **files}.items()):
            item = ZipInfo(name, (2026, 12, 3, 0, 0, 0))
            item.compress_type = ZIP_DEFLATED
            item.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(item, data)
    print(json.dumps({"archive": str(args.archive), "bytes": args.archive.stat().st_size,
                      "sha256": digest(args.archive.read_bytes()), "variants": variants}, indent=2))


def load_archive(path):
    files = {}
    with ZipFile(path) as archive:
        require(sum(member.file_size for member in archive.infolist()) < 512 * 1024 * 1024,
                "Unexpectedly large experimental package")
        for member in archive.infolist():
            name = str(relative(member.filename))
            require(name not in files and not member.is_dir() and not (member.flag_bits & 1)
                    and stat.S_IFMT(member.external_attr >> 16) in (0, stat.S_IFREG),
                    "Invalid/duplicate archive member: " + name)
            files[name] = archive.read(member)
    manifest = json.loads(files.pop("MANIFEST.json"))
    verify(manifest, files)
    return manifest, files


def install(args):
    manifest, files = load_archive(args.archive)
    payloads = {DOCS / "MANIFEST.json": json_bytes(manifest)}
    for variant, entry in manifest["variants"].items():
        payloads[PurePosixPath("_LLAPI Enhanced/_Experimental") / entry["menu_name"]] = files[entry["rbf"]]
    for name, data in files.items():
        path = PurePosixPath(name)
        if path.parts[0] == "documents":
            payloads[DOCS / path.relative_to("documents")] = data
        elif len(path.parts) > 2 and path.parts[1] == "reports":
            payloads[DOCS / path.parts[0] / PurePosixPath(*path.parts[2:])] = data
    # All archive hashes, variant identities and receipts pass before writing.
    if not args.check_only:
        target = args.target.resolve()
        require(not (target / "_SNAC+LLAPI Enhanced").exists(),
                "Install before the generator renames the Enhanced staging directory")
        for name, data in payloads.items():
            destination = target / name
            require(not destination.is_symlink(), "Refusing an output symlink")
            require(target in destination.resolve().parents, "Output escapes the target directory")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            require(destination.read_bytes() == data, "Installed bytes differ: " + str(name))
    print("Verified N64 normal and Turbo experimental package; "
          + ("no files installed." if args.check_only else "installed before the Enhanced rename."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack = commands.add_parser("package")
    for variant in PREFIXES:
        pack.add_argument("--" + variant, type=Path, required=True, help="Original build-reports artifact root")
        pack.add_argument("--" + variant + "-rbf", type=Path, required=True)
        pack.add_argument("--" + variant + "-source", required=True, help="Reviewed full source SHA")
        pack.add_argument("--" + variant + "-run", required=True, help="Reviewed Actions run ID")
        pack.add_argument("--" + variant + "-attempt", default="1")
    pack.add_argument("--license", type=Path, required=True)
    pack.add_argument("--driver-license", type=Path, required=True)
    pack.add_argument("--date", required=True)
    pack.add_argument("--archive", type=Path, required=True)
    install_parser = commands.add_parser("install")
    install_parser.add_argument("--archive", type=Path, required=True)
    install_parser.add_argument("--target", type=Path, default=Path("."))
    install_parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    (package if args.command == "package" else install)(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit("N64 experimental: " + str(error))
