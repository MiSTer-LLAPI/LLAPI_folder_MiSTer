#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright 2026 UltimateMiSTer.com (RickDangerous)
"""Experimental BlisSTer firmware updater companion (Python 3.9+, stdlib).

Loading a core, opening a serial connection or checking a package never flashes
hardware. The separate --enable-flash gate is disabled by default. P1/P2 are
operator labels; the existing programmer cannot establish physical port identity.
Installed firmware is unknown. A successful programmer exit is not read-back
verification. See ../PROTOCOL.md for the wire contract.
"""

import argparse
import concurrent.futures
import dataclasses
import enum
import fcntl
import hashlib
import json
import logging
import logging.handlers
import os
from pathlib import Path
import platform
import queue
import re
import secrets
import select
import signal
import stat
import struct
import subprocess
import tempfile
import termios
import threading
import time
import urllib.parse
import urllib.request


LOG = logging.getLogger("blisster-updater")
CORE_NAME = "BlisSTerUpdater"
SUPPORTED_CORE_NAMES = frozenset((CORE_NAME, "Controller Lab", "LLAPI Laboratory", "LLAPI Tool"))
# Keep the historical helper's process/UART locks. The installer replaces its
# managed startup entry with this shared watcher; it never launches a second
# programmer or terminates an already running helper/flash.
PROCESS_LOCK = "/tmp/blisster-updater.lock"
UART_LOCK = "/tmp/blisster-updater-uart.lock"
TARGET_VERSION = "3.0.034.1"
FW_NAME = "3.0.034.1.hex"
FW_SHA256 = "9b1069c149c2712a9e0aa020e58f7626224ff352f0e0df49b705a9a84d660a34"
FLASH_NAME = "blisSTer_flash"
FLASH_SHA256 = "98260024c821b3fe7a08188c9edbe0013b88c52c5f8b39508485f3a9ac4c8b3d"
PACKAGE_BASE = "https://raw.githubusercontent.com/MiSTer-LLAPI/blisSTer_flash/master/release/"
MAX_FILE_BYTES = 1024 * 1024
MAX_APP_ADDRESS = 32768 - 2048
FRAME_GAP = 0.100
LINK_TIMEOUT = 3.0
PREPARE_TIMEOUT = 60.0
HEADER = struct.Struct("<2sBBHBBBBBBH")


class Kind(enum.IntEnum):
    HELLO = 1
    COMMAND = 2
    STATUS = 3


class Command(enum.IntEnum):
    POLL = 0
    CHECK = 1
    PREPARE = 2
    CONFIRM = 3
    CANCEL = 4


class State(enum.IntEnum):
    IDLE = 0
    CHECKING = 1
    READY = 2
    WAIT_RESET = 3
    FLASHING = 4
    RELEASE_RESET = 5
    DONE = 6
    ERROR = 7
    DISABLED = 8


class Error(enum.IntEnum):
    NONE = 0
    BAD_REQUEST = 1
    BAD_SESSION = 2
    BAD_STATE = 3
    PACKAGE = 4
    NO_BOOTLOADER = 5
    MULTIPLE_BOOTLOADERS = 6
    FLASH_FAILED = 7
    LINK_TIMEOUT = 8
    FLASH_DISABLED = 9
    IO = 10
    CANCELLED = 11
    CORE_CHANGED = 12


class Flag(enum.IntFlag):
    VERIFIED = 1
    ENABLED = 2
    EXPERIMENTAL = 4
    BOTH = 8
    P1_DONE = 16
    P2_DONE = 32


def crc16(data):
    value = 0xFFFF
    for byte in data:
        value ^= byte << 8
        for _ in range(8):
            value = ((value << 1) ^ (0x1021 if value & 0x8000 else 0)) & 0xFFFF
    return value


@dataclasses.dataclass(frozen=True)
class Frame:
    kind: int
    seq: int = 0
    code: int = 0
    port: int = 0
    progress: int = 0
    flags: int = 0
    error: int = 0
    token: int = 0

    def encode(self):
        head = HEADER.pack(b"BU", 1, self.kind, self.seq, self.code, self.port,
                           self.progress, self.flags, self.error, 0, self.token)
        return head + struct.pack("<H", crc16(head))

    @classmethod
    def decode(cls, data):
        if len(data) != 16 or crc16(data[:14]) != struct.unpack_from("<H", data, 14)[0]:
            raise ValueError("bad frame length or CRC")
        magic, version, kind, seq, code, port, progress, flags, error, reserved, token = HEADER.unpack(data[:14])
        if magic != b"BU" or version != 1 or reserved or kind not in (1, 2, 3):
            raise ValueError("bad frame header")
        if kind in (Kind.HELLO, Kind.COMMAND) and (progress or flags or error):
            raise ValueError("request has response-only fields")
        if kind == Kind.HELLO and (seq or code or port or token):
            raise ValueError("HELLO fields must be zero")
        if kind == Kind.STATUS and (progress > 100 or flags & 0xC0):
            raise ValueError("invalid status fields")
        return cls(kind, seq, code, port, progress, flags, error, token)


