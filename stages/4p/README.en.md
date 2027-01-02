# 4P · Rank windows after both range filters

[中文](README.md) · [Probe](check.py) · [80 comparisons](summary.csv) · [Results](results.json)

With a fixed 6 GiB window, raising the candidate floor increases host coverage by 384 MiB. The amount inside the window stays constant. Moving the upper edge reaches a previously omitted tail, and the displaced prefix remains eligible below the window. A 4 GiB window achieves the same coverage with a smaller contiguous head.

Coverage measures the union of the window after exclusions and the retained outside ranges. This includes the image and boot reserve. The experiment stops before mapping and page adoption. No device access, flashing or kernel boot occurred. Usable RAM is unknown.

## Reference scenario

Use 16 KiB pages, a 32 MiB twig, link offset zero, 64 slots per table, a 128 MiB synthetic image, 64 KiB outside alignment and 1 MiB minimum run length. Values below are in MiB. A zero floor adds no restriction.

| Window | Floor | Start | Head | Inside | Outside | Coverage |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,048 | 0 | 4,096 | 160 | 2,048 | 1,803.4375 | 3,851.4375 |
| 4,096 | 0 | 4,096 | 192 | 4,096 | 1,803.4375 | 5,899.4375 |
| 6,144 | 0 | 1,664 | 224 | 4,608 | 907.4375 | 5,515.4375 |
| 6,144 | 2,048 | 2,048 | 224 | 4,608 | 1,291.4375 | 5,899.4375 |
| 8,192 | 0 | 32 | 256 | 5,877.875 | 21.9375 | 5,899.8125 |
| 16,384 auto | 0 | 1,664 | 384 | 4,992 | 907.4375 | 5,899.4375 |

For the 6 GiB window the upper edge moves from 7,808 to 8,192 MiB. The gain changes to 383.984375 MiB with a 16 KiB link offset, or 396 MiB with eight slots per table at offset zero. The dynamic high span reaches the 16 GiB clamp. An 8 GiB window retains an extra 384 KiB fragment shorter than the 1 MiB threshold. This advantage disappears with 4 KiB alignment and minimum at offset zero. None of these results selects a hardware configuration.

## Method and limits

1. Subtract all 30 enabled fixed reservations, including reusable ones, from the [Q18/Q81A static geometry](https://github.com/Iristar16/UniXNU-XRING/blob/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/evidence/common.json). The reserved union measures 756.1875 MiB. Seven dynamic reservations and one placeholder remain unresolved. Treat all 13 remaining intervals as synthetic conventional memory. This is optimistic.
2. Reuse the [4O host ABI](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/4o). Run DarwinBoot sizing, selection, exclusions and outside lists with C functions extracted from the [inside](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L220-L311) and [outside](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L327-L422) patches. Mock DT properties, globals, translation, page geometry and panic handling. Assume unchanged usable intervals across allocation. Skip firmware allocation, retries and ExitBootServices.
3. For each size, call DarwinWindowStart with no floor and with floors on a 32 MiB grid inside each free interval. Keep the first pick per floor and deduplicate starts per scenario. Rank by coverage, then smaller size, lower floor and lower start. This is a finite search. Fixed sizes isolate the sizing decision. Only the automatic row takes the dynamic result. The actual [driver](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1163-L1214) can override configuration.
4. Check contiguity, interval containment, alignment, exclusions and totals independently in Python. Use [0, 8 GiB) as the DRAM interval for the outside filter. Track the inside bytes beyond this interval separately. Some single-slot controls select the remote bank. No result resolves the [zero-base question](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/2k).

The main sweep scores 10,768 candidates across two page geometries, two link offsets, four table capacities and five window sizes. It produces 80 scenario rows. Both descriptor orders and both GCC 14.2 builds agree on Linux x86-64. Repeated validations do not inflate the count.

### Threshold sensitivity

The [alternate thresholds](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1437-L1443) use 4 KiB alignment and minimum. All descriptors remain conventional. Of 1,097 additional candidates, 66 fail the containment check between retained ranges and their aperture, all with a 16 KiB link offset. Exclude them from ranking and report a missing default as null. No gain can be inferred against such a default. The main sweep has no unranked cases. This is an interval check only.

### Independent controls

- Identical inside totals in two 2 GiB banks yield 2 GiB or 4 GiB coverage depending on which bank is selected.
- For [sheng #287](https://github.com/UniXNU/UniXNU-sheng/issues/287), a hypothetical 2 + 22 GiB layout yields a 16 GiB window plus 2 GiB below, leaving 6 GiB above. A 448 KiB reservation reduces coverage by that amount. No modified-board memory map was available.
- For [UniXNU #367](https://github.com/UniXNU/UniXNU/issues/367), twelve separated runs of 1 through 12 MiB yield eight runs of 5 through 12 MiB with eight slots. The historical failure was not reproduced.

## Offline reproduction

Use Python 3.11+ and cc on trusted little-endian 64-bit Linux. Use the linked [XRING](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a), [DarwinBoot](https://github.com/UniXNU/DarwinBoot/tree/e27fa7b0708023282b7bc9850e2b913efe96b51c) and [UniXNU](https://github.com/UniXNU/UniXNU/tree/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c) revisions. The probe checks Git blobs and compiles in a temporary directory. DarwinBoot.c pins the driver assumptions only. JSON defaults to bytes and half-open ranges. CSV gains use the same size with floor zero as baseline. JSON gain compares to dynamic sizing at floor zero.

```sh
python3 -IB check.py /path/to/UniXNU-XRING /path/to/DarwinBoot/DarwinBootPkg/Driver \
  /path/to/UniXNU/profiles/os/macos-27.3-26C5035r/patches/xnu-12377 > local.json
cmp local.json results.json
python3 -IB summary.py local.json > local.csv
cmp local.csv summary.csv
```
