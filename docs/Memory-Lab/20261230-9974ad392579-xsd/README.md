# Memory Lab 1.2 RC2 for MiSTer

This source candidate contains two independent Quartus projects for the DE10-Nano. All tests overwrite the selected SDRAM. Stop the running core before changing profiles. The SD card and the ARM processor's DDR memory are outside the test area.

## Select the correct hardware

| Project | MiSTer ID | Physical configuration |
| --- | --- | --- |
| XSD Single RAM | MEM12S | One module in the primary slot. Leave slot 2 empty. HDMI or VGA. |
| XDS Dual RAM | MEM12D | Digital configuration over HDMI. Use SW3 ON on a bare board. Keep the shared header clear of analog I/O and A/V modules. |

Disconnect power before moving modules, switches or I/O boards. Never load XSD with a second module installed. To isolate the first module while both remain fitted, use XDS and **Primary only**. Never enable SDRAM 2 with an analog I/O board or A/V module installed, even when using HDMI. The digital enable signal cannot identify the hardware attached to the shared pins.

Verify each module's capacity in the OSD before starting. Check the physical setup again before confirming any request for SDRAM 2. Release the control used to select the core, close the OSD and wait for the warning. Hold Enter or A continuously for three seconds and release to confirm. Esc or B cancels. Selecting a different test involving SDRAM 2 requires a fresh confirmation. Stop an active test with Space or B. Memory Lab 1.1 uses separate settings.

## Select a mode in F12

- **Standard** retains MemTest for the primary module and the two classic JT profiles at 48 and 96 MHz. Each classic JT run covers four 8 MiB banks for a total of 32 MiB per selected module. XDS adds the Dual RAM menu with individual slots, both slots, complementary or matching data, and Dual Compare. Use **Bank test slots** for the classic JT profiles. Standard timed or comparison runs with the clock on Auto use 150 MHz. Select a fixed clock explicitly when comparing boards.
- **Advanced** runs one diagnostic. Choose **One round** or repeat for 10, 60 or 120 minutes. For XDS select **Modules** independently of the classic bank target.
- **Factory Test** runs all ten diagnostics on the chosen module or modules. Select Quick (5 minutes), Standard (30 minutes), Burn-in (2 hours) or Extended (12 hours). The durations are minimum targets. The controller finishes full passes, may repeat complete suites and fills remaining time with stress rounds. A stopped or interrupted run is incomplete.

## Advanced and Factory diagnostics

| # | Diagnostic | What it checks |
| --- | --- | --- |
| 1 | Walking 1 and 0 | Individual data lines across banks and chips, then rotating patterns across the selected capacity. |
| 2 | Address bus | Two address signatures covering the complete word address. Use this test to look for aliasing between regions. |
| 3 | March C- | Ascending and descending read/write operations using a four-word burst as the element. |
| 4 | Checkerboard | Opposing data, column and row parity patterns. |
| 5 | Retention | Two opposite backgrounds, each with a five-second pause under normal refresh before readback. |
| 6–7 | JT Extended 48 and 96 | Monitor all four banks in each 32 MiB region. A 128 MiB cycle requires four complete regions across two chips. |
| 8 | Stress | At least three passes per pattern at the selected ceiling. With both modules active the two phases use complementary and matching data. |
| 9 | Frequency sweep | At least two full passes per preset, starting at 100 MHz and stepping through 120, 125, 130, 140, 150 and 167 MHz up to the configured ceiling. A failing preset stops the ascent. |
| 10 | Full random | Full-capacity pseudorandom write and readback. |

Diagnostics 1–5 and 10 use 100 MHz. The stress and sweep ceiling defaults to 130 MHz. Start at 100 MHz for a baseline. Lower or raise the ceiling to match the board being qualified. See [the diagnostic engine notes](diag12/README.md) for algorithm limits.

The extended JT mode keeps the original checker and two controller profiles. It selects column A9 and the active rank per region. A controller restart between regions initializes the selected rank. Data tags differ by region and alternate between complete passes. No cross-region data retention assumption is required. This is a separate profile from the 32 MiB comparison with the historical Jotego cores.

