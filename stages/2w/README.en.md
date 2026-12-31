# 2W · cctools host dependencies

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

**Passed**　Both shared libraries built under a user prefix. The cctools-port 1030.6.3 / ld64 956.6 configuration pinned in [2V](../2v/README.en.md) exited 0, detecting `_Block_release`, `dispatch_once` and `dispatch/dispatch.h`. No cctools compilation or dedicated ld64 invocation occurred.

The [upstream script](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py) lines 27–29, 176–208 and 245–271 distinguish [2Q pinned LLVM](../2q/sources.json) from the host compiler. This run used Ubuntu 24.04 with llvm-config, Clang and LLVM 18.1.3, CMake 3.28.3 and Ninja 1.11.1. The upstream flag probe found no support for `-Wno-error=unused-but-set-global`, leaving C flags empty. LLVM was not rebuilt. The packaged configure script sufficed without autoconf, automake or libtoolize in the checked system bin directory.

The [Swift release](https://github.com/swiftlang/swift-corelibs-libdispatch/tree/024805abec6daa9cdda569fd736b9c7686dfd735) tagged `swift-6.4.0-RELEASE` supplies both libdispatch and BlocksRuntime. Extract it and [cctools-port](https://github.com/tpoechtrager/cctools-port/tree/627072c3720a03efd0ce061161c10b0ca09b8fc7) at the commits in the [record](checks.json) into `dispatch` and `tools` in a fresh workspace under the user's home, stripping each archive's top directory. An initial check incorrectly used the LLVM-specific root and exited 1 before building. The same algorithm checked against each project's official Git root matched both.

Set `S` to this stage's absolute directory and run [preparation](prepare.sh) then the [synthetic experiment](probe.sh) from the workspace using Python 3.12 and Bash. The preparation job used 2 parallel jobs and a 1024 MiB memory limit.

```sh
nice -n 15 ionice -c3 bash "$S/prepare.sh"
nice -n 15 ionice -c3 bash "$S/probe.sh"
```

Following `/potato-verify`, linking the synthetic Linux archive without its two dependencies exited 1 with diagnostics from both libraries. Supplying both explicitly gave exit 0. The output defined `sample` and listed both libraries in ELF dependencies. No sample execution, dynamic loading, dedicated Mach-O linking or hardware testing occurred. A separate user-local build check for the pinned tools remains. The [project license](../../LICENSE) and upstream licenses are unchanged.
