# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_SNAC+LLAPI Enhanced`.

## Controller Lab 1.1

**Compilation, simulation, all five timing categories and local installation
and migration checks passed.** The source is
[`4e80a346044b`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/4e80a346044b136647719af0756f32600198580b),
with [CI run 48071867893](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48071867893).
The [release record](.github/releases/Controller-Lab-1.1-20261208.md)
records the measured build results, exact package hashes and validation limits.

Controller Lab replaces the LLAPI Tool / LLAPI Laboratory names in the
application and OSD. The distribution workflow installs its single current core under
**SNAC+LLAPI Enhanced → Utilities → Controller Lab**, as
`Controller_Lab_20261208.rbf`. Legacy with Josh's rumble, Enhanced 1.2 and
Enhanced 1.3 EXP remain selectable independently for each port inside that
same core; Enhanced 1.2 is the default.

- LLAPI Auto guides follow accepted controller IDs. A new identity or observed
  reconnect expires the previous manual guide; intentional OSD, driver and
  firmware pauses preserve it.
- Button drawings light on press and clear on release. Additional bits remain
  visible in the 32-bit activity strip, and an unknown mapping uses an
  interactive raw diagram.
- USB always uses a generic two-stick diagram and Main's logical controls.
  Main does not provide controller identity or physical connection status to
  this core, so no USB brand or detected model is claimed.
- **Auto PSX-N64 test** starts On for LLAPI. Fresh reports spanning at least
  250 ms can request one bounded rumble exercise and show a notice per port.
  N64 requires a Rumble Pak. The notice reports a request, without claiming
  physical motor or accessory detection. USB rumble remains manual, and the
  OSD includes automatic-test Off and Stop controls.
  Stop on a port with no observed session no longer suppresses its next
  controller's first automatic test.
- The main dashboard retains both ports, raw inputs, axes, link counters,
  autofire and manual rumble tests. The included BlisSTer firmware helper
  defaults to check-only; loading the core does not flash firmware.

Download the manual SD-root package:
[Controller_Lab_MiSTer_20261208.zip](.github/releases/Controller_Lab_MiSTer_20261208.zip)
([SHA-256](.github/releases/Controller_Lab_MiSTer_20261208.zip.sha256)).
The periodic distribution workflow installs only the latest Controller Lab binary.
Previous Tool/Laboratory binaries and packages remain recoverable from git history.
Update All removes obsolete
files it manages when the Downloader's `allow_delete` setting permits RBF
deletion; manually copied older binaries need removal from the Utilities
folder. Other cores and settings are preserved.

See the [Portuguese user guide](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/README.pt.md),
[revision notes and simulated screen previews](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/blob/4e80a346044b136647719af0756f32600198580b/Utilities/LLAPI-Tool/docs/REVISION-1.1.md)
and [distribution package contract](.github/llapi_tool_package_README.md).
Physical MiSTer, controller, rumble and firmware-programming validation remains
pending. This revision does not add SNAC transactions, a 15 kHz test mode or a
GamerPro Advanced firmware image.

## Experimental controller profiles

See the [current controller coverage and SNES NTT variants](docs/LLAPI-Controller-Profiles-Catalog/README.pt.md) for the shared profiles, current menu names and experimental limitations.

## Experimental console refresh (LLAPI 1.2)

The reviewed SMS, ColecoVision, Astrocade, Vectrex and GX4000 refresh packages target `_SNAC+LLAPI Enhanced/_Experimental` and retain the existing classic and controller-profile builds.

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

