# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_Enhanced SNAC+LLAPI`.

## Audio Lab 0.4.0 Demoscene Studio (experimental)

Run Update All with LLAPI enabled, then open **Scripts → Audio Lab**. Includes MOD, General MIDI, MT32-Pi, five-band EQ, Demo Info (F7), reSIDfp HQ/Fast and SIDLite (Single, Dual and Triple SID). Start with **Demos → SID Tests**; use SIDLite first and compare HQ/Fast. GeneralUser GS 2.0.3 is supplied with its original license and will not overwrite an existing bank. **Scripts → MT32 ARM Test** is an independent offline diagnostic, not yet an integrated synthesizer; supply your own ROMs for actual synthesis. No third-party copyrighted songs or commercial ROMs are included. 0.4.0 adds F8 Visualizer: real 32-band ARM PCM FFT, stereo scopes, RMS and phase correlation, three profiles and themes, plus a nine-row tracker with instrument names. The spectrum is pre-EQ MOD/SID PCM, not FPGA MIDI/MT32-Pi audio. Version is visible on all seven pages; F12 identifies FPGA firmware 0.2.1 separately. Host, ARM and FPGA timing checks pass. Physical performance and stutter resolution remain unverified.

[Manual SD package](.github/Audio-Lab-0.4.0-20261212.zip?raw=1) | [Extras: SF2, SID tests and MT-32 diagnostic](.github/Audio-Lab-Extras-20261211.zip?raw=1) | [Release record](.github/releases/Audio-Lab-0.4.0-20261212.md)

## Controller Lab 1.1.3

**Compilation, simulation, all five timing categories and local package checks
passed** for source [`b1b12bb6d4f5`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526),
in [CI run 48329746538](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48329746538). The [release record](.github/releases/Controller-Lab-1.1.3-20261209.md) retains measured
timing, fitter resources, package hashes and validation limits.

Open **Enhanced SNAC+LLAPI → Utilities → Controller Lab**. The single binary
`Controller_Lab_20261209.rbf` includes Legacy + Josh, Enhanced 1.2 and Enhanced 1.3 EXP, with
independent per-port settings and Enhanced 1.2 as the default.

Revision 1.1.3 puts **User port mode**, **P1 input** and **P2 input**
directly in the main menu, beneath **USB / LLAPI / SNAC**. Select LLAPI or
SNAC for the shared native connector, then native input or **USB (MiSTer)**
independently for each slot. P2 USB remains available with a one-port adapter.
The dashboard header reports the selected P1/P2 sources, and LLAPI waiting
guidance explicitly says **INSERT CONTROLLER**.

Complete settings remain under **LLAPI / SNAC setup**, **Controller settings**,
**Autofire tests**, **Analog calibration**, **Rumble tests**, **General options**
and **BlisSTer firmware**. Controller settings retains the **Edit port** selector
and independent saved P1/P2 values. The N64 drawing gains a longer central
grip and an octagonal stick gate, with its existing button roles and axes.
The SNES casing adds the SNES label above Select/Start (37 static texels).
All other 83 atlas slots, including N64 and Saturn Digital/3D, are unchanged
relative to the seed 2 base; control zones and metadata are preserved.

Download the manual SD-root package:
[Controller_Lab_MiSTer_20261209.zip](.github/releases/1.1.3/Controller_Lab_MiSTer_20261209.zip)
([SHA-256](.github/releases/1.1.3/Controller_Lab_MiSTer_20261209.zip.sha256)). This patch keeps the same dated RBF
name; identify 1.1.3 by its source receipt and binary SHA-256
`f0407ea4125a1ad7d044853d3c6dd37bf29974bf36bf97fb50b6f59a7ac989cb`. The earlier 1.1.1 and 1.1.2 packages and checksum
sidecars remain preserved.

The manual package and firmware companion use the current **Enhanced SNAC+LLAPI**
directory. The companion's path-only packaging adjustment is recorded in its
manifest; the FPGA binary, original receipt and source archive retain their
qualified CI identity.

The distribution workflow selects this one current Controller Lab core.
Update All updates managed files using the catalog hash; its configured
deletion policy controls cleanup of obsolete dated RBFs. The source and
compiler evidence are installed under `docs/Controller-Lab/20261209-b1b12bb6d4f5/`.

