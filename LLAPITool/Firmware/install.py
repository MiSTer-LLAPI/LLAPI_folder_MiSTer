#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install one shared Controller Lab/BlisSTer firmware watcher on official Main."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import fcntl
import json
import os
from pathlib import Path, PurePosixPath
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile

BEGIN = "# BEGIN BLISSTER UPDATER SERVICE v1"
END = "# END BLISSTER UPDATER SERVICE v1"
BASE = PurePosixPath("LLAPITool/Firmware")
PROCESS_LOCK = Path("/tmp/blisster-updater.lock")
FW_SHA256 = "9b1069c149c2712a9e0aa020e58f7626224ff352f0e0df49b705a9a84d660a34"
FLASH_SHA256 = "98260024c821b3fe7a08188c9edbe0013b88c52c5f8b39508485f3a9ac4c8b3d"
SUPPORTED_CORE_NAMES = ["Controller Lab", "LLAPI Laboratory", "LLAPI Tool", "BlisSTerUpdater"]
CORE_PREFIX = "_Enhanced SNAC+LLAPI/_Utilities/Controller_Lab_"


def remove_block(text: str) -> str:
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == END]
    if not starts and not ends:
        return text
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        raise ValueError("Startup has an ambiguous BlisSTer block; no file was changed")
    return "".join(lines[:starts[0]] + lines[ends[0] + 1:])


def startup_text(existing: str, root: Path, enabled: bool) -> str:
    clean = remove_block(existing)
    if not enabled:
        return clean
    # Reuse the historical service's managed markers. Replacing this one
    # block avoids competing autostart watchers and preserves its full backup.
    command = "sh " + shlex.quote(str(root / BASE / "start.sh"))
    block = f"{BEGIN}\n{command} >/dev/null 2>&1 &\n{END}\n"
    # Insert before existing commands, including a possible early exit. Keep
    # the user's shebang and every other byte of their startup script.
    if clean.startswith("#!"):
        head, sep, body = clean.partition("\n")
        if not sep:
            head += "\n"
        else:
            head += sep
        return head + block + body
    return block + clean


def validate_bundle(root: Path) -> None:
    manifest_path = root / BASE / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if (manifest.get("schema_version") != 1 or manifest.get("project") != "Controller Lab Firmware"
            or manifest.get("default_mode") != "check-only"
            or manifest.get("target_firmware") != "3.0.034.1"
            or manifest.get("supported_core_names") != SUPPORTED_CORE_NAMES):
        raise ValueError("Expected the shared Controller Lab firmware service manifest")
    if (manifest.get("hardware_validated") is not False
            or manifest.get("firmware_hardware_validated") is not False):
        raise ValueError("Expected an explicitly experimental package")
    if manifest.get("timing_accepted") is not True:
        raise ValueError("The package does not contain an accepted FPGA timing result")
    entries = manifest.get("files")
    if not isinstance(entries, dict) or not entries:
        raise ValueError("Package file manifest is empty")
    required = {
        "LLAPITool/Firmware/host/blisster_updater.py",
        "LLAPITool/Firmware/start.sh",
        "LLAPITool/Firmware/install.py",
        "LLAPITool/Firmware/package/3.0.034.1.hex",
        "LLAPITool/Firmware/package/blisSTer_flash",
        "Scripts/llapi_tool_firmware_install.sh",
    }
    if not required.issubset(entries):
        raise ValueError("Package manifest omits required components")
    cores = [n for n in entries if n.startswith(CORE_PREFIX) and n.endswith(".rbf")]
    if len(cores) != 1:
        raise ValueError("Package manifest must contain exactly one Controller Lab FPGA core")
    if (entries.get("LLAPITool/Firmware/package/3.0.034.1.hex") != FW_SHA256
            or entries.get("LLAPITool/Firmware/package/blisSTer_flash") != FLASH_SHA256):
        raise ValueError("Historical firmware/programmer pins differ")
    for name, digest in entries.items():
        relative = PurePosixPath(name)
        if (relative.is_absolute() or ".." in relative.parts or "\\" in name
                or relative.as_posix() != name
                or not (name.startswith("LLAPITool/Firmware/")
                        or name == "Scripts/llapi_tool_firmware_install.sh"
                        or (name.startswith(CORE_PREFIX)
                            and name.endswith(".rbf")))):
            raise ValueError("Unsafe path in package manifest")
        if not isinstance(digest, str) or len(digest) != 64:
            raise ValueError("Invalid package checksum")
        path = root.joinpath(*relative.parts)
        for parent in (path, *path.parents):
            if parent == root:
                break
            if parent.is_symlink():
                raise ValueError(f"Refusing symbolic package path: {name}")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Package file missing or changed: {name}")


