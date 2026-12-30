# Experiment history and failures

[简体中文](experiments.md) · **English** · [Project home](../README.en.md)

All entries are dated 2026-12-30. See the [first-stage reproduction guide](reproduce.en.md) and [Stage 2A](uefi.en.md) for the environment and full commands. All experiments ran on a host or in a VM.

## Experiments

| ID | Inputs and method | Observation | Evidence |
| --- | --- | --- | --- |
| E01 | Reviewed the UniXNU device list, arm64e and macOS requirements and similarly named O3 work | O1 reference implementations exist. The O3 AVF build covers virtual environments only | [Pinned commits](../research/sources.json) |
| E02 | Read Xiaomi OTA ranges and parsed the A/B manifest | Selected 6 of 42 partitions. Compressed data totaled 91,084,359 bytes. Digests matched for 184 operations and all six partitions | [Partition records](../research/ota.json) |
| E03 | Inspected boot, vendor_boot, android_esp and vendor_dlkm | Found Android boot header v4, an ARM64 EFI application, GBL strings and module names including touch and Mali. This establishes file contents only | [Boot records](../research/board.json) |
| E04 | Read the DTBO table, merged entry 9 (one-based) with the base DTB and checked Xiaomi board sources | Obtained the Q81A root model. Excluded UDP PAD, phone and automotive entries | [Index 8](../research/board.json) |
| E05 | Compiled Q81A, violin and jinghu with the same dtc toolchain | Q81A passed the round trip. Some interrupt properties match across all three. Memory and controllers differ | [Device comparison](../research/comparison.json) |
| E06 | Compared the recorded O1 entry address with O3 static no-map ranges | The address falls in the memdump reservation. Rejected direct reuse of the O1 layout | [Conflict test](../test_research.py) |
| E07 | Downloaded the manifest and partitions again into an independent empty cache, rebuilt and ran regressions | 10 passed. Regenerated ota, board and comparison JSON files matched the originals byte for byte | [Test procedure](reproduce.en.md) |
| E08 | Compiled the Q81A diagnostic entry and three test entries with Zig 0.14.1 | Built 4 AArch64 EFI applications. All 5 Zig tests passed | [Image digests](../research/uefi.json) |
| E09 | Loaded the same normal entry with QEMU defaults and in DT mode | Reported NoTable without a DT table and OtherBoard with the virtual board DT | [Serial logs](../research/uefi-serial.txt) |
| E10 | Replayed Q81A, O81A and O80 in QEMU in sequence | Only Q81A matched the board. All three returned to BootManagerMenuApp | [Serial logs](../research/uefi-serial.txt) |
| E11 | Independently checked sample digests, log order, the knowledge graph and negative cases | Four UEFI evidence tests and one graph test passed. Missing menu return or mixed replay sources each fail validation | [Evidence tests](../test_efi_lab.py) |

## Failures and corrections

| ID | Observation | Response and verification |
| --- | --- | --- |
| F01 | Some Xiaomi download domains returned HTTP 403. A properties request also timed out | Used two other publicly accessible official domains from the index. Checked response lengths and digests. E02 passed on rerun |
| F02 | A large kernel repository tree request returned 500. On-demand object retrieval after a shallow clone was also incomplete | Selected 19 Xiaomi files from the available Git tree, fetched raw contents at pinned commits, checked object records and pinned the inputs with SHA-256 |
| F03 | Windows dtc failed to start because a dependency was missing. A newer libyaml used a different DLL name | Pinned matching MSYS2 libyaml 0.2.5-2. After downloading again, dtc 1.8.1 ran |
| F04 | Windows fdtoverlay reported reading only 8,192 / 275,590 bytes of the base tree | Used the libfdt in-memory binary API and verified the root model and recompilation. The cause of CLI truncation remains unconfirmed |
| F05 | The first module-name extractor expected NUL termination and returned an empty list | Inspected the bytes and matched separate lines instead. A regression checks the yingtian marker. Extracted names cannot establish driver loading |
| F06 | O1 memory and GPU interrupt descriptions conflicted with static O3 data | Recorded H2 and H3 as contradicted by the sample. Kept negative tests. No hardware writes attempted |
| F07 | Zig exited abnormally in a restricted Windows process with code -1073741819 | Tests passed with the same compiler version in a normal local build environment. The specific system call responsible remains unknown |
| F08 | QEMU launched on its own with relative paths. An absolute ROM path containing Chinese characters in the batch script produced Could not find ROM image before application entry | Used the same firmware copy and EFI binaries with fixed relative paths in the experiment's temporary directory. Reran emulation alone. All five passed. Encoding was never established as the sole cause |
| F09 | Static Q81A lacks initrd fields. The upstream fixed mailbox also lies outside declared RAM | Compared addresses without dereferencing them. Runtime evidence is required before inferring payload availability or a safe jump |

No physical device experiments took place. There are no records of a black screen, boot loop, desktop session or restoration of the stock OS.
