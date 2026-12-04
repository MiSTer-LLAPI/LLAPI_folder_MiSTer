# SPDX-License-Identifier: GPL-2.0-or-later
"""Run the supported Quartus image while evidence collection stays on the host."""
from pathlib import Path
import re
import subprocess
import uuid

BUILD_IMAGE = "raetro/quartus@sha256:55442b161163dc7723e3d4917ce046fcb682478365fe9320756c9a4ae7d7d4ce"
EXPECTED_VERSION = "17.0.2 Build 602 Lite Edition"
QUARTUS_TOOLS = {"quartus_sh", "quartus_sta"}


def container_command(command, workspace):
    if not command or command[0] not in QUARTUS_TOOLS:
        raise ValueError("Only the reviewed Quartus tools may use the compiler container")
    workspace = str(Path(workspace).resolve())
    if "," in workspace:
        raise ValueError("Docker bind-mount paths must not contain a comma")
    name = "coleco-llapi-" + uuid.uuid4().hex
    argv = ["docker", "run", "--rm", "--name", name,
            "--mount", f"type=bind,source={workspace},target={workspace}",
            "--workdir", workspace,
            "--entrypoint", "/opt/intelFPGA/quartus/bin/" + command[0],
            BUILD_IMAGE, *command[1:]]
    return argv, name


def cleanup_container(name):
    """Remove a running timed-out container; --rm may already have removed it."""
    command = ["docker", "rm", "--force", name]
    result = {"command": command, "accepted": False}
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=30)
        result.update(returncode=process.returncode,
                      stdout=process.stdout, stderr=process.stderr)
        absent = process.stderr.strip() in {
            "Error response from daemon: No such container: " + name,
            "Error response from daemon: No such object: " + name,
            "Error: No such object: " + name,
        }
        result["accepted"] = process.returncode == 0 or absent
    except (OSError, subprocess.TimeoutExpired) as error:
        result["error"] = str(error)
    return result


def version_evidence(log):
    # Keep the original output and require the exact compiler that matches the
    # native ColecoVision qsf/qip contract. A compatible-looking major version is not enough.
    lines = re.findall(r"^\s*Version\s+([^\r\n]+)", log, re.M)
    accepted = len(lines) == 1 and bool(re.fullmatch(
        r"17\.0\.2\s+Build\s+602\b[^\r\n]*\bLite Edition\s*", lines[0]))
    return {"accepted": accepted, "expected": EXPECTED_VERSION,
            "observed_version_lines": lines}
