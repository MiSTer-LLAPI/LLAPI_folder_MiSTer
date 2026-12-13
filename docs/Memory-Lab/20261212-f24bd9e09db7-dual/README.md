# Memory Lab 0.9 RC3 — Dual RAM

Experimental MiSTer DE10-Nano test build from 12 December 2026.

**MemTest now starts automatically on SDRAM 1.** This overwrites the
contents of the tested SDRAM. Power off before changing boards or memory.

Dual RAM uses HDMI. Only load this core on a compatible digital setup with the shared connector free of analog I/O hardware. Install the second SDRAM and set its actual size before using a secondary test. Digital mode alone does not confirm module presence.

## Startup

F12 → Boot MemTest defaults to On. With Test set to MemTest and Duration
set to Continuous / one sweep, the primary test starts once after one
second of stable, ready configuration. The default size is 128 MiB. Auto
clock begins at 167 MHz and steps down on errors. Stop leaves it stopped.

If the core stays idle, check the saved options and SDRAM 1 size. A known
size mismatch blocks automatic startup. Auto size needs a nonzero size
report from the HPS. An explicit size can be used without such a report.
Start manually after changing options or save the settings and reload
the core. The Dual RAM, Compare, timed, 48 MHz and 96 MHz tests require
a manual start. A reset does not rearm the startup timer.

## Build and verification

[Source](https://github.com/MiSTer-LLAPI/MemoryLab_MiSTer/commit/f24bd9e09db7bf688f5ee7a200731d6e4e352edf) ·
[Build 49011310343](https://github.com/MiSTer-LLAPI/MemoryLab_MiSTer/actions/runs/49011310343)

Fitter seed 8, pin template dual. RC3 contains the updated header,
diagnostic panels and footer. Simulation, the fitted pin audit and
four-corner internal timing checks passed. Physical testing is pending.
The archive includes the matching source, framework, licences, reports
and hashes. See evidence/qualification.json for the complete inventory.
