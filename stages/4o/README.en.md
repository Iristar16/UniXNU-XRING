# 4O · Host check of outside-memory filtering

[中文](README.md) · [Probe](check.py) · [Results](results.json)

For the high window, one slot retains 4 GiB and two retain zero. All 48 comparisons agree with 4N. Retained bytes are the sum of the ranges in the table after arm_vm_outside_init returns. The probe stops before mapping or page adoption.

## Evidence

- Static inputs are the two [DarwinBoot headers](https://github.com/UniXNU/DarwinBoot/tree/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver), a [UniXNU patch](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L327-L420) and the [4N baseline](https://github.com/Iristar16/UniXNU-XRING/blob/43379207c9be1eb68c73b06cef714ab3cca8d062/stages/4n/results.json). The probe checks four Git blob IDs and removes only the diff addition prefix from arm_vm_outside_pair, arm_vm_outside_add and arm_vm_outside_init.
- Linux x86-64, GCC 14.2 and C11 run DarwinOutsideRanges and the three extracted functions. The harness supplies UEFI types, device tree properties, boot arguments, globals and page geometry. It skips firmware, window selection and kernel boot.
- Hardware evidence remains absent. No device was accessed or flashed. Q18 ownership, reservations, page geometry, DRAM bounds and usable capacity remain unknown. This experiment does not determine a production slot count.

## Comparison

Three synthetic conventional memory descriptors cover [0, 2.5), [4, 8) and [64, 65.5) GiB. Fix the middle or high range as the window. Set DRAM bounds to [0, 8) GiB, gPhysBase to the window start and reservations to empty. Check six descriptor orders, two windows, two capacities and two page geometries. Verify the loader table and total, each retained interval and the aperture bounds. All amounts below exclude the main window.

| Window | Slots | Loader | 4N model | 4O host |
| --- | ---: | ---: | ---: | ---: |
| Middle | 1 | 2.5 GiB | 2.5 GiB | 2.5 GiB |
| Middle | 2 | 4 GiB | 2.5 GiB | 2.5 GiB |
| High | 1 | 4 GiB | 4 GiB | 4 GiB |
| High | 2 | 6.5 GiB | 0 | 0 |

The high window with two slots yields an 8 GiB span, exceeding the 4 GiB limit. Extending the DRAM ceiling to 65.5 GiB still gives an empty table. Reserving the entire first range leaves [4, 8) GiB eligible. Leaving its last page free still clears the table.

## 22 direct controls

Bypass the loader for 11 tests per geometry. Cover the exact limit, an extra page, an offset start, sparse pages, wider DRAM, two first-range reservations, partial page exclusion, crossing the window or DRAM boundary and the disable switch.

A 4 GiB range starting at 2 MiB spans exactly 4 GiB with 4 KiB pages and a 2 MiB twig. With 16 KiB pages and a 32 MiB twig, rounding outward gives 4 GiB plus 32 MiB, clearing the table. Both parameters change together. Twig alignment drives this case. Future window comparisons should report the bounds after reservation subtraction and the rounded span alongside free bytes.

## Offline reproduction

Use Python 3.11+ and cc on a trusted little-endian 64-bit Linux host. Obtain MemoryWindow.h, WindowSize.h, the patch and 4N results from the linked revisions with original line endings. Run from this directory. The probe compiles and loads host shared libraries in a temporary directory. Both optimization levels must agree across the same 70 cases. JSON ranges_bytes and aperture_bytes use half-open byte intervals. The empty aperture [0, 0] is the initial mock state.

```sh
python3 -IB check.py /path/to/DarwinBootPkg/Driver \
  /path/to/window-outside-memory-adoption.patch \
  /path/to/stages/4n/results.json > local.json
cmp local.json results.json
```
