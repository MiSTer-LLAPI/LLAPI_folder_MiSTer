# Memory Lab 1.0 XDS for MiSTer

**Experimental build for Dual RAM with HDMI and no Analog or A/V board.** Use only the core that matches the
installed hardware. Power down before changing a module or board.

| Core | Hardware | Video |
| --- | --- | --- |
| XSD | One primary SDRAM module, no second module fitted | VGA or HDMI |
| XDS | Dual SDRAM hardware, no Analog or A/V board | HDMI |

**Do not load XSD with SDRAM2 fitted. Do not load XDS with an Analog or
A/V board fitted, even when using HDMI.** The two cores use different
assignments for 36 shared pins. XSD can drive them during the primary
test. There is no automatic identification of the second connector. Digital mode, a high
input or a picture on a screen cannot establish that SDRAM2 is fitted.
The XDS confirmation screen does not make an incompatible board safe.

## Start a test

Launch `Memory_Lab_v1.0_XDS_Dual_RAM_20261213.rbf` from `_Enhanced SNAC+LLAPI/_Utilities`. The default
MemTest starts on SDRAM1 without a keyboard when the primary size is
available. **Tests overwrite the memory under test.** Check the SDRAM
setting in the MiSTer menu if the primary size is unknown.

- Enter or controller A starts or restarts a test. Space or B stops it.
  The OSD also has Start / Restart and Stop. Startup can be set to Manual.
- REPORTED is the primary size reported by MiSTer. CONFIG is a selected
  range. TESTED indicates a clean sweep of the selected range. These
  labels cannot rule out aliasing or prove the physical capacity.
- Step 167-150 defaults to 1 MHz. Classic uses 167, 160 and 150 MHz in
  that range. The 48 and 96 MHz bank checks cover the first 32 MiB only.

For SDRAM2 testing, first confirm the physical configuration. Use HDMI
and the Digital I/O setting. Choose Dual RAM or a bank test involving
SDRAM2. Set its installed size (default 128 MiB), then select Start. Close the OSD and release the controls. At the
warning, hold A or Enter for three seconds and release to confirm.
Use B, Space or Esc to cancel. A blocked request cannot authorize a probe.
Stop or a test configuration change revokes access to the second module.
The active drivers switch off. Weak pull-ups remain on all 16 data lines.

## Build and verification

Quartus Prime Lite 20.1.1 Build 720 targeted Cyclone V 5CSEBA6U23I7
with seed 8. The raw RBF has 3,014,744 bytes and SHA-256
`07cdfb36e33d2835e9b5189d034817d4e92e51303de26a3d88351363287aba52`. The [offline audit](evidence/offline-audit.txt)
checks the fitted pinout and internal timing against 164 rows in the
full report and summary. The [simulations](evidence/simulation-pair.log)
use shortened memory sweeps. Physical I/O timing, actual video output,
boot and stability at each frequency still need hardware testing.

The [build sources](source/Memory-Lab-1.0-XSD-XDS-Source.zip) come from
`9ac37f767a59a3f94dfc4d757da7e72f6c99550b`. The [separate tests](source/Memory-Lab-1.0-XSD-XDS-Tests.zip)
come from `e2a4c4797cd67596a7bf6945f603062eed5239d8`. The original [MiSTer framework archive](../20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz)
is shared with RC3. The XDS preparer routes OSD visibility from the
active HDMI or Direct Video path before the confirmation prompt. The [upstream archive](https://codeload.github.com/MiSTer-devel/MemTest_MiSTer/tar.gz/86f89561b325d329ab96dfa6097d895e79ded36a)
has SHA-256 `fbddbab09afb3abc81683f5182a7ee3a129c90cb62dd70403ad5605958d7e2e0`.

Use Python 3.11+, Node.js, Icarus Verilog 13 and Quartus. From this
directory with a fresh work folder, run the following commands.

```sh
set -eu
evidence="$PWD/evidence"
archive="$PWD/../20261212-f24bd9e09db7-vga/source/MemTest-86f89561.tar.gz"
unzip source/Memory-Lab-1.0-XSD-XDS-Source.zip -d work
unzip source/Memory-Lab-1.0-XSD-XDS-Tests.zip -d work
cd work/Memory-Lab-1.0-XSD-XDS
python3 -B universal/pair/prepare.py --variant dual --seed 8 --archive "$archive" --out ../build
python3 -B universal/pair/audit/test_verify.py
python3 -B universal/pair/preview.py ../build ../preview.png
python3 -B universal/pair/sim/run.py ../build
cd ../build
sha256sum -c "$evidence/staged.sha256"
quartus_sh --flow compile Memory_Lab
quartus_sta Memory_Lab --multicorner=on --do_report_timing
quartus_sta -t detailed_sta.tcl
quartus_sta -t by_bus.tcl
sha256sum output_files/Memory_Lab.rbf output_files/Memory_Lab.sta.rpt output_files/Memory_Lab.sta.summary > hashes.sha256
python3 -B ../Memory-Lab-1.0-XSD-XDS/tools/verify_timing.py .
```

See [qualification.json](evidence/qualification.json) for the original
CI identity and the SHA-256 of every released file in this package.
