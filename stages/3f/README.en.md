# 3F · Host header declaration order

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

On x86_64 Linux use the [3D](../3d/README.en.md) arguments and dependencies, libc6-dev 2.39-0ubuntu8.14 and libbsd-dev 0.12.1-1build1.1. Run the [probe](probe.py) here via `nice -n 15 python3 -B probe.py "$RECIPE" "$HEADERS" "$BUILD"`. See [original and temporary digests](checks.json). The pinned [upstream template](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L52-L72) retains its [original license](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/LICENSE) BSD-2-Clause-Patent.

Following potato-no-patch, reproduce the failures and use `-E -H` to trace the first declaration problem. Following potato-verify, compare host compile and link exits. Only in the temporary prefix, before `bsd/unistd.h`, insert `sys/types.h` followed by `errno.h`. Flags unchanged.

- In strict C11 the BSD header at line 61 declares `getmode` using `mode_t` before a later header defines it. Including the type header early restores the order. GNU11 already defines the type first.

- Under C++17 the prefix at line 7 declares `program_invocation_short_name` inside a function. Then `copyfile.h` line 6 includes `errno.h`, whose line 46 redeclares it with C linkage. Including the system declaration first eliminates this conflict.

| Case | Original | Temporary |
|---|---|---|
| C11 + copyfile.h | 1 | 0 |
| GNU11 + copyfile.h | 0 | 0 |
| Plain C++17 | 0 | 0 |
| C++17 + copyfile.h | 1 | 0 |

Initial probe exit 1 came from assuming no intervening C linkage blocks. Checking line markers for declaration origins and the block containing the system declaration passed with the same change, exit 0. All cases reference `getprogname`. ELF inspected only, no output executed.

Recipe, wrapper and copy header digests remained unchanged. The temporary directory is removed on exit. No upstream or installed tool changes. The next independent question is which public headers generated interfaces require. Darwin dynamic linking still lacks authorized libSystem input and TAPI remains unconfigured.
