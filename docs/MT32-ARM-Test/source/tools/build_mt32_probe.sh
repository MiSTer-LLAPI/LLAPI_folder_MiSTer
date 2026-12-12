#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Run from repository root. Point MUNT at a local checkout of Munt 2.8.4.
set -eu
: "${MUNT:?Set MUNT to the Munt source directory}"
CC=${CC:-arm-linux-gnueabihf-gcc}
CXX=${CXX:-arm-linux-gnueabihf-g++}
STRIP=${STRIP:-arm-linux-gnueabihf-strip}
D="$PWD/build/mt32-arm-test"
mkdir -p "$D"
flags=(-O3 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard)
cmake_flags=()
if [[ -n "${ARM_SYSROOT:-}" ]]; then
    cmake_flags+=("-DCMAKE_SYSROOT=$ARM_SYSROOT")
    flags+=("--sysroot=$ARM_SYSROOT")
fi
cmake -S "$MUNT/mt32emu" -B "$D/munt" "${cmake_flags[@]}" \
    -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=arm -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER="$CC" -DCMAKE_CXX_COMPILER="$CXX" \
    -DCMAKE_C_FLAGS="${flags[*]}" -DCMAKE_CXX_FLAGS="${flags[*]}" \
    -DCMAKE_EXE_LINKER_FLAGS=-static -DCMAKE_INSTALL_PREFIX="$D/prefix" \
    -Dlibmt32emu_SHARED=OFF -Dlibmt32emu_BUILD_TESTING=OFF -Dlibmt32emu_WITH_INTERNAL_RESAMPLER=ON
cmake --build "$D/munt" -j4
cmake --install "$D/munt"
"$CC" "${flags[@]}" -std=gnu11 -Wall -Wextra -Inative/player/src -I"$D/prefix/include" \
    -c tools/mt32_arm_probe.c -o "$D/probe.o"
"$CC" "${flags[@]}" -std=gnu11 -Wall -Wextra -Inative/player/src \
    -c native/player/src/midifile.c -o "$D/midi.o"
"$CXX" "${flags[@]}" -static -o "$D/probe" "$D/probe.o" "$D/midi.o" \
    "$D/prefix/lib/libmt32emu.a" -lm -lpthread
"$STRIP" -o "$D/mt32-arm-test" "$D/probe"
printf '%s\n' "$D/mt32-arm-test"
