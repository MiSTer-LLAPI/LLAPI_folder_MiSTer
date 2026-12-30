# Memory Lab 0.9 RC1 — Single RAM

Experimental test core for MiSTer DE10-Nano, build 2026-12-12.
Source: 540b8bc1c3e69511556253c414327b640bfcfde1
CI: https://github.com/MiSTer-LLAPI/MemoryLab_MiSTer/actions/runs/48983135429
Fitter seed 9, physical pin configuration vga.
Simulation, fitting, four-corner STA and independent pin audit PASS.
Hardware testing remains pending. Not a stability or compatibility certification.

Single RAM: VGA + HDMI. Do not load with SDRAM2 fitted pending physical qualification of that configuration.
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
