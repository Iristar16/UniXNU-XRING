# 3J · Isolated ld64 recognizes an arithmetic library stub

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

Use [2W](../2w/README.en.md) pinned sources and dependencies with the [3I](../3i/README.en.md) library and generated headers. The separate ld64 956.6 build passed the [upstream TAPI check](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac#L501-L550). Dynamic dependency `libtapi.so.17` matched its prior digest. The [2X](../2x/README.en.md) linker hash stayed unchanged. Two jobs, 1800 MiB cap, about 46 seconds between log creation and last write. No installation.

Run the [build](build.sh) and [probe](probe.py) here on Linux as a non-root user with absolute paths. Supply the existing dependency workspace, archive job root, fresh user directory (must not exist), [2U](../2u/README.en.md) compiler and original linker. Use LLVM 18 host tools. Build log and exit code stay in the new directory.

`nice -n 15 bash build.sh "$OLD" "$JOB" "$OUT"`

`nice -n 15 python3 -B probe.py "$CC" "$LD" "$OUT/config/ld64/src/ld/ld"`

Following potato-verify, compare the [record](checks.json). The original linker ignored the valid [3H](../3h/README.en.md) stub and exited 1. The new linker exited 0. Static inspection showed dependency `@rpath/libToySums.dylib` and import `_toy_add` from that library. Missing arm64 triggered an architecture diagnostic. Missing and wrong-slice exports both left the symbol unresolved. All three negatives exited 1.

The initial probe expected a libSystem diagnostic even for the valid case and exited 1. [That branch](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/InputFiles.cpp#L1625-L1653) requires an empty dynamic dependency list among other conditions. Checking dependency and symbol provenance instead gave probe exit 0. A missing framework search directory warning remains. System library checks were unchanged. No library implementation supplied, authorized libSystem input verified or target output run. Upstream licenses remain intact.
