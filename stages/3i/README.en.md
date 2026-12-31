# 3I · libtapi and the existing ld64

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

The [3H](../3h/README.en.md) port archive for 1600.0.11.8 passed gzip validation. The Git index tree matched the pinned commit with no tracked source differences. Ninja completed 781/781, producing `libtapi.so.17` and its symlink. The job exited 1 when post-build compilation missed `tapi/Version.inc`. See [digests and exits](checks.json).

Following potato-no-patch, compare [CMake](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/CMakeLists.txt#L62-L65) with Ninja rules and change the probe include root from `build/tools/tapi/include` to `build/tools/clang/tools/tapi/include`. Original API sample exit 0. Library reports 1600.0.11 and API 2.3.0. No header copies, library rebuilds or tool installation.

In isolated Linux run the [probe](probe.py) here via `nice -n 15 python3 -B probe.py "$JOB" "$CC" "$LD"`. Supply the archive job root containing source/apple-libtapi-COMMIT and build, the [2U](../2u/README.en.md) custom Clang and the [2X](../2x/README.en.md) original ld64. Requires Python 3.12 and host Clang++ 18. Digests identify this build.

Following potato-verify, reuse the arithmetic TBD with the [library API](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/include/tapi/LinkerInterfaceFile.h#L143-L145) and exact CPU subtype matching. Valid case exit 0. The library rejected malformed YAML and missing arm64, both reader exits 2. Probe checks returned 3 for wrong library identity and 4 for missing or other-architecture-only exports.

The [ld64 interface path](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/parsers/textstub_dylib_file.cpp#L103-L136) needs API 1.6 or later. The existing 956.6 configuration recorded `cctools_cv_tapi_support=no`. It ignored the same valid stub as unsupported, leaving `_toy_add` undefined, link exit 1. Overall probe exit 0 confirms the expected negative control. No target execution or successful dynamic link. An independent next check is stub recognition by an isolated TAPI-enabled linker build. Authorized libSystem input remains missing.
