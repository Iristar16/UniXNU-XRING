# 3H · LLVM text stub parsing

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

Reuse [2T](../2t/README.en.md) Linux build outputs for [LLVM TextAPI](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/TextAPI/TextAPIReader.h) under [Apache 2.0 with LLVM exceptions](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/LICENSE.TXT). From here run the [probe](probe.py) with `nice -n 15 python3 -B probe.py "$JOB"`. Pass the directory containing source and build. Requires Python 3.12, Clang++ 18, zlib and the static archive matching the [digest](checks.json). Only a temporary host reader is built and run.

Initial link exit 1 came from adding unavailable `-lzstd`. The cache recorded it as missing and the actual Ninja link list omitted it. Using the actual dependencies gave probe exit 0 without rebuilding LLVM. Following potato-verify, separate parser results from fixture checks.

- Synthetic TBD v4 for `libToySums` exports different symbols for arm64 and x86_64. Valid input returned 0 with `arm64 _toy_add`. The parser rejected malformed YAML and the reader returned 2.

- Remaining inputs parsed successfully. Custom checks rejected wrong library identity (3), arm64e and x86_64 without exact arm64 (4), missing symbol (5) and export only on the other architecture (5). Exit codes belong to the probe.

The [existing configuration](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac#L534-L550) lacked `tapi/tapi.h` and verified libtapi. [ld64](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/parsers/textstub_dylib_file.cpp#L103-L125) needs LinkerInterfaceFile and API 1.6 or later. LLVM parsing does not establish linker compatibility. The [Apple build](https://github.com/apple-oss-distributions/tapi/blob/b824911e1ab708202a6bc1291b9e9941946db371/CMakeLists.txt#L1-L3) rejects non-Apple configurations. Its [root license](https://github.com/apple-oss-distributions/tapi/blob/b824911e1ab708202a6bc1291b9e9941946db371/LICENSE.TXT) is Illinois/NCSA. Per-file notices remain applicable.

The [Linux port](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/build.sh#L41-L62) 1600.0.11.8 requires separate clangBasic, vt_gen and libtapi targets. Its [API header](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/include/tapi/APIVersion.h) specifies the LLVM exception. Shallow fetch failed with TLS exit 128 before receiving objects. A single official archive attempt requires matching the root tree. This record verifies standalone parsing only. Port build and linker support remain unverified. No SDK or system library stubs were used.
