# Reproducing the checks

[简体中文](reproduce.md) · **English** · [Project home](../README.en.md)

## Read-only review of public evidence

Run this command from the repository root with Python 3.11. It reads only repository files and makes no network requests.

```sh
python -B stages/review.py
```

The [checksum manifest](records.py) pins SHA-256 digests for seven derived text files. The two serial excerpts retain only diagnostic lines and menu return markers. Numeric columns in 2F give original index, EFI type, physical start, virtual start, count of 4 KiB pages and attribute mask in that order. Addresses and masks use hexadecimal. Other columns use decimal. Stage 2G recomputes statistics from public 2F fields and cross-checks them with a per-page algorithm.

The public version passes 2F results as JSON arrays. In this mode the 2F and 2G provenance negatives compare public digests without revalidating stock inputs. Historical test records for 2B through 2E retain only passed checks, key negative cases and exit status. Raw host logs, command histories, firmware build identifiers and complete device trees remain unpublished. Reviewing summaries cannot substitute for acquiring or running the inputs again.

## Optional independent rebuild

Use a fresh Windows x64 checkout. These commands assume the original Python 3.11, DTC 1.8.1, libfdt, Zig 0.14.1, QEMU 11.2.0 and matching EDK II. A full rebuild requires extra disk space. Only commands marked `--fetch` download public materials. Review third-party terms first. Proceed only after each preceding step succeeds.

1. Follow the [first-stage procedure](../docs/reproduce.en.md) to prepare the tablet sample and O1 references. Place your own [Zig](https://ziglang.org/download/) and [QEMU](https://www.qemu.org/download/) installations at the following relative paths, retaining their accompanying libraries and firmware. You can skip rerunning 2A.

```text
local/stage2/zig-x86_64-windows-0.14.1/zig.exe
local/stage2/qemu/qemu-system-aarch64.exe
local/stage2/qemu/share/edk2-aarch64-code.fd
```

2. The [preparation script](prepare.py) copies only selected sources into empty ignored directories. It stops if an experiment directory already exists. Run the local copies below to keep derived data out of the source tree. Stage 2B uses a tablet package overlay for comparison. Stage 2C retrieves four ranges separately from Xiaomi's public lhasa OTA, covering the first 1 MiB, 157 bytes of verification properties, dtbo and vendor_boot. [extract.py](2c/extract.py) pins the version and path. Omit `--fetch` if identical inputs are already available.

```sh
python stages/prepare.py
python local/xring-matrix/check.py
python local/lhasa/extract.py --fetch
python local/lhasa/compare.py
python local/lhasa/wiring.py
python local/o3-2d/verify.py
python -B stages/review.py --inputs
```

The last command reads three merged DTBs directly, covering the tablet, independent phone and proxy samples. It checks provenance by SHA-256 and compares locally reconstructed board differences and common fields. Stage 2D output uses LF. Binary digests use the original bytes without newline conversion. Partition checks do not authenticate the full package signature.

3. Optionally rebuild 2E. The first command generates only a virt reference tree. The fourth boots the generic VM. It uses TCG, 2 Cortex-A72 cores, 512 MiB, GICv3, ACPI off and read-only FAT with networking and device passthrough disabled. The program checks the virtual firmware table before reading both embedded samples. Keep the image local because it contains third-party inputs.

```sh
python local/o3-2e/layout.py
python local/o3-2e/lab.py
python local/o3-2e/build_efi.py
python local/o3-2e/guest.py
python local/o3-2e/verify.py
```

4. Optionally rebuild 2F. The collector starts a separate generic VM, records only the memory map and returns. [capture.py](2f/capture.py) pins the firmware SHA-256. Evaluate different versions independently and keep their outputs separate from this baseline.

```sh
python local/o3-2f/capture.py
```

Pass the new directory printed by the command as the path argument to `python -B stages/review.py --capture`. This option checks internal consistency across the local image, firmware, sources, serial output and exit status of a fresh capture. It leaves the historical baseline intact and does not authenticate new third-party material. Memory allocations and binary digests may vary across build environments. Never commit the entire local directory.
