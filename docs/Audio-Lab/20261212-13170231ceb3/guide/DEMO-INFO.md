# Demo Info — next Audio Lab candidate (2026-12-11)

User requirements: original demo screenshots and descriptions linked to the track; MOD, MIDI and planned SID support; expand Classics with Dr. Awesome, Crusaders, Enigma and Alcatraz Odyssey (confirmed by the user).

The experimental source adds an offline sixth page, F7 / Demo Info, without changing the existing F6 motion shortcut. The controller's SELECT cycles pages; A pauses/resumes, B returns to Player, L/R change track, X toggles PT/EN. Existing playback and EQ are not modified by the info page.

For a track called `Song.mod`, create `Song.mod.demo.txt` and optionally `Song.mod.demo.a8` next to it. A folder dedicated to one production may instead use `demo.txt` and `demo.a8`. Track metadata has priority. The sidecars use ASCII (current font), with one key=value per line:
```
title=Odyssey
group=Alcatraz
music=Greg
year=1991
platform=Amiga OCS/ECS
event=1st / The Party 1991
description=Five-disk space adventure told through 3D scenes.
description_pt=Aventura espacial em cinco disquetes, com cenas 3D.
source=demozoo.org/productions/1910/
image_credit=Original demo / Alcatraz
```

Generate offline artwork from a locally supplied image with permission to use:
```sh
python3 -m pip install Pillow # in a virtual environment
python3 tools/convert_demo_art.py screenshot.png Song.mod.demo.a8
```
The converter preserves aspect ratio, fits the screenshot to 320x240, and uses up to 128 adaptive colors. The binary loader accepts only the exact ALD1 format, rejects bad indices and missing or oversized sidecars, and does not fetch files on the network. The artwork palette occupies only entries 128–255, preserving UI colors. Missing metadata or images are shown as unavailable. Archive-embedded songs are not yet associated. No third-party artwork or songs are included in this branch.

## Curated sources for personal collection

- Odyssey, Alcatraz, 1991, Greg, six documented soundtrack parts: https://demozoo.org/productions/1910/
- Enigma, Phenomena, 1991, Firefox & Tip, Hyperbased: https://demozoo.org/productions/143/ — existing Classics Vol. 1 track.
- Dr. Awesome and Crusaders: https://demozoo.org/sceners/3915/ and https://demozoo.org/groups/12/ — prioritize Sweet Music and New World Man, In Jeopardy, Get The Funk, and Fleshbrain tracks from that musicdisk. Verify exact soundtrack and credits per track before packaging.
- Planned C64 SID playback: https://github.com/libsidplayfp/libsidplayfp ; HVSC/STIL metadata https://www.hvsc.c64.org/ . Investigate PSID/RSID, subtunes, 6581/8580, PAL/NTSC, and CPU budget; do not advertise SID support until playback and tests pass.

Status: loader tests and UI syntax check pass on Mac. ARM build and UI integration/hardware tests remain pending. No new Update All distribution. Existing 0.2.0 experimental remains unchanged.