class FrameDecoder:
    """Resynchronising stream decoder; corrupt input cannot become a command."""

    def __init__(self):
        self.buffer = bytearray()
        self.last_byte = None

    def feed(self, data, now):
        if self.last_byte is not None and now - self.last_byte > FRAME_GAP:
            self.buffer.clear()
        if data:
            self.last_byte = now
            self.buffer.extend(data)
        frames = []
        while self.buffer:
            index = self.buffer.find(b"BU")
            if index < 0:
                self.buffer[:] = b"B" if self.buffer[-1:] == b"B" else b""
                break
            del self.buffer[:index]
            if len(self.buffer) < 16:
                break
            try:
                frame = Frame.decode(bytes(self.buffer[:16]))
            except ValueError:
                del self.buffer[0]
                continue
            del self.buffer[:16]
            frames.append(frame)
        return frames


class UpdaterError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def validate_intel_hex(data):
    """Validate the subset actually understood by the preserved programmer.

    The programmer ignores non-data records, so accepting extended addresses
    would silently write to the wrong location. Only data and EOF are accepted.
    Reject checksum errors, overlap, missing reset vector, bootloader addresses,
    trailing records, malformed text and empty images before execution.
    """
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError("firmware is not ASCII Intel HEX") from exc
    occupied = set()
    eof = False
    for line in text.splitlines():
        if eof or not re.fullmatch(r":[0-9A-Fa-f]+", line) or len(line) % 2 != 1:
            raise ValueError("malformed or trailing Intel HEX record")
        record = bytes.fromhex(line[1:])
        if len(record) < 5 or len(record) != record[0] + 5 or sum(record) & 0xFF:
            raise ValueError("Intel HEX length or checksum mismatch")
        length, address, kind = record[0], int.from_bytes(record[1:3], "big"), record[3]
        if kind == 1:
            if length or address:
                raise ValueError("invalid EOF record")
            eof = True
        elif kind == 0:
            if not length or address + length > MAX_APP_ADDRESS:
                raise ValueError("empty record or firmware exceeds application flash")
            addresses = set(range(address, address + length))
            if addresses & occupied:
                raise ValueError("overlapping Intel HEX records")
            occupied.update(addresses)
        else:
            raise ValueError("unsupported Intel HEX record type")
    if not eof or not occupied or not all(i in occupied for i in range(4)):
        raise ValueError("missing EOF, data or reset vector")
    return min(occupied), max(occupied) + 1


def validate_arm_elf(data):
    if (len(data) < 52 or data[:7] != b"\x7fELF\x01\x01\x01"
            or struct.unpack_from("<H", data, 16)[0] not in (2, 3)
            or struct.unpack_from("<H", data, 18)[0] != 40
            or struct.unpack_from("<I", data, 20)[0] != 1
            or struct.unpack_from("<H", data, 40)[0] != 52):
        raise ValueError("programmer is not a 32-bit little-endian ARM ELF")


@dataclasses.dataclass(frozen=True)
class PackageSpec:
    firmware_name: str = FW_NAME
    firmware_sha256: str = FW_SHA256
    programmer_name: str = FLASH_NAME
    programmer_sha256: str = FLASH_SHA256


class VerifiedPackage:
    def __init__(self, temporary, spec, start, end):
        self.temporary = temporary
        self.spec = spec
        self.firmware = Path(temporary.name) / spec.firmware_name
        self.programmer = Path(temporary.name) / spec.programmer_name
        self.start = start & ~127
        self.end = (end + 127) & ~127

    def revalidate(self):
        firmware = self.firmware.read_bytes()
        programmer = self.programmer.read_bytes()
        _verify_bytes(firmware, self.spec.firmware_sha256, "firmware")
        _verify_bytes(programmer, self.spec.programmer_sha256, "programmer")
        validate_intel_hex(firmware)
        validate_arm_elf(programmer)

    def close(self):
        self.temporary.cleanup()


