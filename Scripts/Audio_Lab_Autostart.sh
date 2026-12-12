#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Optional AudioLab-only watcher. Selecting this script explicitly enables it.
# No other core, launch service or user setting is managed by this script.
set -u
ROOT=${AUDIO_LAB_ROOT:-/media/fat}
TMP=${AUDIO_LAB_TMP:-/tmp}
SELF="$ROOT/Scripts/Audio_Lab_Autostart.sh"
LAUNCH="$ROOT/games/AudioLab/audio_lab_launch.sh"
STARTUP="$ROOT/linux/user-startup.sh"
PIDFILE="$TMP/audio_lab_watcher.pid"
LOG="$TMP/audio_lab.log"
BEGIN='# BEGIN AUDIO LAB AUTOSTART'
END='# END AUDIO LAB AUTOSTART'
CHILD=

fail() { printf 'Audio Lab: %s\n' "$*" >&2; exit 1; }
log() { printf '%s %s\n' "$(date '+%H:%M:%S')" "$*" >> "$LOG"; }
proc_start() { awk '{print $22}' "/proc/$1/stat" 2>/dev/null; }
watcher_pid() {
    local pid born actual
    [[ -r "$PIDFILE" ]] || return 1
    read -r pid born < "$PIDFILE" || return 1
    [[ "$pid" =~ ^[0-9]+$ && "$born" =~ ^[0-9]+$ ]] || return 1
    actual=$(proc_start "$pid")
    [[ "$actual" == "$born" ]] || return 1
    tr '\0' '\n' < "/proc/$pid/cmdline" 2>/dev/null | grep -Fxq "$SELF" || return 1
    printf '%s\n' "$pid"
}
stop_child() {
    [[ -n "$CHILD" ]] || return 0
    kill -TERM "$CHILD" 2>/dev/null || true
    wait "$CHILD" 2>/dev/null || true
    CHILD=
}
cleanup() {
    stop_child
    local pid born
    read -r pid born < "$PIDFILE" 2>/dev/null || pid=
    [[ "$pid" != "$$" ]] || rm -f "$PIDFILE"
}
daemon() {
    command -v flock >/dev/null || fail 'flock is required by the watcher.'
    mkdir -p "$TMP"
    exec 8>"$TMP/audio_lab_watcher.lock"
    flock -n 8 || return 0
    printf '%s %s\n' "$$" "$(proc_start $$)" > "$PIDFILE"
    trap cleanup EXIT
    trap 'exit 0' TERM INT HUP
    local previous= event current stamp
    log 'Audio Lab watcher started.'
    while :; do
        current=$(cat "$TMP/CORENAME" 2>/dev/null || true)
        stamp=$(stat -c '%y:%i' "$TMP/CORENAME" 2>/dev/null || true)
        event="$current:$stamp"
        if [[ "$current" != AudioLab ]]; then
            stop_child
        elif [[ "$event" != "$previous" ]]; then
            if [[ -z "$CHILD" ]] || ! kill -0 "$CHILD" 2>/dev/null; then
                [[ -z "$CHILD" ]] || wait "$CHILD" 2>/dev/null || true
                CHILD=
                if [[ ! -e "$TMP/audio_lab_nolaunch" ]]; then
                    bash "$LAUNCH" >> "$LOG" 2>&1 < /dev/null 8>&- &
                    CHILD=$!
                fi
            fi
        fi
        previous="$event"
        sleep 0.5
    done
}
start() {
    [[ -f "$LAUNCH" && -f "$ROOT/games/AudioLab/audiolab" ]] || fail 'install the Audio Lab player first.'
    watcher_pid >/dev/null && return 0
    mkdir -p "$TMP"
    nohup bash "$SELF" daemon >> "$LOG" 2>&1 < /dev/null 7>&- &
    for (( n=0; n<20; n++ )); do
        watcher_pid >/dev/null && return 0
        sleep 0.1
    done
    fail "watcher did not start; see $LOG."
}
stop() {
    local pid current
    pid=$(watcher_pid) || return 0
    kill -TERM "$pid" 2>/dev/null || true
    for (( n=0; n<40; n++ )); do
        current=$(watcher_pid) || return 0
        [[ "$current" == "$pid" ]] || return 0
        sleep 0.1
    done
    current=$(watcher_pid) || return 0
    [[ "$current" != "$pid" ]] || kill -KILL "$pid" 2>/dev/null || true
}
startup_change() {
    local mode=$1 begins ends temp quoted_self
    [[ "$ROOT" != *$'\n'* && "$ROOT" != *$'\r'* ]] || fail 'invalid SD path.'
    [[ ! -L "$STARTUP" && ! -L "$ROOT/linux" ]] || fail 'startup path is a symbolic link.'
    mkdir -p "$ROOT/linux" "$TMP"
    exec 7>"$TMP/audio_lab_startup.lock"
    flock 7 || fail 'cannot lock startup settings.'
    begins=$(grep -Fxc "$BEGIN" "$STARTUP" 2>/dev/null || true)
    ends=$(grep -Fxc "$END" "$STARTUP" 2>/dev/null || true)
    begins=${begins:-0}; ends=${ends:-0}
    [[ "$begins" == "$ends" && "$begins" -le 1 ]] || fail 'managed startup markers are incomplete; original preserved.'
    if [[ "$begins" == 1 ]]; then
        awk -v begin="$BEGIN" -v end="$END" '
          $0==begin { if(inside || done) exit 1; inside=1; next }
          $0==end { if(!inside) exit 1; inside=0; done=1; next }
          END { if(inside) exit 1 }
        ' "$STARTUP" || fail 'managed startup block is malformed; original preserved.'
    fi
    [[ "$mode" != enable || "$begins" != 1 ]] || { exec 7>&-; return 0; }
    [[ "$mode" != disable || "$begins" != 0 ]] || { exec 7>&-; return 0; }
    temp=$(mktemp "$ROOT/linux/.audio-lab-startup.XXXXXX") || fail 'cannot prepare startup settings.'
    if [[ -f "$STARTUP" ]]; then
        cp -p "$STARTUP" "$STARTUP.audio-lab-backup.$(date +%Y%m%d%H%M%S).$$" || { rm -f "$temp"; fail 'cannot back up startup settings.'; }
        awk -v begin="$BEGIN" -v end="$END" '$0==begin{inside=1;next} $0==end{inside=0;next} !inside{print}' "$STARTUP" > "$temp"
    else
        printf '#!/bin/sh\n' > "$temp"
    fi
    if [[ "$mode" == enable ]]; then
        quoted_self=${SELF//\'/\'\\\'\'}
        printf "\n%s\nif [ -f '%s' ]; then\n" "$BEGIN" "$quoted_self" >> "$temp"
        printf '%s\n' '    case "${1:-start}" in' >> "$temp"
        printf "        stop) bash '%s' stop ;;\n        start|restart) bash '%s' start ;;\n" "$quoted_self" "$quoted_self" >> "$temp"
        printf '    esac\nfi\n%s\n' "$END" >> "$temp"
    fi
    bash -n "$temp" || { rm -f "$temp"; fail 'startup syntax check failed; original preserved.'; }
    chmod +x "$temp"
    mv -f "$temp" "$STARTUP" || fail 'could not update startup settings.'
    exec 7>&-
}
case "${1:-enable}" in
    enable) startup_change enable; start; printf 'Audio Lab autostart enabled. Select the Audio Lab core from Utilities.\n' ;;
    disable) startup_change disable; stop; printf 'Audio Lab autostart disabled. Standalone launch remains available.\n' ;;
    start) start ;;
    stop) stop ;;
    daemon) daemon ;;
    status)
        if watcher_pid >/dev/null; then printf 'Audio Lab watcher: running\n'; else printf 'Audio Lab watcher: stopped\n'; fi
        if grep -Fqx "$BEGIN" "$STARTUP" 2>/dev/null; then printf 'Start at boot: enabled\n'; else printf 'Start at boot: disabled\n'; fi ;;
    *) fail 'use enable, disable, start, stop or status.' ;;
esac
