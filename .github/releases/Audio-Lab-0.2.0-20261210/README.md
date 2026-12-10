# Audio Lab 0.2.0 • MiSTer FPGA

**10 December 2026 · Experimental.** No physical board, analog output or MT32-Pi has been tested for this build. The pictures below show the release ARM player running under Cortex-A9 emulation with simulated I/O.

[Download the complete SD package](../../Audio-Lab-0.2.0-20261210.zip?raw=1) · [SHA-256](../../Audio-Lab-0.2.0-20261210.zip.sha256) · [Guia em português / English guide](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/blob/main/docs/Audio-Lab/20261210-b1d47605684c/guide/GUIDE.md)

## First session

1. Run Update All with the LLAPI database enabled, or unpack the full ZIP at the SD root. Open **Scripts → Audio Lab**. The standalone launcher pairs the FPGA image and player. Autostart is optional.
2. Play **Demos → Photon Drift.mod**. The module carries its own samples. Follow the highlighted pattern row, select a channel and use **Y** to solo it. Press **F2** for the EQ and **A** on the controller to compare the reference path.
3. Try **Photon Drift.mid** with a compatible SF2 in `games/AudioLab/SoundFonts/` or a configured MT32-Pi on USER I/O. Select **P** for MIDI output; **F5** manages local sound banks. No ROMs or sound banks are supplied.
4. Start at low volume in **F3 Tests**. **X** on the controller stops the signal and notes. **F4 Guide** opens eight hands-on lessons; **X** on that page changes language.

| MOD tracker | MIDI channel monitor |
|---|---|
| ![Tracker](mod.png) | ![MIDI](midi.png) |
| **Signal tests** | **Guia em português** |
| ![Tests](tests.png) | ![PT](guide-pt.png) |

## Build evidence

The stereo EQ simulation covered the five centre frequencies, reference bypass, headroom, channel isolation and saturation. The simulated MT32-Pi link passed detection, timed messages, return audio, disconnect and reconnect. The MIDI buffer test processed 1,100 commands without errors. Playback testing included the ARM executable and the original MOD and MIDI demos.

| Quartus TimeQuest | Worst slack (ns) |
|---|---:|
| Hold | 0.078 |
| Minimum Pulse Width | 0.769 |
| Recovery | 3.049 |
| Removal | 0.473 |
| Setup | 0.002 |

Zero total negative slack in the measured rows. Models: fast 1100mv -40c model, fast 1100mv 100c model, slow 1100mv -40c model, slow 1100mv 100c model.

The package contains the installation notes, guide, original reports, qualification receipt and corresponding sources. The player and FPGA commits have identical FPGA input trees.

- Source: `b1d47605684c72a8080030dd58d13f8d6b01f604`
- FPGA source: `89baaf1d12b48b616821b5305202c9d502030ead`
- RBF SHA-256: `847b552e300a525033d2dbed98c74c60627407005ce2c332fb2cd0e312217245`
- ARM SHA-256: `a249c4188341c8a9f02ffb74a934ff0a51b59cf1871cce1c513cfa09097371c8`
- ZIP SHA-256: `53508c4ebcd6fd180f2b4d91d19f9d63e0ef4e64b0d3511c7efce95335ec23ad`