def _verify_bytes(data, expected, label):
    if len(data) > MAX_FILE_BYTES or hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(label + " SHA-256 mismatch or excessive size")


class _HTTPSRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        if urllib.parse.urlsplit(new_url).scheme != "https":
            raise ValueError("refusing a non-HTTPS redirect")
        return super().redirect_request(request, fp, code, message, headers, new_url)


class PackageStore:
    def __init__(self, directory, download=False, spec=None):
        self.directory = Path(directory)
        self.download = download
        self.spec = spec or PackageSpec()

    def _read(self, name):
        source = self.directory / name
        try:
            with source.open("rb") as handle:
                return handle.read(MAX_FILE_BYTES + 1)
        except FileNotFoundError:
            if not self.download:
                raise ValueError("missing offline package file: " + name)
        # Hashes are compiled into this helper, never taken from the download.
        url = PACKAGE_BASE + urllib.parse.quote(name)
        opener = urllib.request.build_opener(_HTTPSRedirects())
        with opener.open(url, timeout=15) as response:
            if urllib.parse.urlsplit(response.geturl()).scheme != "https":
                raise ValueError("package download is not HTTPS")
            return response.read(MAX_FILE_BYTES + 1)

    def check(self):
        temporary = None
        try:
            firmware = self._read(self.spec.firmware_name)
            programmer = self._read(self.spec.programmer_name)
            _verify_bytes(firmware, self.spec.firmware_sha256, "firmware")
            _verify_bytes(programmer, self.spec.programmer_sha256, "programmer")
            start, end = validate_intel_hex(firmware)
            validate_arm_elf(programmer)
            # Private immutable-to-other-users snapshot removes source-file races.
            temporary = tempfile.TemporaryDirectory(prefix="blisster-package-")
            root = Path(temporary.name)
            (root / self.spec.firmware_name).write_bytes(firmware)
            (root / self.spec.programmer_name).write_bytes(programmer)
            (root / self.spec.firmware_name).chmod(0o400)
            (root / self.spec.programmer_name).chmod(0o500)
            return VerifiedPackage(temporary, self.spec, start, end)
        except Exception as exc:
            if temporary is not None:
                temporary.cleanup()
            raise UpdaterError(Error.PACKAGE, str(exc)) from exc


@dataclasses.dataclass(frozen=True)
class Bootloader:
    path: str
    manufacturer: str = "BLISS-BOX"
    product: str = "BLISS-BOX UPDATOR"


def enumerate_bootloaders(directory=Path("/sys/bus/usb/devices")):
    result = []
    try:
        for device in Path(directory).iterdir():
            try:
                vendor = (device / "idVendor").read_text().strip().lower()
                product = (device / "idProduct").read_text().strip().lower()
                if (vendor, product) == ("16d0", "0a5f"):
                    # Count every matching VID/PID, even an incompletely
                    # enumerated second device. Missing strings must not hide
                    # a second bootloader from the single-device guard.
                    strings = []
                    for attribute in ("manufacturer", "product"):
                        try:
                            strings.append((device / attribute).read_text().strip())
                        except FileNotFoundError:
                            strings.append("")
                    result.append(Bootloader(str(device.resolve()), *strings))
            except FileNotFoundError:
                # USB interfaces and devices removed during enumeration are normal.
                continue
    except OSError as exc:
        raise UpdaterError(Error.IO, "cannot enumerate USB: " + str(exc)) from exc
    return result


def require_one(devices):
    if not devices:
        raise UpdaterError(Error.NO_BOOTLOADER, "hold the selected RESET: no bootloader present")
    if len(devices) != 1:
        raise UpdaterError(Error.MULTIPLE_BOOTLOADERS, "only one USB bootloader may be present")
    return devices[0]


