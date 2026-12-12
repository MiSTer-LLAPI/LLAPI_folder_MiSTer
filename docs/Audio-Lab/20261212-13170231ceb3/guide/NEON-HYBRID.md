# Audio Lab ARM NEON and Hybrid audit — 2026-12-12

Base: performance candidate 667cd9b, itself based on Audio Lab 0.3.0.
The existing Audio Lab already has a fully integrated Hybrid host: native/core/files.qip
includes native/hybrid/rtl/hybrid.qip, native/core/AudioLab.sv instantiates hybrid_host,
and the ARM executable directly compiles native/hybrid/hps/*.c. The public upstream
pin documented in README is ItsDanik/Hybrid_MiSTer 96756c8864f8b670f0e66c476a855111b4f482d0.
On this date, public upstream HEAD was 17d254d429f2ed947690ad1e5edcf6b8a3055a8a
(15 commits ahead; the GitHub compare listed documentation, launcher, template and
tool changes, no hps/ or rtl/ runtime changes). No duplicate Hybrid integration,
game launcher dependency or blind upstream replacement is necessary.
Reference: https://github.com/ItsDanik/Hybrid_MiSTer/compare/96756c8864f8b670f0e66c476a855111b4f482d0...17d254d429f2ed947690ad1e5edcf6b8a3055a8a

## First CPU optimisation
The toolchain already selects Cortex-A9 with NEON hard-float. This patch explicitly
uses ARM NEON SIMD intrinsics in the libxmp signed 16-bit downmix path for ordinary
RAM buffers (arithmetic shift, saturating narrowing, 8 samples per iteration).
It retains the existing scalar path for other formats and allows scalar-only
reference builds with -DAUDIOLAB_XMP_NEON=OFF. There is no change in sampling rate,
volume, interpolation, sample looping, tracker timing, DSP/EQ, RBF or RTL. No
vector loads/stores are applied to the O_SYNC /dev/mem mapping; its memory
attributes/order must be established before changing MMIO transfers. NEON
instructions are compiler-generated assembly, not handwritten assembly.

## Qualification
Host test: 424064 signed PCM inputs, 32 shift counts, vector alignment, clipping,
tails and guard sentinels. An independent floor-division reference is used.
The full decoder is tested with scalar-only and NEON builds: 3 channel counts
(4/8/16) × 4 amp settings × 3 interpolation modes = 36 comparisons, four seconds
of original test MOD PCM each. Compare complete PCM byte-for-byte, not only peaks.
CI repeats the test under emulated Cortex-A9 and checks ARM disassembly for
vqmovn.s32 in the actual player. CI also repeats the existing 80 ms HPS stall
test and MOD/MIDI/SID smoke tests. QEMU verifies correctness, not real-board speed.

## Next stages, requiring profiling
1. Measure decode wall time (DECODE/MAX), ring margin (BUF) and HPS resync count
on physical MiSTer with the same MOD on scalar and NEON builds. Use a longer
corpus, include high-channel-count MODs, CRT and HDMI. Do not equate faster
downmix with a demonstrated whole-player performance gain.
2. Profile libxmp linear interpolation and mixing. Irregular sample positions
are not a simple NEON gather on Cortex-A9. Only optimise loops with measured
benefit and byte-exact PCM regression tests. Use compiler-generated ARM DSP or
explicit assembly only if disassembly and board measurements justify it.
3. FPGA: if ring margin is healthy while playback still stutters, instrument
the physical audio FIFO and DDR arbitration under video load. The present RBF
has narrow setup timing margin; any changed RTL needs full Quartus/TimeQuest
qualification. A real common-mix spectrum belongs after EQ; it must not increase
the audio thread's workload.
4. Keep Munt integration and SID HQ/Fast/Lite on the roadmap; profile them
separately. Do not publish this candidate before checking the complete CI and
recording the limits of physical testing.

