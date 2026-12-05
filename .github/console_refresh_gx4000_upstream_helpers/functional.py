# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind the GX4000 functional receipt to the exact current integration files."""
import hashlib
import json
from pathlib import Path

from .latest_upstream import LEGACY_SHA, UPSTREAM_SHA

REQUIRED_CASES = {
    "source_contracts", "guide_menu", "decode", "native_routes",
    "mailbox_15_half7", "mailbox_15_half31", "port_ack0", "port_ack1",
    "serial_half7813", "serial_half31001", "cdc_inventory",
    "video_luma_equivalence", "ascal_vcounter_equivalence",
}
FIXED_SOURCES = {
    ".github/workflows/build.yml", ".github/workflows/gx4000-llapi12.yml",
    "scripts/ci/check-public-tree.py",
    "Amstrad.qpf", "Amstrad.qsf", "Amstrad.sv", "Amstrad.sdc", "files.qip",
    "llapi/UPSTREAM.json", "llapi/constraints.sdc", "llapi/GX4000_LLAPI12_Experimental.mgl",
    "llapi/rtl/llapi_protocol.sv", "llapi/rtl/llapi_controller_port.sv",
    "llapi/rtl/llapi_snapshot_cdc.sv", "llapi/rtl/gx4000_llapi_bridge.sv",
    "llapi/rtl/gx4000_llapi_decode.sv", "rtl/joydb.sv",
    "rtl/amstrad_video_color.sv", "rtl/color_mix.sv", "sys/ascal.vhd",
    "llapi/build_helpers/native.py",
    "rtl/plus/plus_load_model.v", "rtl/plus/plus_menu_capability_mask.v",
    "rtl/pll.v", "rtl/pll/pll_0002.v", "sys/hps_io.sv", "sys/emu_ports.vh",
    "sys/sys.qip", "sys/sys.tcl", "sys/sys_top.sdc", "sim/TESTS.md",
    "sim/select_tests.py", "scripts/ci/install-verilator.sh",
    "llapi/tests/Makefile", "sim/Makefile", "sim/plus/Makefile",
}



def source_paths(root):
    root = Path(root)
    return FIXED_SOURCES | {
        str(path.relative_to(root)) for path in (root / "llapi/tests").glob("*")
        if path.suffix in (".sv", ".py", ".tcl")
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
        if data.get("failure") or data.get("upstream_reference") != UPSTREAM_SHA or data.get("legacy_llapi_reference") != LEGACY_SHA or data.get("driver_version") != "1.2":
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
