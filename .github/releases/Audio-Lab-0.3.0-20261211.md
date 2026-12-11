# Audio Lab 0.3.0 — Experimental — 2026-12-11

ARM source: fe81a7f6ba8ba837e48f4c9ec1f82463caac6bbb
Candidate CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48772170898 (host and ARM success)
Original FPGA CI: https://github.com/MiSTer-LLAPI/AudioLab_MiSTer/actions/runs/48508152390
The RBF is byte-identical to the qualified 0.2.0 release. Core/RTL tree IDs match the qualification receipt. Worst setup 0.002 ns, hold 0.078 ns, recovery 3.049 ns, removal 0.473 ns, minimum pulse width 0.769 ns; all four corners pass. RBF SHA-256 847b552e300a525033d2dbed98c74c60627407005ce2c332fb2cd0e312217245. ARM SHA-256 09c4b66c579e1d47aba0bc54af8e3c09c438e53a6176d624b129dc8a7f5427df.

Host tests and QEMU Cortex-A9 tests passed. Real-time physical performance, RSID corpus, MT-32 synthesis with physical ROMs and return audio are not verified. The Munt diagnostic is standalone, uses original Photon Drift MIDI when no personal MT-32 tracks exist, and renders offline with user-supplied compatible ROMs. GeneralUser GS 2.0.3 is unmodified, with author credits and original license. Only original SID diagnostic tunes and synthetic test cards are included. Actual third-party demo images and music collections are not redistributed. The source archive includes the exact static library dependencies and licenses.

Use Update All with LLAPI active, Scripts > Audio Lab, Demos > SID Tests. F7 opens Demo Info. Compare the three profiles; the same user settings are preserved. For manual install extract both pinned ZIPs at the card root; do not overwrite personal banks or edited examples. Keep only the dated RBF listed in core.path.
