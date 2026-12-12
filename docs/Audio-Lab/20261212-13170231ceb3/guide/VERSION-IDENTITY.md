# Audio Lab version identity — 2026-12-12

The previous UI footer used fixed "SID EXPERIMENTAL" or "0.2 EXPERIMENTAL"
labels, while the actual published ARM player was 0.3.1. The existing FPGA
F12 version is the older 0.2.0 firmware, not the independently updated player.

The candidate uses native/player/src/version.h as the compile-time source for
the ARM version and channel. Header and footer are drawn by the shared chrome
on all six native pages (Player, Equalizer, Tests, Guide, Fonts, Demo Info).
The executable also exposes --version before opening any shared memory or
FPGA devices. The startup log prints the same version. The package builder
rejects a manifest version/channel that differs from the source header;
the ARM CI tests the actual executable's reported identity in QEMU.

Candidate player: 0.3.2 Experimental. Candidate FPGA firmware: 0.2.1, with
F12 explicitly labelled "AudioLab FPGA 0.2.1" instead of an ambiguous player
version. This is a separate firmware revision for the label-only change;
no functional FPGA audio logic has changed. Nevertheless the RBF must be
rebuilt and qualify all four TimeQuest corners before being distributed.
Do not reuse the previous qualification after changing native/core.

The host CI captures every native page and verifies the exact version glyph
pixels in header/footer and the active tab underline; it also checks --version.
This is simulated framebuffer evidence, not a physical CRT/HDMI or F12 test.
No audio/DSP behaviour changes are intended. Do not publish until ARM and
FPGA checks pass. The currently published 0.3.1 Experimental remains usable.