class FlashRunner:
    """Runs only the pinned existing ARM programmer; never emulates its USB I/O."""

    def __init__(self, enumerate_devices):
        self.enumerate_devices = enumerate_devices

    def __call__(self, package, selected, report_progress):
        if platform.system() != "Linux" or not platform.machine().lower().startswith("arm") or not Path("/media/fat").is_dir():
            raise UpdaterError(Error.IO, "real flashing requires an ARM Linux MiSTer")
        try:
            package.revalidate()
        except Exception as exc:
            raise UpdaterError(Error.PACKAGE, "staged package changed: " + str(exc)) from exc
        current = require_one(self.enumerate_devices())
        if current != selected or current.manufacturer != "BLISS-BOX" or current.product != "BLISS-BOX UPDATOR":
            raise UpdaterError(Error.IO, "bootloader changed or its USB identity is unexpected")
        process = subprocess.Popen([str(package.programmer), "-r", str(package.firmware), "16d0", "0a5f"],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, close_fds=True)
        # No kill-on-link-loss or process timeout: an active flash must finish.
        pending = b""
        try:
            while True:
                chunk = os.read(process.stdout.fileno(), 1024)
                if not chunk:
                    break
                pending = (pending + chunk)[-8192:]
                pieces = re.split(b"[\r\n]", pending)
                pending = pieces.pop()
                for piece in pieces:
                    line = piece.decode("utf-8", "replace")
                    if line:
                        LOG.info("programmer: %s", line)
                    match = re.search(r"0x([0-9a-fA-F]+) \.\.\. 0x([0-9a-fA-F]+)", line)
                    if match:
                        # The programmer prints the block before sending it.
                        written = int(match.group(1), 16) - package.start
                        report_progress(max(0, min(99, written * 100 // (package.end - package.start))))
            if pending:
                LOG.info("programmer: %s", pending.decode("utf-8", "replace"))
        finally:
            process.stdout.close()
            code = process.wait()
        if code:
            raise UpdaterError(Error.FLASH_FAILED, "programmer exited with status " + str(code))
        return True


class Engine:
    """Single-threaded protocol state machine; workers return immutable outcomes."""

    def __init__(self, check_package, enumerate_devices, run_flash, enable_flash=False,
                 clock=time.monotonic, executor=None):
        self.clock = clock
        self.check_package = check_package
        self.enumerate_devices = enumerate_devices
        self.run_flash = run_flash
        self.enabled = enable_flash
        self.executor = executor or concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self.owns_executor = executor is None
        self.state = State.IDLE if enable_flash else State.DISABLED
        self.error = Error.NONE
        self.progress = 0
        self.port = 0
        self.token = 0
        self.session_valid = False
        self.seq = 0
        self.session_counter = secrets.randbelow(65535)
        self.verified = False
        self.completed = 0
        self.both = False
        self.package = None
        self.ports = []
        self.generation = 0
        self.jobs = []
        self.progress_events = queue.SimpleQueue()
        self.last_input = None
        self.deadline = None
        self.abandoned = Error.NONE

    @property
    def flashing(self):
        return self.state == State.FLASHING

    def status(self):
        flags = Flag.EXPERIMENTAL | (Flag.ENABLED if self.enabled else 0)
        flags |= Flag.VERIFIED if self.verified else 0
        flags |= Flag.BOTH if self.both else 0
        flags |= self.completed
        return Frame(Kind.STATUS, self.seq, self.state, self.port, self.progress, int(flags), self.error, self.token)

    def _close_package(self):
        if self.package is not None:
            self.package.close()
            self.package = None

    def _invalidate_pending(self):
        self.generation += 1
        self.ports = []
        self.deadline = None
        for future, generation, kind, prepared in self.jobs:
            if kind == "check":
                future.cancel()
        if not self.flashing:
            self._close_package()

    def _failure(self, code, message):
        self.error = code
        LOG.warning("%s: %s", Error(code).name, message)

    def disconnect(self, reason):
        self.session_valid = False
        if self.flashing:
            self.abandoned = self.abandoned or reason
            self.error = self.abandoned
            self.ports = [self.port]
            self.deadline = None
            return
        self.token = 0
        if self.state == State.RELEASE_RESET:
            self.abandoned = self.abandoned or reason
            self.error = self.abandoned
            self.ports = []
            self.deadline = None
            return
        if self.state == State.CHECKING or self.state == State.WAIT_RESET:
            self._invalidate_pending()
            self.state = State.ERROR
            self._failure(reason, "unconfirmed operation disarmed")

    def _hello(self, now):
        if self.flashing:
            return None
        preserve = self.state in (State.RELEASE_RESET, State.DONE) or bool(self.completed)
        if self.state == State.RELEASE_RESET:
            self.abandoned = self.abandoned or Error.LINK_TIMEOUT
        self._invalidate_pending()
        self.session_counter = self.session_counter % 65535 + 1
        self.token = self.session_counter
        self.session_valid = True
        self.seq = 0
        self.last_input = now
        if not preserve:
            self.state = State.IDLE if self.enabled else State.DISABLED
            self.error = Error.NONE
            self.port = self.progress = self.completed = 0
            self.both = False
            self.abandoned = Error.NONE
        elif self.state == State.RELEASE_RESET:
            self.error = self.abandoned
        elif self.state not in (State.DONE, State.ERROR):
            self.state = State.ERROR
            self.error = Error.LINK_TIMEOUT
        return self.status()

    def handle(self, request, now=None):
        now = self.clock() if now is None else now
        self.tick(now)
        if request.kind == Kind.HELLO:
            return self._hello(now)
        if request.kind != Kind.COMMAND:
            return None
        if not self.token or not self.session_valid or request.token != self.token:
            if self.error not in (Error.LINK_TIMEOUT, Error.CORE_CHANGED, Error.IO):
                self._failure(Error.BAD_SESSION, "stale or absent session token")
            return self.status()
        self.last_input = now
        if request.code == Command.POLL:
            return self.status()
        delta = (request.seq - self.seq) & 0xFFFF
        if not 0 < delta < 0x8000:
            return self.status()
        # ACK all syntactically valid fresh actions, including rejected actions.
        self.seq = request.seq
        if request.port not in (0, 1, 2, 3) or request.code not in (1, 2, 3, 4):
            self._failure(Error.BAD_REQUEST, "unknown command or port")
            return self.status()
        if request.code == Command.CANCEL:
            if self.flashing:
                self._failure(Error.BAD_STATE, "active flashing cannot be cancelled")
            else:
                self._invalidate_pending()
                self.state = State.ERROR
                self.error = Error.CANCELLED
            return self.status()
        if request.code in (Command.CHECK, Command.PREPARE):
            if self.state in (State.CHECKING, State.FLASHING, State.WAIT_RESET, State.RELEASE_RESET):
                self._failure(Error.BAD_STATE, "finish or cancel the current operation first")
                return self.status()
            prepare = request.code == Command.PREPARE
            if prepare and request.port not in (1, 2, 3):
                self._failure(Error.BAD_REQUEST, "PREPARE requires port 1, 2 or both")
                return self.status()
            if prepare and not self.enabled:
                self.state = State.DISABLED
                self._failure(Error.FLASH_DISABLED, "helper was started without --enable-flash")
                return self.status()
            self._invalidate_pending()
            self.verified = False
            self.completed = 0
            self.both = prepare and request.port == 3
            self.ports = ([1, 2] if request.port == 3 else [request.port]) if prepare else []
            self.port = self.ports[0] if self.ports else 0
            self.progress = 0
            self.error = self.abandoned = Error.NONE
            self.state = State.CHECKING
            self.deadline = now + PREPARE_TIMEOUT if prepare else None
            try:
                future = self.executor.submit(self.check_package)
                self.jobs.append((future, self.generation, "check", prepare))
            except Exception as exc:
                self.state = State.ERROR
                self.ports = []
                self.deadline = None
                self._failure(Error.IO, "cannot start package check: " + str(exc))
            return self.status()
        if request.code == Command.CONFIRM:
            if self.state not in (State.WAIT_RESET, State.RELEASE_RESET) or request.port != self.port or request.port not in (1, 2):
                self._failure(Error.BAD_STATE, "CONFIRM does not match the current port and state")
                return self.status()
            try:
                devices = self.enumerate_devices()
                if self.state == State.RELEASE_RESET:
                    if devices:
                        raise UpdaterError(Error.MULTIPLE_BOOTLOADERS if len(devices) > 1 else Error.BAD_STATE,
                                           "release RESET first; a USB bootloader remains present")
                    if self.abandoned:
                        self._invalidate_pending()
                        self.state = State.ERROR
                        self.error = self.abandoned
                    elif len(self.ports) > 1:
                        self.ports.pop(0)
                        self.port = self.ports[0]
                        self.state = State.WAIT_RESET
                        self.progress = 0
                        self.error = Error.NONE
                        self.deadline = now + PREPARE_TIMEOUT
                    else:
                        self._invalidate_pending()
                        self.state = State.DONE
                        self.error = Error.NONE
                    return self.status()
                if not self.enabled:
                    raise UpdaterError(Error.FLASH_DISABLED, "flashing is disabled")
                selected = require_one(devices)
                if self.package is None or not self.verified:
                    raise UpdaterError(Error.PACKAGE, "verified package is no longer available")
                self.error = Error.NONE
                self.progress = 0
                self.deadline = None
                generation = self.generation
                callback = lambda value: self.progress_events.put((generation, value))
                future = self.executor.submit(self.run_flash, self.package, selected, callback)
                self.jobs.append((future, generation, "flash", False))
                self.state = State.FLASHING
            except UpdaterError as exc:
                self._failure(exc.code, str(exc))
            except Exception as exc:
                self._failure(Error.IO, str(exc))
            if not self.flashing and self.state in (State.WAIT_RESET, State.RELEASE_RESET) and not self.abandoned:
                self.deadline = now + PREPARE_TIMEOUT
            return self.status()
        return self.status()

    def tick(self, now=None):
        now = self.clock() if now is None else now
        # Expire before applying worker results: a completed check cannot re-arm
        # an operation whose link disappeared while the worker was running.
        if self.last_input is not None and now - self.last_input > LINK_TIMEOUT:
            self.disconnect(Error.LINK_TIMEOUT)
        if self.deadline is not None and now >= self.deadline:
            self.disconnect(Error.LINK_TIMEOUT)
        while True:
            try:
                generation, progress = self.progress_events.get_nowait()
            except queue.Empty:
                break
            if generation == self.generation and self.flashing:
                self.progress = max(self.progress, max(0, min(99, int(progress))))
        remaining = []
        for future, generation, kind, prepared in self.jobs:
            if not future.done():
                remaining.append((future, generation, kind, prepared))
                continue
            if future.cancelled():
                continue
            try:
                result = future.result()
                if generation != self.generation:
                    if kind == "check":
                        result.close()
                    continue
                if kind == "check":
                    self._close_package()
                    self.package = result
                    self.verified = True
                    self.error = Error.NONE
                    self.state = State.WAIT_RESET if prepared else State.READY
                    LOG.info("package checked; target %s; installed version unknown; hardware validation pending", TARGET_VERSION)
                else:
                    if result is not True:
                        raise UpdaterError(Error.FLASH_FAILED, "programmer did not report success")
                    self.completed |= Flag.P1_DONE if self.port == 1 else Flag.P2_DONE
                    self.progress = 100
                    self.state = State.RELEASE_RESET
                    self.error = self.abandoned
                    if self.abandoned:
                        self.token = 0
                    self.deadline = None if self.abandoned else now + PREPARE_TIMEOUT
                    LOG.info("P%d programmer completed (operator label; not physical identity/read-back verification)", self.port)
            except Exception as exc:
                if generation != self.generation:
                    continue
                self._close_package()
                self.ports = []
                self.deadline = None
                self.state = State.ERROR
                self._failure(exc.code if isinstance(exc, UpdaterError) else (Error.PACKAGE if kind == "check" else Error.FLASH_FAILED), str(exc))
        self.jobs = remaining

    def close(self):
        # Callers must continue tick() until any already-running flash finishes.
        if self.flashing:
            raise RuntimeError("cannot close engine during an active flash")
        self._invalidate_pending()
        if self.owns_executor:
            self.executor.shutdown(wait=True, cancel_futures=True)
        self.tick()
        self._close_package()


class FileLock:
    def __init__(self, path):
        self.path = Path(path)
        self.fd = None

    def acquire(self):
        self.fd = os.open(str(self.path), os.O_CREAT | os.O_RDWR | os.O_CLOEXEC | os.O_NOFOLLOW, 0o600)
        try:
            details = os.fstat(self.fd)
            if not stat.S_ISREG(details.st_mode) or details.st_uid != os.geteuid() or details.st_nlink != 1:
                raise OSError("unsafe lock file")
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.ftruncate(self.fd, 0)
            os.write(self.fd, str(os.getpid()).encode("ascii"))
        except Exception:
            self.close()
            raise

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None


def uart_mode_busy(runtime_directory):
    for path in Path(runtime_directory).glob("uartmode*"):
        if path.name != "uartmode0":
            return True
    return False


def tty_holders(tty, proc_directory=Path("/proc")):
    """Best-effort preflight for already-open descriptors, which TIOCEXCL
    cannot evict. MiSTer runs this helper as root; inaccessible process entries
    may still prevent proving absence, so physical coexistence remains a test.
    """
    identity = os.stat(tty).st_rdev
    holders = []
    for process in Path(proc_directory).iterdir():
        if not process.name.isdigit() or int(process.name) == os.getpid():
            continue
        try:
            descriptors = list((process / "fd").iterdir())
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        for descriptor in descriptors:
            try:
                details = descriptor.stat()
                if stat.S_ISCHR(details.st_mode) and details.st_rdev == identity:
                    holders.append(process.name)
                    break
            except OSError:
                continue
    return holders


class TTYLease:
    def __init__(self, tty, lock_path, runtime_directory):
        self.tty = str(tty)
        self.lock = FileLock(lock_path)
        self.runtime_directory = Path(runtime_directory)
        self.fd = None
        self.original = None
        self.exclusive = False

    def acquire(self):
        # Lock and TIOCEXCL precede every termios modification. We never stop
        # getty/MIDI/PPP or replace global uartmode configuration.
        self.lock.acquire()
        try:
            if uart_mode_busy(self.runtime_directory):
                raise OSError("UART mode is busy; set this core's UART mode to None")
            if tty_holders(self.tty):
                raise OSError("another process already has the UART open")
            self.fd = os.open(self.tty, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK | os.O_CLOEXEC)
            fcntl.ioctl(self.fd, termios.TIOCEXCL)
            self.exclusive = True
            if tty_holders(self.tty):
                raise OSError("another process acquired the UART concurrently")
            if uart_mode_busy(self.runtime_directory):
                raise OSError("UART mode changed while acquiring the port")
            self.original = termios.tcgetattr(self.fd)
            settings = termios.tcgetattr(self.fd)
            settings[0] = settings[1] = settings[3] = 0
            settings[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
            settings[4] = settings[5] = termios.B115200
            settings[6][termios.VMIN] = 0
            settings[6][termios.VTIME] = 0
            termios.tcsetattr(self.fd, termios.TCSANOW, settings)
            termios.tcflush(self.fd, termios.TCIOFLUSH)
        except Exception:
            self.close()
            raise

    def close(self, restore=False):
        if self.fd is not None:
            try:
                if restore and self.original is not None and not uart_mode_busy(self.runtime_directory):
                    termios.tcsetattr(self.fd, termios.TCSANOW, self.original)
                if self.exclusive:
                    fcntl.ioctl(self.fd, termios.TIOCNXCL)
            except (OSError, termios.error):
                pass
            finally:
                os.close(self.fd)
                self.fd = None
                self.exclusive = False
        self.lock.close()


class Service:
    def __init__(self, engine, tty="/dev/ttyS1", core_file="/tmp/CORENAME",
                 runtime_directory="/tmp", tty_lock=UART_LOCK):
        self.engine = engine
        self.tty = tty
        self.core_file = Path(core_file)
        self.runtime_directory = runtime_directory
        self.tty_lock = tty_lock

    def core_identity(self):
        try:
            identity = self.core_file.read_text().rstrip("\r\n")
            return identity if identity in SUPPORTED_CORE_NAMES else None
        except (OSError, UnicodeError):
            return None

    def core_active(self):
        return self.core_identity() is not None

    def run(self, stop_event):
        lease = None
        decoder = FrameDecoder()
        output = b""
        next_status = None
        last_status = None
        last_attempt = 0.0
        last_warning = None
        stopping = False
        eligible_since = None
        eligible_core = None
        leased_core = None
        try:
            while not stop_event.is_set() or self.engine.flashing:
                now = time.monotonic()
                if stop_event.is_set() and not stopping:
                    stopping = True
                    self.engine.disconnect(Error.CANCELLED)
                    LOG.warning("shutdown requested; allowing active programmer to finish")
                identity = self.core_identity()
                active = identity is not None
                busy = uart_mode_busy(self.runtime_directory) if active else False
                if not active or busy or identity != eligible_core:
                    eligible_since = None
                if active and not busy and eligible_since is None:
                    eligible_since = now
                eligible_core = identity
                if lease is not None and (identity != leased_core or busy):
                    self.engine.disconnect(Error.CORE_CHANGED if identity != leased_core else Error.IO)
                    lease.close()
                    lease = None
                    leased_core = None
                    output = b""
                    next_status = last_status = None
                    decoder = FrameDecoder()
                    LOG.info("released UART; core changed or another UART mode was selected")
                if (active and not busy and lease is None and not stopping
                        and eligible_since is not None and now - eligible_since >= 0.5
                        and now - last_attempt >= 0.25):
                    last_attempt = now
                    candidate = TTYLease(self.tty, self.tty_lock, self.runtime_directory)
                    try:
                        candidate.acquire()
                        if self.core_identity() != identity or uart_mode_busy(self.runtime_directory):
                            candidate.close()
                        else:
                            lease = candidate
                            leased_core = identity
                            LOG.info("UART acquired for %s; flash enabled=%s", leased_core, self.engine.enabled)
                            last_warning = None
                    except OSError as exc:
                        candidate.close()
                        if str(exc) != last_warning:
                            LOG.warning("UART unavailable: %s", exc)
                            last_warning = str(exc)
                elif active and busy and last_warning != "busy":
                    LOG.warning("UART mode is not None; helper will not claim the port or stop its owner")
                    last_warning = "busy"
                self.engine.tick(now)
                if lease is None:
                    time.sleep(0.05)
                    continue
                try:
                    readable, writable, _ = select.select([lease.fd], [lease.fd] if output else [], [], 0.05)
                    if self.core_identity() != leased_core:
                        raise UpdaterError(Error.CORE_CHANGED, "core identity changed during UART wait")
                    if uart_mode_busy(self.runtime_directory):
                        raise UpdaterError(Error.IO, "UART mode changed during UART wait")
                    if readable:
                        data = os.read(lease.fd, 4096)
                        if not data:
                            raise OSError("UART disconnected")
                        for request in decoder.feed(data, time.monotonic()):
                            # A new supported core still needs a fresh session;
                            # a stale buffered CONFIRM must never cross cores.
                            if self.core_identity() != leased_core:
                                raise UpdaterError(Error.CORE_CHANGED, "core changed before request handling")
                            response = self.engine.handle(request)
                            if response is not None:
                                next_status = response.encode()
                    status = self.engine.status().encode()
                    if self.engine.token and status != last_status:
                        next_status = status
                    last_status = status
                    if writable and output:
                        output = output[os.write(lease.fd, output):]
                    if not output and next_status is not None:
                        output, next_status = next_status, None
                except (OSError, ValueError, UpdaterError) as exc:
                    self.engine.disconnect(exc.code if isinstance(exc, UpdaterError) else Error.IO)
                    LOG.warning("UART I/O failed: %s", exc)
                    lease.close()
                    lease = None
                    leased_core = None
                    output = b""
                    next_status = last_status = None
                    decoder = FrameDecoder()
                    eligible_since = None
        finally:
            if lease is not None:
                lease.close(restore=self.core_identity() == leased_core)


def configure_logging(filename):
    LOG.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    LOG.addHandler(handler)
    if filename:
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.handlers.RotatingFileHandler(path, maxBytes=1024 * 1024, backupCount=2)
        handler.setFormatter(formatter)
        LOG.addHandler(handler)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--serve", action="store_true", help="watch CORENAME and serve the core only while it is active")
    mode.add_argument("--check-package", action="store_true", help="validate package without opening USB or executing the programmer")
    parser.add_argument("--package-dir", required=True, type=Path)
    parser.add_argument("--download", action="store_true", help="fetch missing package files by HTTPS; pinned hashes remain mandatory")
    parser.add_argument("--enable-flash", action="store_true", help="explicit engineering gate for real flashing; disabled by default")
    parser.add_argument("--tty", default="/dev/ttyS1")
    parser.add_argument("--core-name-file", default="/tmp/CORENAME")
    parser.add_argument("--runtime-dir", default="/tmp")
    parser.add_argument("--lock-file", default=PROCESS_LOCK)
    parser.add_argument("--tty-lock-file", default=UART_LOCK)
    parser.add_argument("--log")
    args = parser.parse_args(argv)
    configure_logging(args.log)
    package_store = PackageStore(args.package_dir, args.download)
    if args.check_package:
        try:
            package = package_store.check()
            package.close()
            print(json.dumps({"target": TARGET_VERSION, "package_verified": True,
                              "installed_version": None, "hardware_validated": False,
                              "programmer_executed": False}))
            return 0
        except UpdaterError as exc:
            LOG.error("package validation failed: %s", exc)
            return 1
    if args.enable_flash and (platform.system() != "Linux" or not platform.machine().lower().startswith("arm") or not Path("/media/fat").is_dir()):
        LOG.error("--enable-flash requires an ARM Linux MiSTer; use --check-package on this machine")
        return 2
    process_lock = FileLock(args.lock_file)
    try:
        process_lock.acquire()
    except OSError as exc:
        LOG.error("another helper may already be running: %s", exc)
        return 2
    stop_event = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda signum, frame: stop_event.set())
    engine = Engine(package_store.check, enumerate_bootloaders,
                    FlashRunner(enumerate_bootloaders), args.enable_flash)
    try:
        LOG.info("watcher started; target %s; installed version unknown; hardware validation pending", TARGET_VERSION)
        Service(engine, args.tty, args.core_name_file, args.runtime_dir, args.tty_lock_file).run(stop_event)
        return 0
    finally:
        engine.close()
        process_lock.close()


if __name__ == "__main__":
    raise SystemExit(main())
