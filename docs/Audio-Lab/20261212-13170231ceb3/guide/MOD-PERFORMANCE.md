# Audio Lab performance candidate — 12 December 2026

Base: Audio Lab 0.3.0 Experimental (main 98ba79a). Reported symptom: MOD playback stutters heavily on MiSTer.

## Changes and rationale

- The PCM producer still uses 512 frames at 44.1 kHz (11.61 ms), with the original libxmp decoder, interpolation, sample format, EQ and FPGA bitstream unchanged. The MOD queue target is raised from 2,048 to 6,144 frames (46.4 to 139.3 ms); MIDI and test tones retain 2,048 frames. Pause, seek, mute and track change can therefore take approximately 93 ms longer to reach the output; queued frames are not flushed by these controls.
- While MOD or SID playback is active, library duration probes (potentially expensive complete-file parses) are deferred and SoundFont preset parsing is deferred unless the Fonts page is explicitly opened. UI presentation occurs at most every second field, about 30 fps at 60 fields/s. Input still polls each field and the audio clock is unchanged. Debounced settings saves remain enabled.
- Tracker and EQ show the observed HPS ring margin immediately before the most recent block write, and the number of resynchronisations during this Audio Lab session. A resync is counted when the write pointer falls behind or outside the safe ring; it is not the number of missed samples or the FPGA FIFO underrun count. Startup may contribute; compare the increase during steady playback. Tracker also reports the last and maximum MOD decode wall times for the current song, in ms, against the 11.61 ms budget.
- Equalizer: brushed-chrome faders, segmented signed-gain ladders, central 0 dB line, two real post-EQ digital peak meters in dBFS with peak hold and clip indication. These are digital peaks, not a frequency spectrum; no simulated frequency bars. DSP unchanged.

## Qualification

Host tests assert the correct MOD vs MIDI/test lead, MOD transport and existing PCM/guide behaviour. The full CI also builds the pinned SID engines, captures MOD/MIDI and SID through fakecore, runs an 80 ms injected HPS-process stall and compares 4 seconds of stereo output sample for sample, captures the EQ page and builds the ARMv7 binary. The synthetic timing test cannot reproduce real FPGA DDR arbitration, FIFO pressure, actual ARM scheduling or CRT/HDMI output.

## Physical test

Start an original MOD such as Photon Drift, then a known stuttering MOD, with EQ bypassed. Play for 60 s without changing track. Record BUF, RESYNC at 5 s and 60 s, DECODE and MAX. Repeat with EQ on, switch between tracker, library, EQ and Demo Info, and compare CRT/HDMI. If RESYNC rises, investigate ARM scheduling and shared-memory writes. If cuts persist with stable RESYNC and healthy decode times, inspect FPGA FIFO/DDR and the output path before changing the decoder. Test pause/seek/track change latency, then MOD/MIDI/SID transitions.

This candidate must remain separate from the public 0.3.0 package until the test results are evaluated. Physical validation remains pending.

