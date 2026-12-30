# Memory Lab 0.9 RC1 — Dual RAM

Experimental test core for MiSTer DE10-Nano, build 2026-12-12.
Source: 36ebe793a646d7af3b6bc97715282748abb40043
CI: https://github.com/MiSTer-LLAPI/MemoryLab_MiSTer/actions/runs/48967494675
Fitter seed 8, physical pin configuration dual.
Simulation, fitting, four-corner STA and independent pin audit PASS.
Hardware testing remains pending. Not a stability or compatibility certification.

Dual RAM: HDMI. Do not load with an analog I/O board or A/V module occupying the shared GPIO.
Power off the MiSTer before changing any module or board. Confirm the
physical configuration and capacity before manually starting a test.
Never hot-plug SDRAM or I/O hardware. The test does not auto-start.

The original 0.8 entries are preserved. No Universal, Auto Start,
0.9.1 Advanced prototype or experimental sequencer patch is included.
The Single seed 9 source differs from the RC1 release commit only in
qualification/test tooling and documentation, not synthesizable RTL.
Known limitation: the original sequencer may ignore Stop at a Compare
phase boundary; stop again or exit the core before changing hardware.

Corresponding source snapshots, GPL license texts and original build
reports are included. RTL/framework commits and build identity are
recorded in the evidence directory.