## Read the results

Each active module’s cycle count at the end of a run covers only its final subpass. For Stress this is the last pattern, and for Frequency sweep it is the last preset attempted. Factory Test does not add the counts from earlier stages, patterns, presets or repetitions. Use Results for the complete sequence and the timer for elapsed time.

Use Dashboard to follow progress, First Error for the first available word-level comparison, and Results for the stage summary. An error in any selected module matters. The sweep result describes presets tested in this run. It cannot certify a frequency for other boards, cores or operating conditions. DQ masks show differences between expected and observed words. A differing bit can have a cause elsewhere, including address aliasing.

JT tests report bank faults. In the 16-bit extended fault map, bits 0–3 describe banks 0–3 of the first region, bits 4–7 of the second, bits 8–11 of the third and bits 12–15 of the fourth. JT bank flags do not provide an exact failing word or individual DQ line. Do not treat a zero counter, a running test, a blocked test or a timeout as a pass.

## Verify the source

Use a fresh extraction. Run all commands from this directory. The archive has no generated Quartus databases, compiled cores, hardware access tools or private board configuration. Each manifest covers paths relative to its project directory.

```sh
sha256sum --quiet -c SHA256SUMS
(cd XSD && sha256sum --quiet -c ../XSD.inputs)
(cd XDS && sha256sum --quiet -c ../XDS.inputs)
```

## Simulate

Use a Linux shell with Bash, Python 3.11 or later, Pillow, Icarus Verilog 13 and vvp. Set QUARTUS_ROOTDIR to the quartus subdirectory of Quartus Prime Lite 20.1.1 Build 720. The simulation requires two vendor models from that installation. Run the loader only in a local working copy. It expands the simulation fixture in place and leaves the synthesis inputs untouched. Recheck the archive checksum on a fresh extraction.

```sh
python3 -B load_primitives.py
bash regress.sh lock flow map
bash regress.sh diag jt
bash regress.sh XDS-prompt XDS-extra XSD-extra
bash regress.sh XDS-run XSD-run
bash regress.sh dq48 dq96 iso48 iso96
python3 -Bu suite/universal/pair/sim/lab12.py XDS XSD
python3 -Bu screen12/probe.py
python3 -Bu screen12/validate.py XDS
python3 -Bu screen12/validate.py XSD
```

Named regressions create logs under `log/` and refuse to replace a prior run. The two display validators generate synthetic previews under `screen12/`. The integration tests use simulated HPS transactions and SDRAM responders. They omit unrelated platform blocks and accelerate timers or address sweeps. The address mapping harness separately tests the column and rank adapter. A simulation cannot establish timing margin on a physical board.

Run `python3 -B osdcheck.py` to check the visibility of the options in each mode through the HPS interface. To inspect an unscaled 720 × 480 or 360 × 240 capture of the Advanced or Factory Test interface, run `python3 -B screen12/read_status.py capture.png`. This offline helper prints JSON with the visible fields. It validates screen consistency only. A simulated frame is not a measurement.

## Compile and verify

Use Quartus Prime Lite 20.1.1 Build 720 for Linux, with Cyclone V support, and set QUARTUS_ROOTDIR as above. The build script accepts one or both project names. It defaults to both and requires a fresh project directory for each build. Vendor runtime dependencies must be available on the host.

```sh
bash compile.sh XSD
bash compile.sh XDS
```

The two RBF files have the same basename. Keep them in their own project directories under `output_files/`. The build verifies the input manifests, runs multicorner timing analysis, checks DDIO path coverage, and reports the RBF hash. Numeric build identifiers may depend on the clock at compilation. Rebuilding the same sources does not guarantee byte-for-byte identical RBFs. Internal timing and fitted paths do not measure external SDRAM timing. Test on matching hardware separately.

## Source notices

Original source headers and license files are retained. The MemTest-derived controller credits Sorgelig. The seven JTSDRAM checker files and the adapted JTFRAME controller are documented in [the source manifest](provenance/jt-sources.json). This release keeps their pinned hashes. The historical [integration notes](provenance/JT.md) describe their origins. Follow the build and simulation commands above for this release.
