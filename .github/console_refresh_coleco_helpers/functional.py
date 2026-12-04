# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind the Coleco functional receipt to the exact current integration files."""
import hashlib
import json
from pathlib import Path

from .latest_upstream import LEGACY_SHA, UPSTREAM_SHA

REQUIRED_CASES = {
    "source_contracts", "guide_menu", "profiles", "keyboard", "native_status",
    "mailbox_1_7", "mailbox_48_7", "mailbox_48_31", "serial_bridge_11719",
    "serial_bridge_31711", "llapi12_port_ack0", "llapi12_port_ack1", "cdc_inventory",
}
FIXED_SOURCES = {
    "ColecoVision.qpf", "ColecoVision.qsf", "ColecoVision.sv", "Coleco_savestates.sst",
    "files.qip", "llapi/UPSTREAM.json", "llapi/rtl/llapi_controller_port.sv",
    "llapi/rtl/llapi_protocol.sv", "rtl/coleco_keypad_keyboard.sv",
    "rtl/coleco_llapi_bridge.sv", "rtl/coleco_llapi_profile.sv", "rtl/cv_console.vhd",
    "rtl/cv_ctrl.vhd", "rtl/llapi_cdc.sdc", "rtl/llapi_snapshot_cdc.sv", "rtl/pll.v",
    "rtl/pll/pll_0002.v", "rtl/savestate.sv", "rtl/savestate_keys.sv",
    "sys/emu_ports.vh", "sys/hps_io.sv", "sys/sys.qip", "sys/sys.tcl", "sys/sys_top.sdc",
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
        if data.get("failure") or data.get("upstream_reference") != UPSTREAM_SHA or data.get("llapi_parent") != LEGACY_SHA or data.get("driver_version") != "1.2":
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
