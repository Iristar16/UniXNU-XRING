#!/bin/bash
# Use a fresh user directory containing only the two extracted sources.
set -eu
test "$(id -u)" -ne 0
case "$PWD/" in "$HOME"/*/) ;; *) exit 2 ;; esac
for dir in build prefix config; do test ! -e "$dir"; done
check_tree() {
    PYTHONPATH="$(dirname "$0")/../2q" python3 -B - "$1" "$2" <<'PY'
import sys
from tree_check import Path, tree_id, require
require(tree_id(Path(sys.argv[1])) == sys.argv[2], "dependency tree mismatch")
PY
}
check_tree dispatch 553e9c4fae0b935efbb1bde1078f58fa1bf4d38a
check_tree tools c9c6ec828844995ca87175e302e053ce44815f84
bin=$(llvm-config --bindir)
export CC="$bin/clang" CXX="$bin/clang++"
flags=""
if "$CC" -Werror=unknown-warning-option -Wno-error=unused-but-set-global -x c -fsyntax-only - </dev/null; then
    flags=-Wno-error=unused-but-set-global
fi
base="$PWD/prefix"
lib="$base/libdispatch"
cmake -G Ninja -S dispatch -B build -DCMAKE_BUILD_TYPE=Release \
    "-DCMAKE_C_FLAGS=$flags" "-DCMAKE_INSTALL_PREFIX=$lib" -DCMAKE_INSTALL_LIBDIR=lib
ninja -C build -j2 install
test -f "$lib/lib/libdispatch.so"
test -f "$lib/lib/libBlocksRuntime.so"
mkdir config
cd config
../tools/cctools/configure --prefix="$base" --target=arm64-apple-darwin --program-prefix= \
    --disable-lto-support --with-libdispatch="$lib" --with-libblocksruntime="$lib"
test -s Makefile
