#!/bin/bash
# Arguments are absolute paths to the 2W workspace, 3I job and new build root.
set -eu
test "$(id -u)" != 0
old=$1
job=$2
out=$3
case "$out/" in "$HOME"/*/) ;; *) exit 2 ;; esac
mkdir "$out"
exec >"$out/build.log" 2>&1
trap 'echo "$?" >"$out/exit-code"' EXIT
PYTHONPATH="$(dirname "$0")/../2q" python3 -B - "$old/tools" <<'PY'
import sys
from tree_check import Path, tree_id, require
require(tree_id(Path(sys.argv[1])) == "c9c6ec828844995ca87175e302e053ce44815f84", "source tree")
PY
cd "$out"
mkdir tapi config
ln -s "$job/source/apple-libtapi-2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/include" tapi/include
ln -s "$job/build/lib" tapi/lib
gen="$job/build/tools/clang/tools/tapi/include"
echo "48ae66240a928e8e5d188d13229d8466c5411ab78daad84b23831c5732329a81  $gen/tapi/Version.inc" | sha256sum -c -
echo "5ae3f998621fc08fc2b31f9ec9605272fc99f71fe5824bc44fd7c4c000fcf457  tapi/lib/libtapi.so" | sha256sum -c -
bin=$(llvm-config --bindir)
export CC="$bin/clang" CXX="$bin/clang++" CPPFLAGS="-I$gen" CXXFLAGS="-O3 -I$gen"
lib="$old/prefix/libdispatch"
cd config
"$old/tools/cctools/configure" --prefix="$out/prefix" --target=arm64-apple-darwin \
    --program-prefix= --disable-lto-support --with-libdispatch="$lib" \
    --with-libblocksruntime="$lib" --enable-tapi-support --with-libtapi="$out/tapi"
grep -x cctools_cv_tapi_support=yes config.log
for part in libstuff libmacho ld64/src/3rd ld64/src/mach_o ld64/src/ld; do
    make -j2 -C "$part" PROGRAM_PREFIX=
done
test -x ld64/src/ld/ld
readelf -d ld64/src/ld/ld | grep -F 'Shared library: [libtapi.so.17]'