`1943-l`, `1943-llapi-snac`, `20261209-41089ed65db3`, `arcade`, `arcade-contra-llapi-diag`, `arcade-cores`, `arcade-darius_llapi10`, `arcade-donkeykong`, `arcade-donkeykong_llapi10`, `arcade-iremm62`, `arcade-iremm72`, `arcade-iremm92`, `arcade-jt1942_llapi10`, `arcade-jt1942_llapi21`, `arcade-jt1943_llapi10`, `arcade-jt1943_llapi21`, `arcade-jt1943_llapi_snac_20261030_freebuttons`, `arcade-jt1944_llapi050`, `arcade-jt88game_llapi22`, `arcade-jtajax_llapi10`, `arcade-jtaliens_llapi10`, `arcade-jtaliens_llapi21`, `arcade-jtaltbeast_llapi21`, `arcade-jtarblst_llapi10`, `arcade-jtarblst_llapi21`, `arcade-jtbiocom_llapi10`, `arcade-jtblkout_llapi20`, `arcade-jtbombjack_llapi22`, `arcade-jtbtiger_llapi10`, `arcade-jtbubl_llapi10`, `arcade-jtcal50_llapi20`, `arcade-jtcastle_llapi10`, `arcade-jtcircus_llapi10`, `arcade-jtcommnd_llapi10`, `arcade-jtcomsc_llapi10`, `arcade-jtcontra_llapi22`, `arcade-jtcop_llapi20`, `arcade-jtcps15_llapi21`, `arcade-jtcps1_llapi21`, `arcade-jtcps2_llapi22`, `arcade-jtdd2_llapi10`, `arcade-jtdd_llapi10`, `arcade-jtddrbl_llapi20`, `arcade-jtexed_llapi10`, `arcade-jtflane_llapi10`, `arcade-jtflstory_llapi20`, `arcade-jtfround_llapi20`, `arcade-jtgae1_llapi20`, `arcade-jtgaiden_llapi10`, `arcade-jtgaiden_llapi21`, `arcade-jtgals_llapi10`, `arcade-jtgng_llapi10`, `arcade-jtgoldnaxe_llapi21`, `arcade-jtgrad3_llapi10`, `arcade-jtgunsmk_llapi10`, `arcade-jtkarnov_llapi10`, `arcade-jtkchamp_llapi20`, `arcade-jtkicker_llapi10`, `arcade-jtkiwi_llapi10`, `arcade-jtkiwi_llapi21`, `arcade-jtktiger_llapi22`, `arcade-jtkunio_llapi20`, `arcade-jtlabrun_llapi10`, `arcade-jtmidres_llapi20`, `arcade-jtmikie_llapi10`, `arcade-jtmx5k_llapi10`, `arcade-jtmzone_llapi22`, `arcade-jtnarc_llapi20`, `arcade-jtnemsis_llapi22`, `arcade-jtninja_llapi20`, `arcade-jtoutrun_llapi21`, `arcade-jtpaclan_llapi10`, `arcade-jtpang_llapi10`, `arcade-jtpang_llapi21`, `arcade-jtparoda_llapi10`, `arcade-jtparoda_llapi21`, `arcade-jtpinpon_llapi20`, `arcade-jtpktgal_llapi20`, `arcade-jtpole_llapi22`, `arcade-jtprmr_llapi22_test`, `arcade-jtrastan_llapi10`, `arcade-jtrastan_llapi21`, `arcade-jtriders_llapi10`, `arcade-jtriders_llapi21`, `arcade-jtroadf_llapi10`, `arcade-jtroadf_llapi21`, `arcade-jtroc_llapi10`, `arcade-jtroller_llapi22`, `arcade-jtrumble_llapi20`, `arcade-jts16_llapi21`, `arcade-jts16b_llapi22`, `arcade-jts16b_multi_llapi22`, `arcade-jts18_llapi21`, `arcade-jtsarms_llapi10`, `arcade-jtsbaskt_llapi10`, `arcade-jtsectnz_llapi10`, `arcade-jtsectnz_llapi21`, `arcade-jtsf_llapi20`, `arcade-jtshanon_llapi21`, `arcade-jtshouse_llapi21`, `arcade-jtsimson_llapi10`, `arcade-jtsimson_llapi21`, `arcade-jtskykid_llapi10`, `arcade-jtskykid_llapi21`, `arcade-jtslyspy_llapi10`, `arcade-jtthundr_llapi10`, `arcade-jtthundr_llapi21`, `arcade-jttmnt_llapi10`, `arcade-jttmnt_llapi21`, `arcade-jttoki_llapi21`, `arcade-jttora_llapi10`, `arcade-jttora_llapi21`, `arcade-jttrack_llapi10`, `arcade-jttrojan_llapi10`, `arcade-jttrojan_llapi21`, `arcade-jttwin16_llapi20`, `arcade-jtvigil_llapi10`, `arcade-jtvlfied_llapi10`, `arcade-jtwardnr_llapi10`, `arcade-jtwc_llapi20`, `arcade-jtwwfss_llapi20`, `arcade-jtyiear_llapi10`, `arcade-ninjakun`, `arcade-ninjakun_llapi10`, `arcade-pacman`, `arcade-pacman_llapi10`, `arcade-pinballaction_llapi10`, `arcade-s32_ga2_llapi10`, `arcade-s32_ga2_llapi10_exp`, `arcade-segasys1`, `arcade-tecmo`, `astrocade-20261205-a79af1abed3d`, `astrocade_llapi12_experimental`, `atari5200_llapi_experimental`, `atari7800_llapi`, `atari7800_llapi12_experimental`, `atari7800_llapi_experimental`, `atarilynx_llapi`, `colecovision-20261204-9b05aaf2e6b3`, `colecovision_llapi`, `colecovision_llapi12_experimental`, `colecovision_llapi_experimental`, `colecovision_upstream_llapi12_experimental`, `console`, `console-cores`, `contra-l`, `contra-llapi-diag`, `contra-llapi-snac`, `controller-lab`, `controller_lab`, `cores`, `dariu`, `docs`, `donkeykon`, `donkeykong_llapi`, `dual`, `evidence`, `experimental`, `firmware`, `gameboy_llapi`, `gba_accuracy_llapi`, `gba_llapi`, `gx4000-20261205-aef176024bf8`, `gx4000_llapi12_experimental`, `gx4000_llapi12_experimental_20261205`, `intv_llapi_experimental`, `iremm62_llapi`, `iremm72_llapi`, `iremm92_llapi`, `jaguar-llapi-experimental`, `jaguar_llapi_ds_experimental`, `jaguar_llapi_single_experimental`, `jt194`, `jt1943_llapi_snac_20261030_fr`, `jt1944`, `jt88gam`, `jtaja`, `jtalien`, `jtaliens_scontr`, `jtaltbeas`, `jtarbls`, `jtbioco`, `jtblkou`, `jtbombjac`, `jtbtige`, `jtbub`, `jtcal5`, `jtcastl`, `jtcawin`, `jtcircu`, `jtco`, `jtcommn`, `jtcoms`, `jtcontr`, `jtcps`, `jtcps1`, `jtd`, `jtdd`, `jtddrb`, `jtexe`, `jtffigh`, `jtflan`, `jtflstor`, `jtfroun`, `jtgae`, `jtgaide`, `jtgal`, `jtgn`, `jtgoldnax`, `jtgrad`, `jtgunsm`, `jtkarno`, `jtkcham`, `jtkicke`, `jtkiw`, `jtktige`, `jtkuni`, `jtlabru`, `jtmidre`, `jtmiki`, `jtmx5`, `jtmzon`, `jtnar`, `jtnemsi`, `jtninj`, `jtoutru`, `jtpacla`, `jtpan`, `jtparod`, `jtpinpo`, `jtpktga`, `jtpol`, `jtprmr_lla`, `jtpunis`, `jtrasta`, `jtrider`, `jtro`, `jtroad`, `jtrolle`, `jtrumbl`, `jts`, `jts1`, `jts16`, `jts16b_mult`, `jtsarm`, `jtsbask`, `jtsectn`, `jtshano`, `jtshous`, `jtsimso`, `jtsimson_vendett`, `jtskyki`, `jtslysp`, `jtthund`, `jttmn`, `jttok`, `jttor`, `jttrac`, `jttroja`, `jttwin1`, `jtvigi`, `jtvlfie`, `jtw`, `jtwardn`, `jtwwfs`, `jtyiea`, `llapi`, `llapi-controller-profiles-catalog`, `llapi-controller-profiles-experimental`, `llapi12-console-refresh-experimental`, `llapi12-controller-profiles-experimental`, `llapitool`, `megacd_llapi`, `megadrive_llapi`, `mgl`, `mra`, `n64-llapi12-rumble-experimental`, `n64_80mhz_llapi`, `n64_80mhz_llapi12_rumble_experimental`, `n64_llapi`, `n64_llapi12_rumble_experimental`, `neogeo_llapi`, `neogeo_turbo`, `nes_llapi`, `nes_llapi12_experimental`, `nes_llapi_experimental`, `ninjaku`, `ninjakun_llapi`, `normal`, `pacma`, `pacman_llapi`, `pinballactio`, `psx_llapi`, `readme`, `s32_ga`, `s32_ga2_ll`, `s32x_llapi`, `saturn_ds_llapi`, `saturn_llapi`, `scripts`, `segasys1_llapi`, `sgb_llapi`, `single`, `sms-20261204-f409f28d111e`, `sms_llapi`, `sms_llapi12_experimental`, `snacllapienhanced`, `snes`, `snes_llapi`, `snesntt_llapi12_experimental`, `snesntt_llapi_experimental`, `source`, `sufami`, `superfamicom`, `supernes`, `supernintendo`, `tecmo_llapi`, `turbo`, `turbografx16_llapi`, `utilities`, `vectrex-20261205-04337001b0d7`, `vectrex_llapi12_experimental`