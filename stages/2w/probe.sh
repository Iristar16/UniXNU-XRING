#!/bin/bash
# Temporary Linux host objects only. Do not run the linked sample.
set -eu
export LC_ALL=C
base="$PWD/prefix/libdispatch"
bin=$(llvm-config --bindir)
cc="$bin/clang"
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/{sample.o,main.o,libsample.a,negative.log,bad,good}; rmdir "$tmp"' EXIT
cd "$tmp"
"$cc" -I"$base/include" -fblocks -x c -c -o sample.o - <<'C'
#include <dispatch/dispatch.h>
#include <Block.h>
int sample(int value) {
    static dispatch_once_t once;
    static int saved;
    void (^work)(void) = Block_copy(^{ saved = value; });
    dispatch_once(&once, work);
    Block_release(work);
    return saved;
}
C
echo 'int sample(int); int main(void) { return sample(0); }' | "$cc" -x c -c -o main.o -
"$bin/llvm-ar" rcsD libsample.a sample.o
"$bin/llvm-nm" -u libsample.a | grep -E 'dispatch_once|_Block_(copy|release)'
rc=0
"$cc" main.o libsample.a -o bad 2>negative.log || rc=$?
test "$rc" = 1
grep -q dispatch_once negative.log
grep -q _Block_copy negative.log
"$cc" main.o libsample.a "$base/lib/libdispatch.so" "$base/lib/libBlocksRuntime.so" -o good
"$bin/llvm-nm" --defined-only good | grep -E ' T sample$'
for lib in libdispatch.so libBlocksRuntime.so; do
    readelf -d good | grep NEEDED | grep -F "[$lib]"
done
echo "missing=$rc supplied=0"
