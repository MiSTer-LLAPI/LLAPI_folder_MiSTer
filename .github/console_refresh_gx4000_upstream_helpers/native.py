# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind the fork-required native regressions to the same current source inputs."""
import hashlib
import json
from pathlib import Path
from .functional import source_paths
from .latest_upstream import UPSTREAM_SHA

VERILATOR_VERSION = "5.052"
VERILATOR_COMMIT = "ea338be98e1e838d3518809ce8899f85a009963c"
REQUIRED_COMMANDS = {"version_check", "pin_check", "index_check", "selected_tests"}
REQUIRED_BENCHES = {
    "sim video-presentation-test", "sim ssm-dt-trace-test", "sim b18-save-admission-test",
    "sim video-color-test", "sim video-output-test",
    "sim/plus run/rom_loader_route_tests", "sim/plus run/rom_presence_tests",
    "sim/plus run/classic_rom_loader_tests",
    "llapi/tests functional-test",
}

ASCAL_ORIGINAL_GUARD = b"IF o_vcpt_pre3+1>=o_vtotal THEN"
ASCAL_REVIEWED_GUARD = b"IF o_vcpt_pre3>=o_vtotal-1 THEN"
COLOR_ORIGINAL_LUMA = b"wire [15:0] px_plus = R_plus_raw * 16'd59 + G_plus_raw * 16'd177 + B_plus_raw * 16'd20;"
LOGIC_TIMING_CANDIDATE = {
    "parent_source_commit": "7140587f8688b03800cbd0b02aae3ab9565671c6",
    "parent_source_tree": "ef0b40af354302d79a8ad198efcf02d881076436",
    "parent_run_id": "47514361114",
    "parent_native_setup_slack_ns": -0.288,
    "parent_multicorner_setup_slack_ns": -0.406,
    "parent_timing_accepted": False,
    "placement_seed": 2,
    "rtl_scope": "Exact combinational Plus luma lookup substitution and integer vertical-wrap predicate reassociation",
    "clocks_sdc_latency_and_priorities_changed": False,
    "automatic_seed_sweep": False,
    "result": "pending_new_build",
}


def reviewed_color_luma():
    """Render the three fixed 16-entry unsigned tables, not a general RTL waiver."""
    lines = [
        "// The native nibble expansion is exactly 17*n. These 16-entry lookups",
        "// retain every luma bit and replace the arithmetic that mapped to the DSP",
        "// multiplier in the measured ioctl/snapshot-to-plus_rgb path.",
        "// No enable, register or latency changes.",
    ]
    for channel, weight in (("r", 1003), ("g", 3009), ("b", 340)):
        name = "plus_luma_" + channel
        lines += [f"function automatic [15:0] {name}(input [3:0] level);",
                  "    begin", "        case (level)"]
        lines += [f"            4'd{level}: {name} = 16'd{level * weight};" for level in range(16)]
        # Preserve the original multiplication's unknown result for X/Z input.
        lines += [f"            default: {name} = 16'hxxxx;",
                  "        endcase", "    end", "endfunction"]
    lines += ["wire [15:0] px_plus = (plus_luma_r(r4) + plus_luma_b(b4)) + plus_luma_g(g4);"]
    return "\n".join(lines).encode()


def reviewed_color_source(upstream):
    if upstream.count(COLOR_ORIGINAL_LUMA) != 1 or b"function automatic [15:0] plus_luma_" in upstream:
        raise ValueError("Pinned upstream does not contain the unique original luma expression")
    return upstream.replace(COLOR_ORIGINAL_LUMA, reviewed_color_luma(), 1)


def reviewed_ascal_source(upstream):
    if upstream.count(ASCAL_ORIGINAL_GUARD) != 1 or ASCAL_REVIEWED_GUARD in upstream:
        raise ValueError("Pinned upstream does not contain the unique original vertical-wrap predicate")
    return upstream.replace(ASCAL_ORIGINAL_GUARD, ASCAL_REVIEWED_GUARD, 1)


def reviewed_logic_manifest(manifest):
    actual = json.dumps(manifest.get("logic_timing_candidate"), sort_keys=True, allow_nan=False)
    expected = json.dumps(LOGIC_TIMING_CANDIDATE, sort_keys=True, allow_nan=False)
    if actual != expected:
        raise ValueError("Manifest does not declare the exact reviewed video timing candidate")


def native_evidence(path, root, archive=None):
    path, root = Path(path), Path(root)
    result = {"accepted": False, "receipt": str(path)}
    try:
        raw = path.read_bytes()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get("accepted") is not True:
            raise ValueError("The fork-required native regression gate did not pass")
        if data.get("upstream_reference") != UPSTREAM_SHA or data.get("verilator_expected_commit") != VERILATOR_COMMIT:
            raise ValueError("Native regression provenance differs from the reviewed fork/pin")
        if not data.get("verilator_version", "").startswith("Verilator " + VERILATOR_VERSION + " "):
            raise ValueError("Native tests used a different Verilator release")
        commands = data.get("commands")
        if not isinstance(commands, list) or len(commands) != len(REQUIRED_COMMANDS):
            raise ValueError("Incomplete native command evidence")
        if any(not isinstance(item, dict) for item in commands) or {item.get("case") for item in commands} != REQUIRED_COMMANDS or any(item.get("returncode") != 0 for item in commands):
            raise ValueError("Missing, duplicate or failed native command")
        if not REQUIRED_BENCHES <= set(data.get("selected_benches", [])):
            raise ValueError("Required native selection was omitted")
        declared = data.get("sources_sha256")
        expected = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                    for name in sorted(source_paths(root))}
        if declared != expected:
            raise ValueError("Native regression evidence belongs to different source bytes")
        if archive:
            archive = Path(archive)
            archive.parent.mkdir(parents=True, exist_ok=True)
            with archive.open("xb") as stream:
                stream.write(raw)
            result["archived_as"] = "native/NATIVE-VALIDATION.json"
        result.update(accepted=True, receipt_sha256=hashlib.sha256(raw).hexdigest(),
                      selected_benches=data["selected_benches"])
    except (OSError, ValueError, TypeError) as exc:
        result["error"] = str(exc)
    return result
