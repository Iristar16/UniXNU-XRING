#!/bin/bash
# Run from the configured 2W workspace. No installation step.
set -eu
test "$(id -u)" -ne 0
case "$PWD/" in "$HOME"/*/) ;; *) exit 2 ;; esac
test -f config/Makefile
test -f prefix/libdispatch/lib/libdispatch.so
test -f prefix/libdispatch/lib/libBlocksRuntime.so
for sub in libstuff libmacho ar misc ld64/src/3rd ld64/src/mach_o ld64/src/ld; do
    echo "building $sub"
    if [ "$sub" = misc ]; then
        make -C config/misc -j2 PROGRAM_PREFIX= nm libtool ranlib lipo
    else
        make -C "config/$sub" -j2 PROGRAM_PREFIX=
    fi
done
for tool in ar/ar misc/nm misc/libtool misc/ranlib misc/lipo ld64/src/ld/ld; do
    test -x "config/$tool"
done
