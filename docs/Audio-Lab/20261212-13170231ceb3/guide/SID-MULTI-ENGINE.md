# Audio Lab — SID Multi-Engine (experimental)
2026-12-11. Candidate based on the verified Demo Info branch. The published 0.2.0 has not been modified.

## Engine profiles
- reSIDfp HQ: cycle-based 6581/8580 emulation, resampling. Default.
- reSIDfp Fast: same SID emulation with interpolation, lower resampling cost.
- SIDLite: lighter cRSID-derived engine included in libsidplayfp.
- Pinned libsidplayfp 3.2.0 (released 2026-12-06) and libresidfp 1.3.0. Original source archives and hashes under native/vendor/sid, with a small immediate-mute fix. Not three independent engines: two engines and three selectable profiles.

## Player
Put .sid files (PSID/RSID version 1–4, 1–3 SID chips) in games/AudioLab/SID/ or other music folders. C64 routines are executed by the cycle-based ARM emulator. Single SID is centered, multi-SID uses the library mixer. 44.1 kHz stereo PCM goes to the existing common FPGA audio EQ/peak path. No MT32-Pi, SoundFont or new FPGA resource is needed for SID synthesis.
Select Engine / Chip / Clock / Subtune with Up/Down, adjust with Left/Right. E/H/C/T cycle those settings; the tune restarts at the beginning of the selected subtune when changing a setting. Engine/chip/clock preferences persist. Select a voice with Up/Down or mouse, X/Y mute/solo; unmute may retrigger its envelope. Registers FREQ/PW/CTRL and gate are last programmed values, not per-voice audio measurements. Output peaks use the real audio meters. F7 Demo Info works with .sid sidecars.
The ARM indicator is time to render the last 512-frame block (11.61 ms budget), not CPU percentage or a proof of real-time performance. Do not silently switch engines. If playback fails, pause and report an error.
Copy an optional HVSC Songlengths.md5 into games/AudioLab/SID-Data/ and restart the player. A matching MD5 and subtune provide a measured database duration. Forced PAL/NTSC ignores that duration because tempo may change. Missing/unknown duration means continuous playback until manual next/stop. Arbitrary seeking is not implemented; stop/restart and subtunes are available.

## Optional ROMs
PSID works without external ROMs. RSID compatibility varies; some tunes require a real KERNAL, and BASIC tunes require KERNAL and BASIC. Put your own compatible images into games/AudioLab/SID-ROMs/:
- kernal.rom (8192 bytes), basic.rom (8192 bytes), chargen.rom (4096 bytes).
No commercial ROMs or third-party music included. RSID and real-world HVSC corpus validation pending. PSID v5, 4+ SID and OPL/MUS formats are not enabled in this candidate.

## Build and verification
```sh
bash tools/build_sid_libraries.sh host
cmake -S native/player -B build/host -DBUILD_TESTING=ON -DSID_PREFIX="$PWD/build/sid-deps/host/prefix" -DCMAKE_BUILD_TYPE=Release
cmake --build build/host
ctest --test-dir build/host --output-on-failure
```
The dedicated GitHub Actions workflow builds the static Cortex-A9 program and runs host and emulated ARM tests. FPGA RTL is unchanged; do not rebuild the RBF merely for these ARM changes. Existing builds without SID_PREFIX keep MOD/MIDI and do not list .sid files.
Mac tests: original PSID, different subtunes, all 3 profiles, 1/2/3 SID transport, database lengths, invalid files, register reads, pause, restart, sustained voice mute/unmute and reference tone isolation. Existing MOD/MIDI and Demo Info tests pass. No physical MiSTer test or validated real-time performance yet; do not publish to Update All until candidate artifacts and hardware behavior are checked. Use authorized original screenshots and HVSC metadata for personal collection; no third-party music or art committed.

## Future
Real SID corpus, CPU/underrun tests on the physical Cortex-A9, STIL metadata and measured per-engine performance. A future FPGA SID engine could be investigated separately after measuring available logic, DSP and RAM; it is not implemented here. Preserve the existing published Audio Lab.