def write_startup(path: Path, text: str) -> Path | None:
    if path.is_symlink():
        raise ValueError("Refusing to replace a symbolic startup file")
    existing = path.read_bytes() if path.exists() else None
    data = text.encode("utf-8")
    if existing == data:
        return None
    backup = None
    if existing is not None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        backup = path.with_name(path.name + ".blisster-backup-" + stamp)
        shutil.copyfile(path, backup)
    fd, temporary = tempfile.mkstemp(prefix=".blisster-startup-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, (path.stat().st_mode & 0o777) if path.exists() else 0o755)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return backup


def service_is_running(lock_path: Path = PROCESS_LOCK) -> bool:
    """Probe the historical process lock without altering its owner or PID.

    A running helper may be programming USB even when its core is no longer
    visible. Never signal it or replace its process as part of installation.
    """
    try:
        fd = os.open(str(lock_path), os.O_RDWR | os.O_CLOEXEC | os.O_NOFOLLOW)
    except FileNotFoundError:
        return False
    try:
        details = os.fstat(fd)
        if not stat.S_ISREG(details.st_mode) or details.st_uid != os.geteuid() or details.st_nlink != 1:
            raise OSError("Unsafe existing updater process lock")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False
    finally:
        os.close(fd)


def start_shared_service(root: Path) -> bool:
    if service_is_running():
        print("An updater helper is already running and was left untouched.")
        print("The shared startup entry takes effect after a reboot when no flash is active.")
        return False
    subprocess.Popen(["sh", str(root / BASE / "start.sh")],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/media/fat"))
    parser.add_argument("--no-start", action="store_true", help="install startup entry only")
    parser.add_argument("--disable-autostart", action="store_true",
                        help="remove only the managed startup entry; keep files and running tasks")
    args = parser.parse_args(argv)
    root = args.root.absolute()
    if sys.version_info < (3, 9):
        raise ValueError("Python 3.9 or newer is required")
    if not args.disable_autostart and not args.no_start and root != Path("/media/fat"):
        raise ValueError("Use --no-start for a staging root")
    if root.is_symlink() or not (root / "linux").is_dir() or (root / "linux").is_symlink():
        raise ValueError("Expected a MiSTer FAT root containing a real linux directory")
    if not args.disable_autostart:
        validate_bundle(root)
    path = root / "linux/user-startup.sh"
    if path.is_symlink():
        raise ValueError("Refusing symbolic startup file")
    existing = path.read_bytes().decode("utf-8") if path.exists() else "#!/bin/sh\n"
    changed = startup_text(existing, root, not args.disable_autostart)
    backup = write_startup(path, changed)
    if backup:
        print("Previous startup saved as " + str(backup))
    if args.disable_autostart:
        print("BlisSTer autostart removed. Running operations were not interrupted.")
        print("The helper will no longer start automatically after the next reboot.")
    else:
        print("Shared Controller Lab / BlisSTer Updater helper installed in CHECK-ONLY mode.")
        print("No firmware was flashed. Open Controller Lab from Enhanced / Utilities.")
        if not args.no_start:
            start_shared_service(root)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, UnicodeError) as error:
        print("Install stopped: " + str(error), file=sys.stderr)
        raise SystemExit(1)
