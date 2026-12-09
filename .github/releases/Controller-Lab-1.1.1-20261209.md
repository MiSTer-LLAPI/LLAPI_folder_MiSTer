# Controller Lab 1.1.1 — 9 December 2026

**Published in Update All.** Simulation, diagram
synthesis and the complete FPGA build passed in
[CI run 48258382272](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/actions/runs/48258382272)
for source
[`41089ed65db38fa9b6977198ce5862eeb06f6c1d`](https://github.com/MiSTer-LLAPI/BlisSTer-LLAPI-Enhanced/commit/41089ed65db38fa9b6977198ce5862eeb06f6c1d).
The original compiler and multicorner timing evidence qualified these exact
bytes. [Distribution run 48270226441](https://github.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/actions/runs/48270226441)
completed successfully on **9 December 2026 at 09:26:43 Lisbon time (UTC)**.
Read-only remote verification finished at **09:27:19**, with **23/23 checks
passed**: the active catalogue contains only the new Controller Lab entry,
its pinned-commit RBF matches the qualified binary, and the published manual
ZIP matches its recorded hash. Physical hardware validation remains pending.

## What changed

The native illustrations now use **rounded casings, simpler surfaces and
discreet contours**. SNES, Mega Drive 3/6-button, PlayStation/DualShock, Saturn,
Nintendo 64 and GameCube have revised curves and grips, including their related
variants. The common finishing pass covers all 83 illustrations.

Against baseline `43baf2cf76aec7044f2bab724d018a70b2ee937f`, every live-zone mask,
ordered control binding, axis descriptor and resting control RGB value is
unchanged. The atlas still contains **84 slots, 83 illustrations, 160 × 64
pixels per slot and five bits per pixel**; metadata capacity is also unchanged.
Curves are rasterized by the generator, with no new runtime curve computation.
The enlarged previews retain the visible pixels of the native resolution.

Revision 1.1.1 also includes the experimental native SNAC readers and explicit
adapter/port choices. LLAPI distinguishes BlisSTer 2P from GPA Advanced 1P;
classic SNAC supports an explicit single-port selection. Unavailable native P2
is shaded and its stale controls and tests are suppressed, while a USB source
can remain independent. Legacy + Josh, Enhanced 1.2 and Enhanced 1.3 EXP remain
available inside the same core. The 83 pictures do not imply 83 implemented
SNAC protocols or physical compatibility certification.

## Files and identity

The original CI binary is `Controller_Lab_41089ed65db3.rbf`. Its installation
path is:

```text
_SNAC+LLAPI Enhanced/_Utilities/Controller_Lab_20261209.rbf
```

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Controller_Lab_20261209.rbf` | 4,300,492 | `b3d552a4fe94609094540fc79c749b5343173d522d4114332d72ea71abbf4d7e` |
| [Update All package](../Controller-Lab-20261209.zip) | 5,679,323 | `e3b7fde8074edb9e51aaeaf112ba74bea96fb0569b6c8fa8f735229dc40e0473` |
| [Manual SD-root package](Controller_Lab_MiSTer_20261209.zip) | 5,688,728 | `bf8bdee90380f2fea466e0c5774d929bba5f3c74103e1b5b96a3bb1213c89ac4` |

Both ZIPs contain the same one RBF and retain version **1.1.1**, the exact source
identity, matching sources, licences and original build evidence. The channel
is `controller_lab`, manifest schema 3. Installed evidence belongs under
`docs/Controller-Lab/20261209-41089ed65db3/`.

## Verification and limits

The [release validation record](Controller-Lab-1.1.1-20261209.validation.json)
records independent parsing of the original timing report, source-archive
verification, package integrity, migration from 1.1 to 1.1.1, idempotent
installation and all **33 packager tests**. Source CI passed simulation,
diagram synthesis and FPGA compilation for the commit linked above.

The artwork's earlier local checks additionally covered 2,328 selection checks,
2,686 palette RGB checks across all 83 illustrations, 114 axis checks and 715
SNAC-art checks across 13 selections. Full video and adapter-transition tests
passed, as did rendering from the real staged project without the repository
simulation-path macro. Frame preparation remained 233 clocks. These local
results and synthetic RTL captures are retained in the source documentation.

The verified installer writes the replacement RBF before removing recognized
dated predecessors. Update All removes obsolete managed RBFs when its deletion
policy permits; extracting the manual ZIP cannot remove old manually copied
files. Keep other cores and user settings intact.

**Physical MiSTer, adapter, controller, rumble and firmware-programming tests
remain pending.** Loading or installing the core does not flash firmware. The
BlisSTer companion retains its check-only default and separate explicit
flashing procedure. FPGA timing and simulated highlights do not establish
physical button-to-screen latency or confirm motor movement.
