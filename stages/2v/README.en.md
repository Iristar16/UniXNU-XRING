# 2V · Darwin archives and user-space linking

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

The [2U compiler](../2u/README.en.md) and LLVM 18.1.3 sufficed for this archive, symbol and user-space link test. The tested linker was `ld64.lld-18`. The upstream ld64 was neither built nor validated.

- The [UniXNU script](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py) lines 28, 245–280 and 371–387 identify the branch, build steps and expected files. Branch `1030.6.3-ld64-956.6` resolved to `627072c3`. We pinned the full commit. The [configuration source](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac) lines 1 and 81 confirm cctools 1030.6.3 and ld64 956.6.
- All 9 LLVM tools in the [inventory](checks.json) were version checked. The experiment exercised `llvm-ar`, `llvm-ranlib`, `llvm-nm` and `ld64.lld` for archive creation, indexing, symbols and linking respectively. The others received version checks only. Unprefixed `ld`, `nm`, `ar`, `ranlib` and `strip` were GNU Binutils 2.42.
- In the 2T private prefix the upstream layout lacked `ld`, `libtool`, `libmacho.a`, `libstuff.a`, `migcom`, `iig`, `xnu-host-cc` and `lzfse`. Missing names on PATH were recorded separately. Other installation locations remain unknown.

On Ubuntu 24.04 set the variable to the accepted compiler and run `python3 -B probe.py "$CLANG"` here. Following `/potato-verify`, compare [script](probe.py) output with the `probe` field. It requires the exact compiler digest from 2U and uses synthetic C in a temporary directory. The target is `arm64-apple-macos13.0`.

Without the archive, unresolved `_twice` caused exit 1. Adding the 2-member Darwin archive produced exit 0. The `MH_DYLIB` output defined `_demo` and `_twice`, omitted `_unused` and had 0 unresolved symbols. This checks static archive extraction into a dynamic library. The output was never loaded or run. No executable, kernel or boot file was produced.

A next step is to check user-local build dependencies of pinned cctools-port, especially libdispatch and BlocksRuntime. Full toolchain and hardware support remain unverified. Original work retains the [project license](../../LICENSE). Upstream licenses are unchanged.
