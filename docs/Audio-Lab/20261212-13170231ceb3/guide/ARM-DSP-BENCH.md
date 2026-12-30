# Audio Lab ARM DSP / offline MOD benchmark — 2026-12-12

Base: NEON candidate 7853876; its complete Linux and Cortex-A9 QEMU CI passed
(run 48957452874, including 36 PCM comparisons and 80 ms HPS stall). The previous
performance/NEON changes and FPGA image are retained.

## 8-bit linear interpolation

The original libxmp arithmetic is a*256 + floor((b-a)*256*floor(frac/2)/32768).
For 16-bit phase and signed 8-bit samples the result equals
floor((a*32768 + (b-a)*floor(frac/2))/128). Both the delta and the phase weight
fit signed 16-bit registers, and the sum fits signed 32-bit. ARMv7 DSP uses
SMLABB (signed low-halfword multiply-accumulate), with arithmetic right shift.
No fractional bits are discarded beyond the original formula. On other
architectures use the same algebra in C. The original implementation is
selectable with -DAUDIOLAB_XMP_ARM_DSP=OFF. The 16-bit, nearest-neighbour and
spline interpolators are unchanged.

Local Mac validation: 6/6 CTest, 4,325,376 independent interpolation comparisons
(all sample pairs with 17 phases; all 65,536 phases for 49 boundary pairs),
36 complete scalar vs optimized PCM comparisons. On this Mac the compact
formula/NEON build was not demonstrably faster in one offline run: mean
6.52 us vs 6.25 us scalar. This is not a Cortex-A9 result and cannot qualify
the speed of SMLABB. Actual performance must be measured on target before
promoting the new candidate; correctness alone is insufficient.

## Run an offline A/B benchmark on MiSTer

The ARM CI artifact includes mod-bench-scalar, mod-bench-optimized, an original
Photon Drift.mod fixture, and source identity. The benchmark opens a module,
decodes 512-frame blocks with libxmp and measures only xmp_play_buffer, not file
writes, hashing, UI or FPGA. It loops short modules, reports a PCM FNV-1a
fingerprint, mean, median, p99, max, and blocks over 11.61 ms. Run separately
from any active game/core playback in a writable private folder on the SD card;
do not overwrite the installed player. Use the same file and parameters,
alternate execution order, and repeat five times:
    chmod +x mod-bench-scalar mod-bench-optimized
    ./mod-bench-scalar "Photon Drift.mod" 60 1
    ./mod-bench-optimized "Photon Drift.mod" 60 1

Also test the actual stuttering MODs, including high channel counts. Same
fingerprint and frames are required; compare median of five p99s and counts of
over-budget blocks. Do not equate an offline gain with end-to-end playback
improvement. Use actual playback diagnostics BUF/RESYNC/DECODE/MAX to
correlate with the ring and video load. Both binaries are ARMv7 static. The
QEMU benchmark smoke tests check signatures, not hardware timings. This
candidate does not modify FPGA RTL, DDR/Hybrid arbitration or Update All.

## Hardware investigations

If BUF remains healthy and RESYNC does not rise while MOD playback audibly
stutters, prioritize physical FIFO starvation and DDR arbitration under
different video modes. Preserve the existing RBF until measurements justify
a new one. Do not add post-EQ spectrum processing to the audio hot path
before real-time behaviour is established.

