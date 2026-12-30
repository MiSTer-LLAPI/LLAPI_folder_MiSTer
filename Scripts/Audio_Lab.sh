#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Explicit, standalone Audio Lab launch. Installing this file does not run it.
set -eu
ROOT=${AUDIO_LAB_ROOT:-/media/fat}
TMP=${AUDIO_LAB_TMP:-/tmp}
COMMAND=${AUDIO_LAB_COMMAND:-/dev/MiSTer_cmd}
RUNTIME="$ROOT/games/AudioLab"

fail() { printf 'Audio Lab: %s\n' "$*" >&2; exit 1; }
[[ -f "$RUNTIME/core.path" && ! -L "$RUNTIME/core.path" ]] || fail 'release information is missing; run Update All.'
IFS= read -r CORE_PATH < "$RUNTIME/core.path"
[[ "$CORE_PATH" =~ ^_Enhanced\ SNAC\+LLAPI/_Utilities/Audio_Lab_[0-9]{8}\.rbf$ ]] || fail 'invalid release path.'
[[ -f "$ROOT/$CORE_PATH" && ! -L "$ROOT/$CORE_PATH" ]] || fail 'the matching Audio Lab core is missing.'
[[ -f "$RUNTIME/audiolab" && -f "$RUNTIME/audio_lab_launch.sh" ]] || fail 'the Audio Lab player is missing.'
[[ -w "$COMMAND" ]] || fail 'MiSTer command interface is unavailable.'
# Detach before requesting a core switch so the Scripts console can close.
if [[ "${1:-}" != --launch ]]; then
    nohup bash "$ROOT/Scripts/Audio_Lab.sh" --launch >> "$TMP/audio_lab.log" 2>&1 < /dev/null &
    exit 0
fi
printf 'load_core %s\n' "$ROOT/$CORE_PATH" > "$COMMAND"
for (( attempt=0; attempt<100; attempt++ )); do
    current=$(cat "$TMP/CORENAME" 2>/dev/null || true)
    if [[ "$current" == AudioLab ]]; then
        exec bash "$RUNTIME/audio_lab_launch.sh"
    fi
    sleep 0.1
done
fail 'the core did not start within 10 seconds.'
