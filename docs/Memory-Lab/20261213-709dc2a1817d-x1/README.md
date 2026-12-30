# Memory Lab 1.0 X1 · HDMI and SDRAM1

Experimental build for the MiSTer DE10-Nano, 13 December 2026.
Physical board testing is pending. The 0.9 RC3 Single and Dual builds
remain available separately.

**MemTest starts automatically and overwrites SDRAM1.** Power down
before changing hardware. Use HDMI and a known primary SDRAM module.
There is no VGA output. All 36 shared pins are inputs. X1 cannot test
SDRAM2 or tell whether it is present.

## First run

Launch `Memory_Lab_v1.0_X1_HDMI_RAM1_EXP_20261213.rbf`
under `_Enhanced SNAC+LLAPI/_Utilities`. X1 has its own `MEMLABX1`
settings. No keyboard or controller is required to start a default test.

- **REPORTED** shows the 32, 64 or 128 MiB capacity stored in the MiSTer
  menu. **TESTED** means a clean sweep of the selected range. Neither
  label proves the physical capacity of a module.
- **UNKNOWN** on RAM1 means X1 has no usable size. Check the MiSTer
  memory setting and reload the core. If the OSD shows a mismatch,
  select Auto for SDRAM 1. **LOCKED** on RAM2 is expected.
- **Step 167-150** defaults to 1 MHz. When the sweep fails at 160 MHz
  the next attempt is 159 MHz. Classic uses 167, 160 and 150 MHz.
- **Test** selects MemTest or the 48 MHz and 96 MHz bank checks. Both
  bank checks cover only the first 32 MiB. In Auto a change of Test
  starts that selection once. Startup also offers Manual.
- Use the OSD or controller A to start or restart, and B to stop.
  Enter and Space remain available.

## Build and verification

The raw RBF is 2,839,248 bytes with SHA-256
`63b66d0d68605b1d524c5681f4a003b278f5bb24390afc3f93aa1b47bef99f19`.
Quartus Prime Lite 20.1.1 Build 720 targeted Cyclone V 5CSEBA6U23I7
with seed 10. The Fitter reports 36 shared inputs without weak pull-up,
bus hold or termination. Internal timing passed across four models.
TimeQuest reports 20 input and 81 output ports without external timing
constraints, including SDRAM data. Real I/O timing, cold boot, video
and the highest stable clock need testing on hardware.

The [source archive](source/Memory-Lab-1.0-X1-Source.zip) includes the
build scripts, RTL, graphics generator, simulation inputs and licenses
from revision `709dc2a1817db051ec770d5e8191e473e97a29b7`.
The identical unmodified [MiSTer framework archive](../20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz)
is shared with RC3. It is also available
[directly from the pinned upstream revision](https://codeload.github.com/MiSTer-devel/MemTest_MiSTer/tar.gz/86f89561b325d329ab96dfa6097d895e79ded36a).
Its required SHA-256 is
`fbddbab09afb3abc81683f5182a7ee3a129c90cb62dd70403ad5605958d7e2e0`.

Use Python 3.11+, Node.js, Icarus Verilog 13 and Quartus. From this
directory with a fresh work folder, run the following commands.

```sh
set -eu
evidence="$PWD/evidence"
archive="$PWD/../20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz"
unzip source/Memory-Lab-1.0-X1-Source.zip -d work
cd work/Memory-Lab-1.0-X1
python3 -B universal/tools/test_x1.py "$archive" --manifest "$evidence/staged.sha256"
python3 -B universal/tools/prepare_x1.py "$archive" ../build --seed 10
cd ../build
sha256sum -c "$evidence/staged.sha256"
quartus_sh --flow compile Memory_Lab
quartus_sta Memory_Lab --multicorner=on --do_report_timing
quartus_sta -t detailed_sta.tcl
quartus_sta -t by_bus.tcl
sha256sum output_files/Memory_Lab.rbf output_files/Memory_Lab.sta.rpt output_files/Memory_Lab.sta.summary > hashes.sha256
python3 -B ../Memory-Lab-1.0-X1/universal/tools/verify_fit.py . --archive "$archive"
```

See [qualification.json](evidence/qualification.json) for file digests,
[the audit](evidence/x1-audit.txt) for timing and the
[simulation results](evidence/simulation-x1.log) for the shortened
memory tests. No physical test results are claimed.
