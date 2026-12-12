# Audio Lab 0.3.1 — Experimental — 2026-12-12

ARM source: e169935dd034fdc54a5be0c812fc2665356866fe
Source PR: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/pull/3
Candidate CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48958574591 (host and ARM success)
Original FPGA CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48508152390

The FPGA RBF remains byte-identical to 0.3.0 and the qualified 0.2.0 build; the two FPGA source trees match the original qualification. Its dated filename is updated to 20261212 to follow the distribution convention. Worst setup 0.002 ns, hold 0.078 ns, recovery 3.049 ns, removal 0.473 ns, minimum pulse width 0.769 ns; four corners pass. RBF SHA-256 847b552e300a525033d2dbed98c74c60627407005ce2c332fb2cd0e312217245. ARM SHA-256 3f8d3535679a1c5fc13a19371f043c021c47ea998d484f936a2955a77012f71d.
Main SD ZIP SHA-256 2503b8199927fc5ef712c4b90fa5de1b310fe4338ff6127887a6b4330fc9c5d5.
Existing Extras ZIP SHA-256 a27e0ecee8b54d4fda175e17869c7039d9bcf27d29a9a22ad549a6a9f8e26caa (unchanged).

## Changes
- MOD PCM queue target grows from 2,048 to 6,144 frames (~46 to 139 ms). Pause/seek can incur ~93 ms additional latency. Avoid duration scanning and SoundFont preset parsing while PCM playback is active; redraw every two video fields.
- Restyled five-band EQ, true stereo digital peak meters, peak hold and clip warning; not a frequency spectrum. MOD decode and ring health diagnostics (DECODE/MAX, BUF/RESYNC).
- Bit-exact NEON signed 16-bit downmix and ARMv7 SMLABB linear interpolation for 8-bit tracker samples, with scalar reference implementations. No FPGA, DSP, interpolation precision, sample rate or gain changes.
- Preserve SID Multi-Engine, MIDI, MT32-Pi, Demo Info, launchers, original examples, SoundFont and standalone MT32 ARM Test. No user configuration, third-party music or commercial ROMs distributed.

## Qualification
Six local CTest tests passed. Host and ARM CI passed; 424,064 downmix values and 4,325,376 interpolation cases passed on QEMU Cortex-A9, with 36 full scalar/optimized PCM comparisons byte-identical. The 80 ms simulated HPS process stall regression passed. The ARM EABI5 hard-float static ELF is from the exact source pin. The complete SD package includes corresponding sources, pinned licenses and original passing timing reports.

No hardware verification or measured real Cortex-A9 performance improvement yet. QEMU results do not prove physical stutter is fixed. Keep this release experimental. Benchmark guides included in the package; compare identical modules, fingerprints, p99 decode times and BUF/RESYNC on physical MiSTer.

## Install
Run Update All with LLAPI enabled, then Scripts > Audio Lab (or open the dated core in Enhanced SNAC+LLAPI > Utilities). For manual installation, extract the main package and unchanged extras at SD root, retaining existing edited demos and banks. Keep only the dated RBF listed in core.path. Do not copy private ROMs. The previous 0.3.0 ZIP and release record remain in repository history and the develop release archive.

