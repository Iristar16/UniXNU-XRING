#!/bin/bash
# Fresh user workspace, stock libclang, no installation.
set -eu
test "$(id -u)" -ne 0
test ! -e work
PYTHONPATH="$(dirname "$0")/../2q" python3 -B - <<'PY'
from tree_check import Path, tree_id, require
require(tree_id(Path("source")) == "ffd5229d139adfe03145c9df52161c292016deac", "iig source")
PY
echo 'aa63f66fdf5422a0af9158734a231852c03fe0c86c4adc09c9bd2eeded9ebf4f  upstream.patch' | sha256sum -c -
cp -R source work
patch -d work -p1 --batch --forward -i "$PWD/upstream.patch"
bin=$(llvm-config --bindir)
resource=$("$bin/clang" -print-resource-dir)
test -f "$resource/include/stdint.h"
"$bin/clang++" $(llvm-config --cxxflags --ldflags) -std=c++17 \
    "-DUNIXNU_CLANG_RESOURCE_DIR=\"$resource\"" work/iig.cpp \
    "-Wl,-rpath,$(llvm-config --libdir)" -lclang -ldl -o work/iig
