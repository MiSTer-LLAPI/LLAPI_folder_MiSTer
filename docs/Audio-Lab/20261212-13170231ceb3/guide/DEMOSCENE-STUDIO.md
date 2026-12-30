# Audio Lab 0.4.0 Demoscene Studio — initial Visualizer and tracker candidate

Base is the 0.3.2 version-identity candidate 1a33d2a, whose ARM and FPGA CI jobs
completed successfully. This development branch does not publish or install
anything. The 0.3.1 Update All release stays intact.

## F8 Visualizer
- 32 real frequency groups derived from a 2,048-frame Hann-window stereo FFT
  at 44,100 Hz. The bins cover approximately 22 Hz–20 kHz; the groups have
  geometric boundaries constrained to at least one real FFT bin. Each bar
  represents the strongest normalized peak bin of either channel (not power
  integrated across the band, nor a calibrated analog SPL reading). Separate
  L/R FFTs preserve anti-phase signals. Two real 256-sample stereo scopes,
  per-channel RMS dBFS, valid phase correlation, peak hold. FPGA post-EQ
  digital output peak meters are separate from ARM pre-EQ spectrum.
- No new FFT work in the audio thread. Capture uses an opt-in 8 KiB ring and
  pthread_mutex_trylock; audio producer skips capture if contended and starts a
  fresh contiguous window after a gap. UI snapshots with epoch validation;
  pause, source change, seek and mute reset the epoch. MIDI/MT32-Pi common mix
  is not captured; explicitly report unavailable, retain real hardware peaks.
- X: Performance/Balanced/Demoscene (5/10/15 analysis updates per second,
  about 15/20/30 video redraws/s). Y: Copper/LED/Hi-Fi. Saved independently.
  Input remains per field. Ring margin and resync guard temporarily suspends
  analysis if the margin falls below 512 frames or resync count changes;
  this is a conservative software guard, not a guarantee of no underruns.
  Capture runs only on Visualizer page and while active ARM PCM is produced.
  FFT results expire after 0.5 s without new samples. Spectrum is producer-side,
  before queued audio; may lead what is heard by the existing queue margin.
- F1–F5 and F7 retained; F8 is Visual. Tab/Select cycles all seven pages;
  version stays in the common header and footer.

## Tracker
Nine real pattern rows with highlighted active row; bank follows selected
channel in groups of four, up to 16 displayed channels. Show selected real
instrument name and number from libxmp. Existing mute/solo and transport
remain. Channel activity is libxmp volume, not isolated waveforms. Per-voice
oscilloscope and wider formats still require separate implementation.

## Validation
Host unit tests use silence, tones from six FFT bins in four stereo modes,
RMS/peak, polarity, exact scope samples, capture continuity and epoch resets.
Backend test captures actual decoded MOD PCM. CI tests actual ARM/QEMU FFT,
existing full scalar/ASM/NEON comparison, real screen pixels for both scopes
and spectrum, all seven version headers, and sample-for-sample comparison
across the forced 80 ms HPS stall with Visualizer active. No actual board
timing has been measured. Post-mix FFT capture and physical FPGA FIFO
diagnostics are still pending; the 0.4.0 candidate does not change FPGA RTL.

