# 4N · A counterexample for outside-memory table capacity

[中文](README.md) · [Host check](check.py) · [Results](results.json)

The [pinned DarwinBoot code](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L288-L434) returns the largest eligible runs. The [pinned XNU patch](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L375-L419) also applies a collective aperture bound. This test concerns the outside table, distinct from the in-window exclusions used in 4M.

Linux x86-64 host runs used GCC 14.2, C11, -O0 and -O2. Both builds gave identical results for 24 cases covering six descriptor orders, two fixed windows and two capacities. We call DarwinOutsideRanges through a minimal UEFI type shim with 64 KiB alignment and a 1 MiB minimum. The synthetic geometry uses three conventional, entirely free banks at [0, 2.5), [4, 8) and [64, 65.5) GiB. There are no additional reservations.

Only two XNU conditions are modeled. Keep entire runs within [0, 8 GiB) and below the window, then discard the group if its span exceeds 4 GiB. All endpoints are already aligned. With the high bank as window, one slot returns [4, 8) and the model retains 4 GiB. Two slots return both lower banks and the model retains zero because the span is 8 GiB. The middle-window control retains 2.5 GiB in either case.

No window selection, XNU execution, real memory ownership, zero-base behavior or device boot was tested. The result does not justify setting a particular slot count on hardware.

Use trusted raw MemoryWindow.h and WindowSize.h from DarwinBoot e27fa7b0708023282b7bc9850e2b913efe96b51c, a C11 compiler and Python 3.11+. The script checks Git blobs before compiling in a temporary directory.

```sh
python3 -IB check.py /path/to/DarwinBootPkg/Driver > local.json
cmp local.json results.json
```
