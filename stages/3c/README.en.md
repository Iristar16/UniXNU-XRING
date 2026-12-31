# 3C · LZFSE round trips and error handling

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

Use the [UniXNU pin](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L32) for [LZFSE source and license](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/LICENSE) (BSD-3-Clause). In an isolated Linux user directory check out source from the [record](checks.json), run `git fsck --full` and compare `git rev-parse HEAD HEAD^{tree}` with the record. Run `nice -n 15 make -j2 CC=cc build/bin/lzfse` with GCC 13.3.0. No installation or upstream edits.

From the source root set PROBE to the [probe](probe.py) and run `nice -n 15 python3 -B "$PROBE" build/bin/lzfse`. Following potato-verify, check original bytes and exit status. Synthetic text 65536 → 212 and pseudorandom data 65536 → 66309 and 1024 → 1036 bytes all round-tripped exactly.

The first probe exited 1 after assuming a stored large block. It observed `bvx2`. Following the [small input fallback](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/src/lzfse_encode.c#L38-L55), retain the large case and add a separate `bvx-` control. Flipping the first payload byte’s low bit decoded with exit 0 and changed the result. Success cannot establish integrity.

Removing the final 4 bytes of the compressed text stream under a 64 MiB address space limit produced exit 1, a `malloc` diagnostic and no output data. The [buffer growth loop](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/src/lzfse_main.c#L259-L278) explains allocation failure. Explicit truncation detection remains unproven. The final probe exited 0. Synthetic data only. Host wrapper, toolchain integration and dynamic linking remain unverified.
