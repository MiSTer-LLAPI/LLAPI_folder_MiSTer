#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Only attaches to AudioLab; no firmware, downloaded ports or startup changes.
set -u
ROOT=${AUDIO_LAB_ROOT:-/media/fat}
TMP=${AUDIO_LAB_TMP:-/tmp}
COMMAND=${AUDIO_LAB_COMMAND:-/dev/MiSTer_cmd}
RUNTIME="$ROOT/games/AudioLab"
APP="$RUNTIME/audiolab"
APP_PID=
current_core() { cat "$TMP/CORENAME" 2>/dev/null || true; }
fail() { printf 'Audio Lab: %s\n' "$*" >&2; exit 1; }
command -v flock >/dev/null || fail 'flock is required by the launcher.'
mkdir -p "$TMP"
exec 9>"$TMP/audio_lab_app.lock"
flock -n 9 || exit 0
[[ $(current_core) == AudioLab ]] || exit 0
[[ -f "$APP" && ! -L "$APP" ]] || fail 'player executable is missing.'
[[ -x "$APP" ]] || chmod +x "$APP" || fail 'player is not executable.'
cd "$RUNTIME" || exit 1
export MISTER_HYBRID_CORE=AudioLab
export MISTER_HYBRID_JN=A,B,X,Y,L,R,Select,Start
export MISTER_HYBRID_SOUNDFONTS=${MISTER_HYBRID_SOUNDFONTS:-"$RUNTIME/SoundFonts"}
export AUDIO_LAB_HOME="$RUNTIME"
mkdir -p "$RUNTIME/SoundFonts" || fail 'cannot create the SoundFonts folder.'

# Allow the FPGA to settle before mapping DDR3. On the MiSTer the two
# Hybrid worker threads need both CPUs, as in the original port launcher.
sleep 1
runner=()
if [[ "$ROOT" == /media/fat ]] && command -v nice >/dev/null && command -v taskset >/dev/null; then
    runner=(nice -n -20 taskset 0x03)
fi

stop_app() {
    [[ -n "$APP_PID" ]] || return 0
    if kill -0 "$APP_PID" 2>/dev/null; then
        kill -TERM "$APP_PID" 2>/dev/null || true
        for (( n=0; n<30; n++ )); do
            kill -0 "$APP_PID" 2>/dev/null || break
            sleep 0.1
        done
        kill -0 "$APP_PID" 2>/dev/null && kill -KILL "$APP_PID" 2>/dev/null || true
    fi
    wait "$APP_PID" 2>/dev/null || true
    APP_PID=
}
trap 'stop_app' EXIT
trap 'exit 0' TERM INT HUP

# The host can restart after an OSD reset. Exit 43 is the documented
# Hybrid request to attach again; ordinary errors are never restart loops.
while [[ $(current_core) == AudioLab ]]; do
    "${runner[@]}" "$APP" &
    APP_PID=$!
    while kill -0 "$APP_PID" 2>/dev/null; do
        if [[ $(current_core) != AudioLab ]]; then
            stop_app
            exit 0
        fi
        sleep 0.2
    done
    wait "$APP_PID"
    result=$?
    APP_PID=
    [[ $(current_core) == AudioLab ]] || exit 0
    unset MISTER_HYBRID_RESET
    case "$result" in
        42) continue ;;            # return to the game picker
        43) sleep 1; continue ;;   # FPGA reloaded
        44) export MISTER_HYBRID_RESET=1; continue ;; # OSD reset
    esac
    if [[ "$result" == 0 && -w "$COMMAND" && -f "$ROOT/menu.rbf" ]]; then
        printf 'load_core %s/menu.rbf\n' "$ROOT" > "$COMMAND"
    elif [[ "$result" != 0 ]]; then
        printf 'Audio Lab stopped (exit %s). Reload the core to retry.\n' "$result" >&2
    fi
    exit "$result"
done
