# Memory Lab 0.3 for MiSTer

**Experimental build for DE10-Nano. Use HDMI.** Open Enhanced SNAC+LLAPI → Utilities → Memory Lab. Press F12 to choose a test. Enter starts or restarts it and Space stops it. Running a test overwrites the external SDRAM.

| Test | Coverage |
| --- | --- |
| MemTest | Default. Full configured capacity of slot 1. |
| Dual RAM | Two independent, simultaneous checks with separate counters. |
| SDRAM 48 MHz | Four banks in the first 32 MiB of slot 1. |
| SDRAM 96 MHz | Same area with the higher-frequency JTFRAME profile. |

## Dual RAM

Power off before making hardware changes. Remove the A/V module if it occupies the secondary GPIO header, then fit the second SDRAM. Classic Digital I/O requires SW3 ON. On a detected A/V Pro 9.2, the board selects the mode automatically. SW3 cannot override it. See the [MiSTer DIP guide](https://mister-devel.github.io/MkDocs_MiSTer/basics/troubleshooting/).

Both modules must be installed. Set SDRAM 2 to its actual size in F12. The default is Off. Automatic board mode detection does not identify the capacity or prove the presence of a second module. For a first check, choose 100 MHz. Allow each active module to complete at least one cycle. Zero errors before the first complete cycle is inconclusive. Auto begins at 167 MHz and steps down after errors. A module is not guaranteed to work at that rate.

## Build and limitations

Quartus Lite 20.1.1 Build 720, seed 1, source e309111cca1ec3df9430812a1a839eb9991afb5e, run 48620486784, attempt 1, artifact 16444046243. The RBF is 2,814,476 bytes. SHA-256 `660423a06326d1b8489d32efa9875b9a320a497925b1a3db423c8f3dcbccc519`.

All 164 TimeQuest rows across four process/temperature models passed with zero TNS. Worst slacks in ns were +0.129 setup, +0.024 hold, +0.195 recovery, +0.217 removal and +0.748 minimum pulse width. Paths internal to the 48/96 MHz engine have a 9.500 ns setup budget. The shared memory paths use 5.988 ns. These checks and the simulations do not certify external I/O margins, runtime PLL changes, module quality or physical memory operation.

The Update All package includes the corresponding source, the prepared Quartus project, notices, simulation log, timing reports and qualification record in `docs/Memory-Lab/20261210-e309111cca1e/`. Extract source/MemoryLab-sources.tar.gz. Run `sh tools/test.sh` in MemoryLab, then run `quartus_sh --flow compile Memory_Lab` and `quartus_sta Memory_Lab --multicorner=on --do_report_timing` inside its build directory. See README.md, JT.md, COPYING and COPYING.v2 in the source. Source components include MiSTer MemTest by Sorgelig and contributors, JTSDRAM and JTFRAME by José Tejada Gómez. Distributed under GPLv3 with the original notices retained.
