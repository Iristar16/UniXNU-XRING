#!/bin/bash
# Unprivileged x86-64 Linux host generator only.
set -eu
test "$(id -u)" -ne 0
test "$(uname -m)" = x86_64
test ! -e host
PYTHONPATH="$(dirname "$0")/../2q" python3 -B - <<'PY'
from tree_check import Path, tree_id, require
require(tree_id(Path("apple")) == "f4e667773b114ddd158d8e2b2533126c352be211", "bootstrap source")
require(tree_id(Path("tools")) == "c9c6ec828844995ca87175e302e053ce44815f84", "header source")
PY
base=$PWD
headers="$base/tools/cctools/include/foreign"
test -f "$headers/mach/message.h"
mkdir -p host/bin host/libexec
cp -R apple/migcom.tproj host/src
cd host/src
bison -y -d parser.y
flex -o lexxer.c lexxer.l
"$(llvm-config --bindir)/clang" -Ulinux '-DMIG_VERSION="bootstrap_cmds-138"' \
    -idirafter "$headers" -o ../libexec/migcom \
    error.c global.c header.c lexxer.c y.tab.c routine.c server.c \
    statement.c string.c type.c user.c utils.c mig.c
install -m 755 mig.sh ../bin/mig
