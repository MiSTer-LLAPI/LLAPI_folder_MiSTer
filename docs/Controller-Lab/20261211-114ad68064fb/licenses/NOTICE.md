# Controller Lab source credits

The standalone diagnostic core and its combined distribution are provided under
GPL-3.0-or-later. Individual files carrying MIT notices retain those permissions.
The Enhanced 1.2 driver at `../../rtl/llapi_enhanced.sv` remains unchanged and MIT licensed.
The separate 1.3 candidate retains the same MIT notices. The Legacy diagnostic
source is unchanged from Tool 0.2.

## Original LLAPI and Josh's N64 rumble

`reference/n64-pr1-7c36d1f-llapi.sv` is the verbatim source from
[N64_MiSTer pull request 1](https://github.com/MiSTer-LLAPI/N64_MiSTer/pull/1),
commit `7c36d1fbc2742741e54c7f9df9118b7465267579`, path `rtl/llapi.sv`.
The original Jamie Dickson MIT notice is retained. The test-specific copy in
`rtl/llapi_legacy_josh.sv` preserves Josh's `N64_RUMBLE` / command `0x1A`
behavior. Its named changes are deterministic diagnostic reset, passive event
outputs, a module rename and portable syntax. It is not a claim that the
instrumented source is byte-identical to the original.

## Controller artwork

The profile atlas introduced in Controller Lab 1.1.1 is original programmatically
drawn artwork. `controller_art.json`, `tools/generate_controller_art.py`,
`rtl/controller_art_pixels.mem`, `rtl/controller_art_metadata.hex` and the
generated catalogue header describe and reproduce these illustrations. The
generator, catalogue and original artwork carry MIT permissions; the complete
notice is retained in `reference/controller-art-LICENSE`. No external controller photographs or DeviceBuddy artwork
are incorporated. Physical controller shapes are illustrative references, not
claims of endorsement or successful hardware identification.

Earlier revisions adapted round, pill and arrow pixel masks in the schematic
renderer from MiSTer Addons / Porkchop's GPL-3.0 Reflex Adapt project:

- [Repository](https://github.com/misteraddons/Reflex-Adapt)
- Commit `269a145aed5a434a00832a18a85245c55160bb8e`
- Source `firmware/menu/oled_button_art.h`

Those schematic drawing functions were replaced by the original atlas in
1.1.1; this historical attribution is retained. The new atlas does not copy
those masks. Dashboard composition and the diagnostic font are original for
this core. The diagrams are guides, not photographs. The combined core's GPL
license is included as `LICENSE` in this directory.

## MiSTer system

The experimental native SNAC readers are original code with their own MIT
notices. Their protocol and pinout references, including the official MiSTer
console cores and dedicated adapter descriptions, are listed in
[docs/SNAC.md](docs/SNAC.md). Those references document factual interfaces;
third-party core or board-design licenses are not replaced by this project's
notices. No borrowed HDL is included merely by linking to its reference.

The reproducible build uses the official
[Template_MiSTer](https://github.com/MiSTer-devel/Template_MiSTer), pinned to
`d6324f239f43d3b357ddcd82326e10533e32af6e`. Its full license and source notices
are retained in each staged source archive. The build derives the Quartus 20
PLL manifest from the supplied Quartus 17 manifest, omitting only the unused
20 MHz template game PLL. A dedicated 50 MHz diagnostic PLL supplies the
clock required by the standard MiSTer video selectors. The system
HDMI/audio/configuration PLLs remain enabled.

## OSD preview font and formatting

The deterministic documentation renderer in `tools/render_osd_previews.py`
adapts option alignment and title drawing from MiSTer Main's `menu.cpp` and
`osd.cpp`. Its `reference/main-charfont.json` contains the unmodified character
bytes from [Main's character ROM](https://github.com/MiSTer-devel/Main_MiSTer/blob/dc83c6c3ad6204ce963789d603e4d60110944326/charrom.cpp),
file blob `a45411a70d3e8feb613f72ba992bbc8ce92cfd76`. The imported font and adapted
drawing rules retain Main's GPL-3.0 license; the included `LICENSE` supplies its
text. These assets generate documentation previews and are separate from the
original compact font used by the dashboard RTL. Full provenance and preview
limitations are recorded in [docs/OSD_PREVIEWS.md](docs/OSD_PREVIEWS.md).

## Controller identifiers

`profiles.json` records factual controller ID/name assignments, cross-checked
against the vendor documentation and the vendor-linked PadForge implementation
at commit `3195095b3aa5270ce809db5c5bd98bf6cc951bee`. No PadForge implementation is included in the controller-profile catalogue. Conflicting firmware IDs remain explicit in
the display; choosing a manual guide never claims automatic detection.

## Controller mapping facts and DeviceBuddy references

`controller_maps.json` contains original descriptions of factual button/axis
associations and cable families. Its per-map sources include:

- [DeviceBuddy controller layouts](https://github.com/ulao/DeviceBuddy/tree/ebebde02951e61784d5d69d52e54f45d07fdb6ca/controllers),
  commit `ebebde02951e61784d5d69d52e54f45d07fdb6ca`. All 40 layout filenames are
  accounted for as factual references. No DeviceBuddy source code, artwork,
  images or layout coordinates are included in this project.
- The [RetroArch autoconfig fork linked by the vendor](https://github.com/SteveFox1620/retroarch-joypad-autoconfig/tree/9eb9abc56a3a7098d8e8f332d0983c8469982cb0/dinput),
  commit `9eb9abc56a3a7098d8e8f332d0983c8469982cb0`, whose referenced files identify
  firmware v3.24. Only factual control associations are recorded.
- The [vendor global mapping table](https://docs.google.com/spreadsheets/d/1Bk3j5kaKfV1tOfzCq3GLKFsff027RdmwOuSfBLM3Ims/export?format=csv),
  SHA-256 `c1e6dc6fca384ba41778ec0550f4cdb50709c3a15bf334048b74dc4532295a20`.
- The existing [shared LLAPI controller-profile documentation](https://github.com/MiSTer-LLAPI/SNES_MiSTer/blob/5ab70f6d6a86ef5614d9fa6147847639dc31c4d0/llapi/CONTROLLER_PROFILES.md),
  commit `5ab70f6d6a86ef5614d9fa6147847639dc31c4d0`, used to cross-check the keypad
  families including SNES NTT ID47.

The JSON descriptions, the generator in `tools/generate_controller_maps.py`
and the resulting passive RTL are original work carrying their own MIT notices.
Source disagreements remain documented; a guide is not a hardware validation or
an automatic identification of an adapter's firmware. Historical USB guide
names remain in the reference catalogue; the active USB display uses the
generic MiSTer Main/J1 logical mapping and does not reuse native DeviceBuddy
HID offsets. See
[the coverage report](docs/CABLE_PROFILE_COVERAGE.md) for the complete matrix,
pinning details and unknown fields. The separate firmware updater includes a
pinned vendor image with its own provenance and license boundary.

## Build gate

The multicorner timing-report reader is adapted from this organization's
N64 LLAPI build tooling. It requires finite, nonnegative setup, hold, recovery,
removal and minimum pulse width evidence for every reported operating corner.

## BlisSTer firmware companion

`rtl/bu_link.sv` and `rtl/bu_uart.sv` are unchanged from the prepared BlisSTer
Updater source at commit `dc186e4a736ef28dc7af6c59814260fc1d6555ed`. The helper
and installer are adapted for the shared service and Controller Lab installation.
Their GPL-3.0-or-later notices, original source reference, USB programmer
sources/notices and vendor firmware provenance are retained under `firmware/`.
See [firmware/NOTICE.md](firmware/NOTICE.md). The firmware image is not relicensed
as GPL and is not modified. No physical flashing claim follows from inclusion.
