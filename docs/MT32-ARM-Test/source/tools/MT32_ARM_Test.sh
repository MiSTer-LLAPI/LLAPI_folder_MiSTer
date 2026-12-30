#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Standalone, offline test. No core switch, device writes or network access.
set -eu
export LC_ALL=C
ROOT=${AUDIO_LAB_ROOT:-/media/fat}
BASE="$ROOT/games/AudioLab"
TEST="$BASE/MT32-ARM-Test"
PROBE="$TEST/mt32-arm-test"
ROM="$ROOT/linux/mt32-rom-data"
SONGS="$BASE/Classics Vol 1/09 Sierra MT-32"
fail() { printf '%s\n' "$*" >&2; exit 1; }
printf '%s\n' 'Audio Lab  //  MT-32 ARM Test  //  Experimental'
[[ -f "$PROBE" && ! -L "$PROBE" ]] || fail 'Missing ARM executable in games/AudioLab/MT32-ARM-Test.'
[[ -x "$PROBE" ]] || chmod +x "$PROBE" || fail 'Cannot execute the ARM test.'
shopt -s nullglob nocaseglob nocasematch
files=("$SONGS"/*.mid)
# Original demonstration is a fallback.
if (( ${#files[@]} == 0 )); then
    [[ -f "$BASE/Demos/Photon Drift.mid" ]] || fail 'Missing MIDI test file.'
    files=("$BASE/Demos/Photon Drift.mid")
    printf '%s\n' 'Using original Photon Drift MIDI (basic diagnostic, not native MT-32 soundtrack).'
fi
controls=('' "$ROM"/MT32_CONTROL.ROM*)
samples=('' "$ROM"/MT32_PCM.ROM*)
# Only the exact filenames are supported. Ignore backup files and duplicates.
find_rom() {
    local expected=$1 file name picked=''
    shift
    for file in "$@"; do
        name=${file##*/}
        [[ -f "$file" && "$name" == "$expected" ]] || continue
        [[ -z "$picked" ]] || return 1
        picked=$file
    done
    printf '%s' "$picked"
}
control=$(find_rom MT32_CONTROL.ROM "${controls[@]}") || fail 'Duplicate Control ROM.'
pcm=$(find_rom MT32_PCM.ROM "${samples[@]}") || fail 'Duplicate PCM ROM.'
for song in "${files[@]}"; do
    printf '\n%s\n' "${song##*/}"
    "$PROBE" --dry-run "$song" || fail 'MIDI or initialization check failed.'
done
if [[ -z "$control" || -z "$pcm" ]]; then
    printf '\n%s\n' 'MIDI checks passed. No audio rendered.' \
        'For synthesis, supply your own MT32_CONTROL.ROM and MT32_PCM.ROM in' "$ROM"
    exit 0
fi
# Limit the first run to a single 60-second WAV (about 10.6 MB).
out=$(mktemp -d "$TEST/run-XXXXXX") || fail 'Cannot create a new results directory.'
printf '\n%s\n' 'Rendering the first minute of the first song to a WAV file.'
if ! "$PROBE" "${files[0]}" "$control" "$pcm" 60 "$out/preview.wav" >"$out/report.txt" 2>&1; then
    cat "$out/report.txt"
    fail 'Render failed. Discard any partial WAV.'
fi
cat "$out/report.txt"
printf '\n%s\n' 'Results saved in' "$out"
printf '%s\n' 'Play preview.wav on a computer. Live MiSTer playback remains untested.'
