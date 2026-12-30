#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
if ! command -v python3 >/dev/null 2>&1; then
    echo "Controller Lab firmware support requires Python 3.9 or newer on MiSTer."
    exit 1
fi
python3 /media/fat/LLAPITool/Firmware/install.py "$@"
