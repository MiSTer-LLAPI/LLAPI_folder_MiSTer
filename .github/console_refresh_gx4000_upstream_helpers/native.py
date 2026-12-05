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
    "sim/plus run/rom_loader_route_tests", "sim/plus run/rom_presence_tests",
    "sim/plus run/classic_rom_loader_tests",
    "llapi/tests functional-test",
}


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
