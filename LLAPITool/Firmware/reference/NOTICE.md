# Source and package notices

The new BlisSTer Updater core, helper, installation tooling and tests are
GPL-3.0-or-later, copyright 2026 UltimateMiSTer contributors. See `LICENSE`.
Original notices in reused components remain in place.

The build uses MiSTer-devel/Template_MiSTer at
`d6324f239f43d3b357ddcd82326e10533e32af6e`. The system source and its license are
included in the staged source archive. Its unused game PLL is replaced by the
updater's own 50 MHz PLL; the official HDMI/system PLLs are retained.

The compact bitmap font is adapted from this organization's LLAPI Test
diagnostic font. That project's GPL-3.0-or-later notice is preserved in the
source. No controller artwork or controller-protocol implementation is needed
by this updater.

The unchanged `release/blisSTer_flash` executable and its `commandline/`
sources retain the Objective Development and repository license notices.
The executable's SHA-256 is fixed by the helper. The installer does not claim
that the historical executable was rebuilt or reproduced by this project.

The unchanged firmware `3.0.034.1.hex` remains owned by Bliss-Box and is not
covered by this core's GPL license. Its provenance and hardware-validation
status are recorded in `release/FIRMWARE-3.0.034.1.md`. Including or successfully
hashing that package does not establish hardware compatibility.

The UART bridge is internal to the FPGA/HPS. The helper does not replace
MiSTer Main, `uartmode`, or any global USB/MIDI/PPP service. Hardware integration
and actual BlisSTer flashing remain separate from compilation and simulation.
