# First stage · Reproducing the device tree experiments

[简体中文](reproduce.md) · **English** · [Project home](../README.en.md)

For Stage 2A EFI cross-compilation and emulated boot in QEMU, see the [UEFI experiments](uefi.en.md).

## Two ways to check the results

**Quick check** requires only the Python 3.11 standard library. It runs without a network, tablet, keys, administrator privileges or Apple software. It checks the parser logic and committed data. A fresh firmware download is a separate check.

```sh
python -m unittest -v
```

**Full build** generates device trees and JSON reports for three tablets from pinned public inputs. The first two commands use the network. Subsequent runs can work offline. Run from the root of your own checkout. The build overwrites locally generated reports with the same names.

```sh
python fetch.py --fetch
python ota.py --fetch
python build.py
python -m unittest -v
git diff --exit-code -- research
```

The last command checks for differences from the committed snapshots. With another dtc version, compare individual fields. Tool versions, string formatting and digests of serialized binaries can change.

## Verified environment

| Component | Value |
| --- | --- |
| Host | Windows x86_64, OS version 10.0.26200 |
| Python | CPython 3.11.9, no additional Python dependencies |
| Download and extraction | curl 8.23.0, bsdtar 3.8.9 with zstd support |
| Device tree | MSYS2 mingw64 dtc 1.8.1-1, libfdt, libyaml 0.2.5-2 |
| Network | raw.githubusercontent.com, repo.msys2.org, cdnorg.d.miui.com or bn.d.miui.com |
| Resources | Under 100 MB of useful downloads. Allow 1 GiB workspace and 1 GiB free memory. Retries add traffic |

Windows tools come from the [MSYS2 package directory](https://repo.msys2.org/mingw/mingw64/). [fetch.py](../fetch.py) pins filenames and SHA-256 digests. The script extracts only dtc and two dependencies into the project cache. On other platforms, supply matching versions of `dtc` and `fdtoverlay` and ensure `curl` is available. This path remains untested on Linux and macOS.

## Sources and integrity

1. [sources.json](../research/sources.json) records GitHub repositories, commits and per-file SHA-256 digests. The downloader reads only listed text files. Both O1 references use the same revision of `xring-o1.dtsi`.
2. The [firmware index](https://xiaomirom.com/en/download/xiaomi-pad-9-pro-max-yingtian-stable-OS4.0.100.3.XBMCNXM/) provides Xiaomi download addresses. [ota.json](../research/ota.json) stores the sample URL, metadata digests and partition manifest. Support is specific to this build. Following [AOSP update_metadata.proto](https://android.googlesource.com/platform/system/update_engine/+/refs/heads/main/update_metadata.proto), the script reads only the fields and REPLACE, REPLACE_BZ and REPLACE_XZ operations required by this sample.
3. Fetch only the first 4 MiB of the ZIP, the 157-byte properties section and compressed ranges for selected partitions. Check the pinned metadata digest, properties digest and SHA-256 for 184 operations and six new partition images. Only manifest entries are recorded for the other 36 partitions. The fetched content matches the pinned manifest. The complete ZIP, entire payload and vendor signature remain unverified.
4. `board.py` locates the DTB from the vendor_boot v4 header, reads the DTBO table and checks the model and yingtian touch marker. On Windows it merges with the libfdt in-memory API and decompiles with dtc. It inspects file paths and PE headers inside the ESP without execution. For the `uefi` partition it checks only the image digest.
5. `build.py` verifies the inputs again, extracts and builds them, compares selected Q81A fields before and after recompilation and compiles both O1 DTS files. Field extraction depends on the pinned dtc output format and cannot parse arbitrary DTS.

## Acceptance criteria

| Artifact | Expected result |
| --- | --- |
| `local/firmware/q81a.dtb` | SHA-256 of `f5894fa7ebdbe5e6974165e42caa1ebfa0460e43ce169094a1fa0fb0fbe6f562` |
| `local/firmware/q81a-rebuilt.dtb` | Compare selected fields including CPU, memory, reservations, GIC, UFS, USB, display, GPU and touch |
| `local/firmware/violin.dtb` and `jinghu.dtb` | Both compile and retain different memory windows |
| `research/comparison.json` | `overlap_on_static_q81a` contains only `rsv_mem_memdump_reserve`. Physical-device list is empty |
| Regression tests | 10 passed |

If a server refuses range requests or file verification fails, stop using the affected cache and retain the error. Retry in a new workspace to avoid overwriting personal data. Never substitute another model, skip verification or fill gaps with arbitrary data. First-stage outputs are for host analysis only.
