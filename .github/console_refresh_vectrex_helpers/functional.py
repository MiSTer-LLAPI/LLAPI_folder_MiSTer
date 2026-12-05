# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind the Vectrex functional receipt to the exact current integration files."""
import hashlib
import json
from pathlib import Path

from .latest_upstream import REVIEWED_SOURCE_CANDIDATE, UPSTREAM_SHA

REQUIRED_CASES = {
    "vectrex_decode", "vectrex_status", "mailbox_32_half7", "mailbox_32_half31",
    "llapi12_port_ack0", "llapi12_port_ack1", "vectrex_serial_half20833",
    "vectrex_serial_half31711", "cdc_inventory", "source_contracts",
    "ascal_vcounter_equivalence", "ascal_hacc_equivalence",
}
FIXED_SOURCES = {
    "Vectrex.qpf", "Vectrex.qsf", "Vectrex.sv", "Vectrex.sdc", "files.qip",
    "rtl/videodr0me_fb/vfb_control_pkg.sv", "rtl/videodr0me_fb/vfb_profile_resolver.sv",
    "rtl/vectrex_status_guard.sv", "rtl/vectrex.vhd", "rtl/pll.v",
    "sys/emu_ports.vh", "sys/hps_io.sv", "sys/sys.qip", "sys/sys.tcl", "sys/sys_top.sdc",
    "sys/ascal.vhd",
    ".github/workflows/llapi-experimental.yml",
}


def source_paths(root):
    root = Path(root)
    return FIXED_SOURCES | {
        str(path.relative_to(root)) for path in (root / "llapi").rglob("*")
        if path.is_file() and path.suffix in (".sv", ".py", ".tcl", ".sdc", ".json")
    }


def functional_evidence(path, root, archive=None):
    path, root = Path(path), Path(root)
    result = {"accepted": False, "receipt": str(path),
              "required_cases": sorted(REQUIRED_CASES)}
    try:
        raw = path.read_bytes()
        result["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get("accepted_for_functional_review") is not True:
            raise ValueError("The functional suite did not accept this source")
        if data.get("failure") or data.get("upstream_reference") != UPSTREAM_SHA or data.get("reviewed_source_candidate") != REVIEWED_SOURCE_CANDIDATE or data.get("driver_version") != "1.2" or data.get("llapi_default_on") is not True:
            raise ValueError("The functional receipt has failed or different reviewed provenance")
        tests = data.get("tests")
        if not isinstance(tests, list) or len(tests) != len(REQUIRED_CASES) or any(not isinstance(test, dict) or test.get("passed") is not True for test in tests):
            raise ValueError("The complete successful functional suite is required")
        if {test.get("case") for test in tests} != REQUIRED_CASES:
            raise ValueError("Missing, duplicated or unexpected functional case")
        declared = data.get("sources_sha256")
        required = source_paths(root)
        if not isinstance(declared, dict) or set(declared) != required:
            raise ValueError("Functional source hash inventory is incomplete or unexpected")
        mismatches = [name for name in sorted(required)
                      if hashlib.sha256((root / name).read_bytes()).hexdigest() != declared[name]]
        result["mismatched_sources"] = mismatches
        if mismatches:
            raise ValueError("Functional evidence belongs to different source bytes")
        if archive is not None:
            archive = Path(archive)
            archive.parent.mkdir(parents=True, exist_ok=True)
            with archive.open("xb") as stream:
                stream.write(raw)
            result["archived_as"] = "functional/VALIDATION.json"
        result.update(accepted=True, passed_cases=len(tests), verified_source_files=len(required))
    except (OSError, ValueError, TypeError) as exc:
        result["error"] = str(exc)
    return result
