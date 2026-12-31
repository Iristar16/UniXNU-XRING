# 2X · cctools build and link limitation

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

**Tools built. Dynamic library linking failed.** After checking the [2W pinned inputs](../2w/README.en.md), we reused the configuration and Clang 18.1.3. The build used 2 low-priority jobs capped at 1536 MiB, took 47.59 seconds, peaked at 369 MiB and exited 0. Version checks reported cctools 1030.6.3 and ld64 956.6. See [6 host binary digests](checks.json). No global installation occurred.

From the parent of the configured build directory run the [build](build.sh) and [diagnostic](probe.py) scripts. Variables point to this stage's directory and the [2U compiler](../2u/README.en.md) respectively. Use an isolated Linux user environment without an SDK.

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" "$CLANG" config
```

The synthetic sample used `libtool` to create an archive and `ranlib` to index it. `ar` listed 2 members, `lipo` identified arm64 and `nm` found `_extra` and `_twice`. The input object referenced the latter.

Without the archive ld64 exited 1 for undefined `_twice`. With it the symbol diagnostic disappeared, but ld64 required `libSystem.dylib` and still exited 1. Both calls warned about a missing default framework directory. The initial experiment expecting link success exited 1. Following `/potato-verify`, the revised probe separated archive checks from failure diagnostics. Its exit 0 means only that the observations reproduced. Member selection and a usable dynamic library remain unverified. The generic [2V](../2v/README.en.md) result cannot establish either.

Further work requires an authorized, compatible system library input. No output was executed, device accessed or kernel built. Original content retains the [project license](../../LICENSE). Upstream licenses remain unchanged.
