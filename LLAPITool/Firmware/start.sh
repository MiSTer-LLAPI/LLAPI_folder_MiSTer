#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# The installed startup entry always uses check-only mode. An engineering
# bench session may launch this script with --enable-flash after stopping
# the check-only helper when no operation is active.
set -eu
case "${1:-}" in
    "") ;;
    --enable-flash) ;;
    *) echo "Usage: $0 [--enable-flash]" >&2; exit 2 ;;
esac
[ "$#" -le 1 ] || exit 2
BASE=/media/fat/LLAPITool/Firmware
command -v python3 >/dev/null 2>&1 || exit 1
exec python3 "$BASE/host/blisster_updater.py" --serve \
    --package-dir "$BASE/package" --log "$BASE/logs/helper.log" "$@"
