# 2T · Preparing Clang from verified sources

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

**Checkpoint**　CMake and the Ninja dry run both exited 0. The real build started 1 time. At step 113/3136 the log contained 111 object entries. The first was an x86-64 ELF relocatable host object. The compiler and its specialized features remain unverified.

**Failure and correction**　The initial validator exited 1 because 2959 progress lines and a final finished count of 3135 fell short of 3136. Ninja progress lines do not enumerate every command. Keeping the same configuration, we cross-checked `%s/%t` against `ninja -t commands`. Both showed 3136 steps including `XnuTypeSignature.cpp`, Clang linking and both installation components. We rechecked 14 cache entries and confirmed that deprecated `CLANG_ENABLE_ARCMT` mapped to `CLANG_ENABLE_OBJC_REWRITER=OFF` here. Neither patching nor configuration was repeated.

## Verification steps

- The [configuration script](configure.py) requires an empty workspace under an unprivileged user's home. It copies the [2S](../2s/README.en.md) source tree and verifies its pinned Git root. Using [2Q sources](../2q/sources.json) and [patch evidence](../2q/patch-result.json), it checks both patch digests, 7 original files and 2 absent paths before checking, applying and reverse-checking the patch. It then verifies 9 output identities and rechecks the 7 inputs and 2 absent paths in the original directory.
- The [2Q build options](../2q/prepare.py) select the AArch64 backend only, Release with assertions, 1 concurrent link and a private installation prefix. Checks cover the CMake cache and Ninja generator. The dry run must include compilation, linking and complete step counts. It executes none of those build steps.
- Following `/potato-verify`, we ran [3 tests](test_configure.py) covering changed bytes, missing or altered options, empty plans and truncated plans. All passed. The [record](checks.json) separates actual tool results from synthetic controls.

## Replay and resource limits

Ubuntu 24.04 with Clang and LLVM 18.1.3, CMake 3.28.3 and Ninja 1.11.1. Set `S`, `SOURCE` and `PATCH` to absolute paths for this stage's scripts, the verified source directory and the pinned patch. Run in a new empty directory under the user's home. No download is needed. Use a fresh directory for each replay and discard the copy to roll back.

```sh
python3 -B "$S/test_configure.py" -v
python3 -B "$S/configure.py" "$SOURCE" "$PATCH"
```

Isolated user jobs run at nice 15 with idle I/O scheduling. Configuration is capped at 800 MiB. A separate host check requires at least 3584 MiB of available memory and 26 GiB of free disk for a real build, allowing up to 10 minutes for memory to recover. The single build is limited to 2 concurrent jobs, 2048 MiB of memory, 512 MiB of swap, 180% CPU and 8 hours. Host checks every 15 seconds stop it below 1536 MiB available memory or 14 GiB free disk. The monitor runs locally only. The replay script neither starts the build nor sets resource limits.

Only after all gates pass may the single `ninja -C build -j2 install-clang install-clang-resource-headers` run begin. Only after successful compilation can `python3 -B "$S/../2q/features.py" prefix/bin/clang` check the [synthetic object and rejection case](../2q/features.py). No kernel, boot or hardware testing. Original work retains the [project license](../../LICENSE). Upstream licenses remain unchanged.