See the [Portuguese guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and native previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/b1b12bb6d4f5fa47a94aea1ed0a31580387a1526/Utilities/LLAPI-Tool/docs/REVISION-1.1.3.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical controller/adapter, rumble movement and firmware-programming
validation remain pending for this build. Native SNAC remains experimental;
USB uses Main's generic logical controls. Firmware programming remains a
separate explicit operation. A 15 kHz test mode and GPA firmware image are
not included.

## Experimental controller profiles

See the [current controller coverage and SNES NTT variants](docs/LLAPI-Controller-Profiles-Catalog/README.pt.md) for the shared profiles, current menu names and experimental limitations.

## Experimental console refresh (LLAPI 1.2)

The reviewed SMS, ColecoVision, Astrocade, Vectrex and GX4000 refresh packages target `_Enhanced SNAC+LLAPI/_Experimental` and retain the existing classic and controller-profile builds.

| Core | Experimental menu file | Reviewed source and build |
| --- | --- | --- |
| SMS | `SMS_LLAPI12_Experimental_20261204.rbf` | [Source b61fec67](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/b61fec67b3fb359f96d1980230220e3f63658da4), [run 47425547408](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408) |
| ColecoVision | `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf` | [Source 1525e351](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1), [run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699) |
| Astrocade | `Astrocade_LLAPI12_Experimental_20261205.rbf` | [Source 8eb049ed](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/commit/8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0), [run 47446201549](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/actions/runs/47446201549) |
| Vectrex | `Vectrex_LLAPI12_Experimental_20261205.rbf` | [Source 1c6f95dd](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/commit/1c6f95dd0c83c9d7f04e769d5f9d7a0ab103fadd), [run 47503534298](https://github.com/MiSTer-LLAPI/Vectrex_MiSTer/actions/runs/47503534298) |
| GX4000 | `GX4000_LLAPI12_Experimental_20261205.mgl` | [Source f379c20d](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/commit/f379c20de4630031ba55635d766306dd2891df76), [run 47522102254](https://github.com/MiSTer-LLAPI/GX4000_MiSTer/actions/runs/47522102254) |

Open the GX4000 `.mgl` to apply the GX4000 model after saved settings; games stay in `games/Amstrad`, with a separate `GX4000_LLAPI12_Experimental` configuration. Direct RBF launch uses its saved model setting. This release pins upstream `665977e7`; three later CRO/OSD commits through `c3512377`, including corrections for valid padded/odd-length cartridges, remain for a subsequent update. See the [complete GX4000 scope and launch notes](.github/console_refresh_README.pt.md).

All five passed compilation and the five timing categories with Quartus 17.0.2 Build 602 Lite Edition. Physical CDC and hardware validation remain pending; no build is declared stable. The [package contract and original evidence](.github/console_refresh_README.pt.md) document the exact upstream revisions, source hashes, reports and limitations.

#### List of Tags that you may use with the Downloader and the 'Custom Download Filters' feature.

`1943-l`, `1943-llapi-snac`, `20261211-114ad68064fb`, `20261211-475bc03979ed`, `20261211-4d649a10e4a0`, `20261211-c05d1cb1fa76-dual`, `20261211-c05d1cb1fa76-vga`, `20261212-13170231ceb3`, `20261212-36ebe793a646-dual`, `20261212-540b8bc1c3e6-vga`, `20261212-f24bd9e09db7-dual`, `20261212-f24bd9e09db7-vga`, `20261213-709dc2a1817d-x1`, `20261213-9ac37f767a59-xds`, `20261213-9ac37f767a59-xsd`, `20261230-9974ad392579-xds`, `20261230-9974ad392579-xsd`, `arcade`, `arcade-contra-llapi-diag`, `arcade-cores`, `arcade-darius_llapi10`, `arcade-donkeykong`, `arcade-donkeykong_llapi10`, `arcade-iremm62`, `arcade-iremm72`, `arcade-iremm92`, `arcade-jt1942_llapi10`, `arcade-jt1942_llapi21`, `arcade-jt1943_llapi10`, `arcade-jt1943_llapi21`, `arcade-jt1943_llapi_snac_20261030_freebuttons`, `arcade-jt1944_llapi050`, `arcade-jt88game_llapi22`, `arcade-jtajax_llapi10`, `arcade-jtaliens_llapi10`, `arcade-jtaliens_llapi21`, `arcade-jtaltbeast_llapi21`, `arcade-jtarblst_llapi10`, `arcade-jtarblst_llapi21`, `arcade-jtbiocom_llapi10`, `arcade-jtblkout_llapi20`, `arcade-jtbombjack_llapi22`, `arcade-jtbtiger_llapi10`, `arcade-jtbubl_llapi10`, `arcade-jtcal50_llapi20`, `arcade-jtcastle_llapi10`, `arcade-jtcircus_llapi10`, `arcade-jtcommnd_llapi10`, `arcade-jtcomsc_llapi10`, `arcade-jtcontra_llapi22`, `arcade-jtcop_llapi20`, `arcade-jtcps15_llapi21`, `arcade-jtcps1_llapi21`, `arcade-jtcps2_llapi22`, `arcade-jtdd2_llapi10`, `arcade-jtdd_llapi10`, `arcade-jtddrbl_llapi20`, `arcade-jtexed_llapi10`, `arcade-jtflane_llapi10`, `arcade-jtflstory_llapi20`, `arcade-jtfround_llapi20`, `arcade-jtgae1_llapi20`, `arcade-jtgaiden_llapi10`, `arcade-jtgaiden_llapi21`, `arcade-jtgals_llapi10`, `arcade-jtgng_llapi10`, `arcade-jtgoldnaxe_llapi21`, `arcade-jtgrad3_llapi10`, `arcade-jtgunsmk_llapi10`, `arcade-jtkarnov_llapi10`, `arcade-jtkchamp_llapi20`, `arcade-jtkicker_llapi10`, `arcade-jtkiwi_llapi10`, `arcade-jtkiwi_llapi21`, `arcade-jtktiger_llapi22`, `arcade-jtkunio_llapi20`, `arcade-jtlabrun_llapi10`, `arcade-jtmidres_llapi20`, `arcade-jtmikie_llapi10`, `arcade-jtmx5k_llapi10`, `arcade-jtmzone_llapi22`, `arcade-jtnarc_llapi20`, `arcade-jtnemsis_llapi22`, `arcade-jtninja_llapi20`, `arcade-jtoutrun_llapi21`, `arcade-jtpaclan_llapi10`, `arcade-jtpang_llapi10`, `arcade-jtpang_llapi21`, `arcade-jtparoda_llapi10`, `arcade-jtparoda_llapi21`, `arcade-jtpinpon_llapi20`, `arcade-jtpktgal_llapi20`, `arcade-jtpole_llapi22`, `arcade-jtprmr_llapi22_test`, `arcade-jtrastan_llapi10`, `arcade-jtrastan_llapi21`, `arcade-jtriders_llapi10`, `arcade-jtriders_llapi21`, `arcade-jtroadf_llapi10`, `arcade-jtroadf_llapi21`, `arcade-jtroc_llapi10`, `arcade-jtroller_llapi22`, `arcade-jtrumble_llapi20`, `arcade-jts16_llapi21`, `arcade-jts16b_llapi22`, `arcade-jts16b_multi_llapi22`, `arcade-jts18_llapi21`, `arcade-jtsarms_llapi10`, `arcade-jtsbaskt_llapi10`, `arcade-jtsectnz_llapi10`, `arcade-jtsectnz_llapi21`, `arcade-jtsf_llapi20`, `arcade-jtshanon_llapi21`, `arcade-jtshouse_llapi21`, `arcade-jtsimson_llapi10`, `arcade-jtsimson_llapi21`, `arcade-jtskykid_llapi10`, `arcade-jtskykid_llapi21`, `arcade-jtslyspy_llapi10`, `arcade-jtthundr_llapi10`, `arcade-jtthundr_llapi21`, `arcade-jttmnt_llapi10`, `arcade-jttmnt_llapi21`, `arcade-jttoki_llapi21`, `arcade-jttora_llapi10`, `arcade-jttora_llapi21`, `arcade-jttrack_llapi10`, `arcade-jttrojan_llapi10`, `arcade-jttrojan_llapi21`, `arcade-jttwin16_llapi20`, `arcade-jtvigil_llapi10`, `arcade-jtvlfied_llapi10`, `arcade-jtwardnr_llapi10`, `arcade-jtwc_llapi20`, `arcade-jtwwfss_llapi20`, `arcade-jtyiear_llapi10`, `arcade-ninjakun`, `arcade-ninjakun_llapi10`, `arcade-pacman`, `arcade-pacman_llapi10`, `arcade-pinballaction_llapi10`, `arcade-s32_ga2_llapi10`, `arcade-s32_ga2_llapi10_exp`, `arcade-segasys1`, `arcade-tecmo`, `astrocade-20261205-a79af1abed3d`, `astrocade_llapi12_experimental`, `atari5200_llapi_experimental`, `atari7800_llapi`, `atari7800_llapi12_experimental`, `atari7800_llapi_experimental`, `atarilynx_llapi`, `audio-lab`, `audio_lab`, `audiolab`, `colecovision-20261204-9b05aaf2e6b3`, `colecovision_llapi`, `colecovision_llapi12_experimental`, `colecovision_llapi_experimental`, `colecovision_upstream_llapi12_experimental`, `console`, `console-cores`, `contra-l`, `contra-llapi-diag`, `contra-llapi-snac`, `controller-lab`, `controller_lab`, `cores`, `dariu`, `demos`, `display-lab`, `display_lab`, `docs`, `donkeykon`, `donkeykong_llapi`, `dual`, `enhancedsnacllapi`, `evidence`, `experimental`, `extra-utilities`, `firmware`, `gameboy_llapi`, `games`, `gba_accuracy_llapi`, `gba_llapi`, `gx4000-20261205-aef176024bf8`, `gx4000_llapi12_experimental`, `gx4000_llapi12_experimental_20261205`, `intv_llapi_experimental`, `iremm62_llapi`, `iremm72_llapi`, `iremm92_llapi`, `jaguar-llapi-experimental`, `jaguar_llapi_ds_experimental`, `jaguar_llapi_single_experimental`, `jt194`, `jt1943_llapi_snac_20261030_fr`, `jt1944`, `jt88gam`, `jtaja`, `jtalien`, `jtaliens_scontr`, `jtaltbeas`, `jtarbls`, `jtbioco`, `jtblkou`, `jtbombjac`, `jtbtige`, `jtbub`, `jtcal5`, `jtcastl`, `jtcawin`, `jtcircu`, `jtco`, `jtcommn`, `jtcoms`, `jtcontr`, `jtcps`, `jtcps1`, `jtd`, `jtdd`, `jtddrb`, `jtexe`, `jtffigh`, `jtflan`, `jtflstor`, `jtfroun`, `jtgae`, `jtgaide`, `jtgal`, `jtgn`, `jtgoldnax`, `jtgrad`, `jtgunsm`, `jtkarno`, `jtkcham`, `jtkicke`, `jtkiw`, `jtktige`, `jtkuni`, `jtlabru`, `jtmidre`, `jtmiki`, `jtmx5`, `jtmzon`, `jtnar`, `jtnemsi`, `jtninj`, `jtoutru`, `jtpacla`, `jtpan`, `jtparod`, `jtpinpo`, `jtpktga`, `jtpol`, `jtprmr_lla`, `jtpunis`, `jtrasta`, `jtrider`, `jtro`, `jtroad`, `jtrolle`, `jtrumbl`, `jts`, `jts1`, `jts16`, `jts16b_mult`, `jtsarm`, `jtsbask`, `jtsectn`, `jtshano`, `jtshous`, `jtsimso`, `jtsimson_vendett`, `jtskyki`, `jtslysp`, `jtthund`, `jttmn`, `jttok`, `jttor`, `jttrac`, `jttroja`, `jttwin1`, `jtvigi`, `jtvlfie`, `jtw`, `jtwardn`, `jtwwfs`, `jtyiea`, `llapi`, `llapi-controller-profiles-catalog`, `llapi-controller-profiles-experimental`, `llapi12-console-refresh-experimental`, `llapi12-controller-profiles-experimental`, `llapitool`, `megacd_llapi`, `megadrive_llapi`, `memory-lab`, `memory_lab_v1.2_rc2_xds_dual_ram`, `memory_lab_v1.2_rc2_xsd_single_ram`, `mgl`, `mra`, `mt32-arm-test`, `n64-llapi12-rumble-experimental`, `n64_80mhz_llapi`, `n64_80mhz_llapi12_rumble_experimental`, `n64_llapi`, `n64_llapi12_rumble_experimental`, `neogeo_llapi`, `neogeo_turbo`, `nes_llapi`, `nes_llapi12_experimental`, `nes_llapi_experimental`, `ninjaku`, `ninjakun_llapi`, `normal`, `pacma`, `pacman_llapi`, `pinballactio`, `psx_llapi`, `readme`, `s32_ga`, `s32_ga2_ll`, `s32x_llapi`, `saturn_ds_llapi`, `saturn_llapi`, `scripts`, `segasys1_llapi`, `sgb_llapi`, `single`, `sms-20261204-f409f28d111e`, `sms_llapi`, `sms_llapi12_experimental`, `snes`, `snes_llapi`, `snesntt_llapi12_experimental`, `snesntt_llapi_experimental`, `soundfonts`, `source`, `sufami`, `superfamicom`, `supernes`, `supernintendo`, `tecmo_llapi`, `turbo`, `turbografx16_llapi`, `utilities`, `vectrex-20261205-04337001b0d7`, `vectrex_llapi12_experimental`