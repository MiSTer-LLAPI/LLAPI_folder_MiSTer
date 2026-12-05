# LLAPI Folder

This repository distributes classic MiSTer-LLAPI cores in `_LLAPI` and Enhanced cores in `_SNAC+LLAPI Enhanced`.

## Experimental controller profiles

See the [current controller coverage and SNES NTT variants](docs/LLAPI-Controller-Profiles-Catalog/README.pt.md) for the shared profiles, current menu names and experimental limitations.

## Experimental console refresh (LLAPI 1.2)

The reviewed SMS, ColecoVision and Astrocade refresh packages target `_SNAC+LLAPI Enhanced/_Experimental` and retain the existing classic and controller-profile builds.

| Core | Experimental menu file | Reviewed source and build |
| --- | --- | --- |
| SMS | `SMS_LLAPI12_Experimental_20261204.rbf` | [Source b61fec67](https://github.com/MiSTer-LLAPI/SMS_MiSTer/commit/b61fec67b3fb359f96d1980230220e3f63658da4), [run 47425547408](https://github.com/MiSTer-LLAPI/SMS_MiSTer/actions/runs/47425547408) |
| ColecoVision | `ColecoVision_Upstream_LLAPI12_Experimental_20261204.rbf` | [Source 1525e351](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/commit/1525e35196f2dfbcb25159abe736af930f2d9dd1), [run 47428811699](https://github.com/MiSTer-LLAPI/ColecoVision_MiSTer/actions/runs/47428811699) |
| Astrocade | `Astrocade_LLAPI12_Experimental_20261205.rbf` | [Source 8eb049ed](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/commit/8eb049ed4a7aebf7331dc04c85e9e5c8906ca1d0), [run 47446201549](https://github.com/MiSTer-LLAPI/Astrocade_MiSTer/actions/runs/47446201549) |

All three passed compilation and the five timing categories with Quartus 17.0.2 Build 602 Lite Edition. Physical CDC and hardware validation remain pending; no build is declared stable. The [package contract and original evidence](.github/console_refresh_README.pt.md) document the exact upstream revisions, source hashes, reports and limitations.

#### List of Tags that you may use with the Downloader and the 'Custom Download Filters' feature.

ALL_TAGS_GO_HERE