# BlisSTer Updater link, version 1

Experimental core plus ARM helper. The FPGA never drives the BlisSTer flash
transport. USB flashing remains on Linux. No flash is triggered by core load,
HELLO, a status poll, malformed input, a duplicate command or link recovery.

## Transport

Internal FPGA/HPS UART, 115200 baud, 8N1, no flow control. Core system clock
50 MHz. The helper owns `/dev/ttyS1` only while `/tmp/CORENAME` is exactly
`BlisSTerUpdater`; the core uses UART mode None. Initial installation starts a
watcher; this is not a standalone RBF-only package. The link needs hardware
validation with the official Main. It must not replace the global `uartmode`.

Fixed 16-byte frames, little-endian integers:

| Byte | Meaning |
| --- | --- |
| 0, 1 | `0x42 0x55` (BU) |
| 2 | Protocol version, 1 |
| 3 | Type: 1 HELLO, 2 COMMAND, 3 STATUS |
| 4, 5 | Request sequence / last handled request sequence |
| 6 | Command in COMMAND; state in STATUS; zero in HELLO |
| 7 | Requested port (1, 2, 3=both) / current prompted port |
| 8 | Zero in requests / progress 0..100 |
| 9 | Zero in requests / flags in STATUS |
| 10 | Zero in requests / error in STATUS |
| 11 | Reserved, must be zero |
| 12, 13 | Session token from helper; zero in HELLO |
| 14, 15 | CRC16-CCITT-FALSE of bytes 0..13, init FFFF, poly 1021 |

Discard bad CRC/version/type/reserved/request-only fields. A frame gap over
100 ms discards a partial frame. A valid HELLO establishes a fresh nonzero
session token and clears any unconfirmed operation; ignore HELLO while flashing.
The FPGA sends HELLO once per second until a valid STATUS arrives, then polls
once per second. It sends a new HELLO after 3 seconds without valid status.
The helper disarms unconfirmed operations after 3 seconds without valid input.
Disarming CHECKING or WAIT_RESET invalidates the session token and requires a
fresh HELLO. A valid packet from an old session cannot prepare a new operation.
Flashing already in progress is allowed to finish if the UI disappears. A lost
link must never start the next port. The helper exposes the outcome on reconnect.

Commands: 0 POLL; 1 CHECK; 2 PREPARE; 3 CONFIRM; 4 CANCEL.
All commands echo the current session token. POLL doesn't advance the request
sequence and may repeat. Other requests increase the 16-bit sequence. Repeated
or old sequences do not execute again (including after a completed operation).
The core must wait for acknowledgment of a non-POLL request before sending the
next. Initial sequence after HELLO is zero; first action is sequence 1.

States: 0 IDLE; 1 CHECKING; 2 READY (checks passed); 3 WAIT_RESET;
4 FLASHING; 5 RELEASE_RESET; 6 DONE; 7 ERROR; 8 DISABLED.

Flags: bit 0 package verified; bit 1 flash explicitly enabled in helper;
bit 2 experimental firmware (hardware validation pending); bit 3 both-port
operation; bit 4 port 1 operation completed; bit 5 port 2 operation completed.
Remaining flag bits are zero. Completed means the flasher reported success,
not an independent read-back comparison and not verified physical-port identity.

Errors: 0 NONE; 1 BAD_REQUEST; 2 BAD_SESSION; 3 BAD_STATE; 4 PACKAGE;
5 NO_BOOTLOADER; 6 MULTIPLE_BOOTLOADERS; 7 FLASH_FAILED; 8 LINK_TIMEOUT;
9 FLASH_DISABLED; 10 IO; 11 CANCELLED; 12 CORE_CHANGED.

## User flow

CHECK verifies the pinned firmware and flasher and never executes the flasher.
PREPARE (port 1, 2 or both) verifies the package then waits in WAIT_RESET for
the first selected port. CONFIRM in WAIT_RESET requires the same current port
and exactly one matching USB bootloader; only then may a flash start.
After a successful flash enter RELEASE_RESET. A new CONFIRM (same port) after
the operator releases RESET is required, and no bootloader may remain present.
For both ports it then enters WAIT_RESET for P2; otherwise enter DONE.
The second port always needs its own fresh CONFIRM. CANCEL disarms any waiting
operation, but is rejected during FLASHING. A preparation expires after 60s
without an explicit action, regardless of polls. User input must be edge based.

P1/P2 are operator labels. The existing programmer cannot identify which
physical RESET was pressed. Show this limitation. Do not display an installed
firmware version: it is unknown. Show target 3.0.034.1 and hardware test pending.

## Initial release

The default helper permits CHECK and navigation only. Real flashing requires
an explicit `--enable-flash` launch on MiSTer; this is an engineering prototype
gate, not a claim that the target firmware has been validated. Unit/integration
tests use fake package runners and fake USB enumeration, never real hardware.
UI labels and help are English, matching the existing updater.
