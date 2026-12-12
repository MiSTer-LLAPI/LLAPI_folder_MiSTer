# Audio Lab 0.4.0 — Demoscene Studio — Experimental

Date: 2026-12-12

ARM source: 13170231ceb39016d43a97b92057bdafe85ade9c
ARM and host CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48967950780
FPGA source: 1a33d2a9104db5613d844bae8d01aff377505bc1
FPGA CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48962143370

ARM SHA-256: 379782c3086a464bcd0e357edd737f02ceff1f71b5989f60410088908d1a61ad
RBF SHA-256: 3cb9570258f5b843cf23cf2b297a68860463c475f53d29a67a59d2e49649f216
SD ZIP SHA-256: ac802f2bc840e7cc6d09047555f08aaa6bf679d5752687adec5c418ff8a3567a

## New features
- F8 Visualizer: real 32-band stereo FFT, left/right PCM scopes, RMS, phase correlation, peak hold. X selects Performance/Balanced/Demoscene, Y selects Copper/LED/Hi-Fi. Settings persist.
- Audio-first protection: no FFT in the audio producer; non-blocking optional capture, adaptive analysis suspension on ring pressure/resync. Input remains responsive.
- Tracker displays nine pattern rows, selected channel bank (up to 16 channels), real instrument names and decode diagnostics.
- Version 0.4.0 EXPERIMENTAL appears on all seven native pages and in --version. F12 identifies the independent FPGA firmware revision 0.2.1.
- Retains the 0.3.1 ARM ASM/NEON optimizations, MOD buffering, styled EQ, SID engines, MIDI/MT32-Pi, Demo Info, examples, SoundFont, and standalone MT-32 diagnostic.

## Qualification
Both ARM/host jobs passed, including 7/7 CTest, 24 stereo FFT cases on emulated Cortex-A9, 36 byte-identical scalar/optimized MOD comparisons, all seven version headers, and 176400 stereo frames identical with the Demoscene visualizer active, with/without an injected 80 ms HPS stall. The actual simulated screen captures contain live FFT bars and both PCM scope traces.

RBF reused from the separately compiled 0.3.2 candidate, whose exact FPGA source trees match the 0.4.0 candidate. Four TimeQuest corners and all five timing categories accepted, zero TNS. Worst slack (ns): setup +0.132, hold +0.075, recovery +2.750, removal +0.433, minimum pulse width +0.769. This is a new RBF compared with the previously distributed 0.3.1. The source change was F12 firmware identification, not the audio DSP.

Physical playback, CRT/HDMI appearance and actual processing headroom are not verified. FFT/scopes measure ARM PCM before FPGA EQ/mixing, not the common output including FPGA MIDI or MT32-Pi. Real hardware output peak meters remain available for those sources. No fabricated frequency bars. No per-voice tracker waveform capture yet.

## Installation
Run Update All with LLAPI enabled, then open Scripts > Audio Lab or Enhanced SNAC+LLAPI > Utilities > Audio_Lab_20261212.rbf. Restart the application/core so the new ARM executable and RBF are loaded. The package and previous release history remain available for rollback. Starter music and banks retain overwrite=false; personal configuration is not included.

