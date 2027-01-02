# UniXNU-XRING · Experiment index for 2B–4P

[简体中文](README.md) · **English** · [Project home](../README.en.md)

**[4P · Window selection after both range filters](4p/README.en.md)**　10,768 host candidates scored against synthetic maps based on Q18/Q81A static geometry. Hardware capacity remains unknown.

**[4O · Host check of outside-memory filtering](4o/README.en.md)**　48 comparisons with 4N and 22 boundary cases run isolated C functions with synthetic inputs. No device run.

**[4N · Outside-memory capacity](4n/README.en.md)**　24 DarwinBoot host cases. An extra table entry can reduce the amount retained by the XNU model. No device run.

**[4M · Disjoint DRAM in ADT](4m/README.en.md)**　15 host checks. Moving a bank leaves the decoded tree unchanged apart from the seed. Hardware ownership remains unknown.

**[3L · Libc feature header generation](3l/README.en.md)**　Three configurations reproduced; 15 macro fixtures plus missing-platform rejection; not a complete SDK.

**[3M · Public header generation and provenance](3m/README.en.md)**　33/33 isolated checks; complete SDK still unverified.

**[3N · Official distribution provenance](3n/README.en.md)**　Same release provenance and six unchanged inputs; target compatibility unverified.

**[3O · Release-aligned DriverKit dependency review](3o/README.en.md)**　10 metadata checks; no matching missing headers, dependency gap remains.

**[3P · Independent counter arithmetic](3p/README.en.md)**　162,817 synthetic host cases, zero mismatches; no hardware measurement.

**[3Q · Bounded event queue fairness](3q/README.en.md)**　255,212 synthetic sequential operations, zero mismatches; priority-starvation counterexample.

**[3R · Generic robust record parsing](3r/README.en.md)**　121,000 synthetic inputs, zero mismatches; 6,000 endian pairs.

**[3S · End-to-end standalone pipeline](3s/README.en.md)**　24,576 synthetic events, exact conservation and zero mismatches.

**[3T · Generic AArch64 user-mode execution](3t/README.en.md)**　21 verified public packages, ordinary static/dynamic AArch64 ELF executed; no target OS or hardware.

**[3U · AArch64 differential execution](3u/README.en.md)**　539,029 cases per linking configuration and full pipeline exactly match native records.

**[3V · Concurrent SPSC user-space queue](3v/README.en.md)**　2,052,000 synthetic threaded events, three builds, zero mismatches.

**[3W · Atomic feature differential](3w/README.en.md)**　Actual LL/SC vs LSE code generation and lower-feature emulated illegal-instruction counterexample.

**[3X · Optional feature selection](3x/README.en.md)**　16 actual generic emulated runs; 10 successes and six intentional rejections.

**[3Y · Cross-target static ABI evidence](3y/README.en.md)**　Three compiler targets; 81 layout observations and six incorrect-assumption rejections.

**[3Z · Static call ABI comparison](3z/README.en.md)**　Three compiler targets; variadic layout and narrow argument differences observed directly.

**[4A · Cross-target relocatable-object comparison](4a/README.en.md)**　Eight ordinary objects, 68 relocation entries and two actual invalid format controls.

**[4B · Actual AArch64 Linux ordinary linkage](4b/README.en.md)**　80,016 case executions, exact match and three negative links.

**[4C · Ordinary shared-library API](4c/README.en.md)**　60,012 input executions, exactly matching; five actual loading/API rejections.

**[4D · Ordinary weak-symbol comparison](4d/README.en.md)**　Eight objects; 80,032 Linux case executions match, two actual link errors reject.

**[4E · Weak archive member selection](4e/README.en.md)**　60,024 Linux case executions; explicit reference versus weak archive selection.

**[4F · Ordinary C++ virtual ABI comparison](4f/README.en.md)**　Class and thunk offsets differ across targets; 30,012 generic Linux/native executions match.

**[4G · Ordinary fixed-byte ABI boundary](4g/README.en.md)**　168,000 input executions; canonical outputs unaffected by differing internal layouts.

**[4H · Evidence gate](4h/README.en.md)**　30 exact evidence blobs, 18 rejection controls and explicit target readiness boundaries.

**[4K · Cross-architecture coverage](4k/README.en.md)**　Ordinary AArch64 Linux static/dynamic profiles, native comparison and five-run merge; no target system execution.

**[4L · Archive-cache interruption recovery](4l/README.en.md)**　Mocked single-writer failure reproduces a stale cache hit; seven candidate controls pass. No target build.

**[4J · Ordinary user-space coverage](${p}README.en.md)**　Verified public Clang 19 profile runtime; two runs, exact counters, missing and corrupt input rejections.

**[4I · Upstream update review](4i/README.en.md)**　Two upstream commits, 129 docs/catalog changes; no observed new build source or target evidence.

**[3K · Public headers](3k/README.en.md)**　3 pinned trees yielded partial declarations. Compilation paused for missing dependencies.

**[3J · TAPI-enabled ld64](3j/README.en.md)**　Valid stub linked, 3 negative cases rejected. No target execution.

**[3I · libtapi](3i/README.en.md)**　6 API cases matched expectations. Original ld64 ignored the valid stub.

**[3H · LLVM TextAPI](3h/README.en.md)**　6 stub cases matched expectations. ld64 compatibility remains unverified.

**[3G · Generated interfaces](3g/README.en.md)**　MIG and IIG generated text. The 2 syntax checks failed due to missing headers or declarations.

**[3F · Host headers](3f/README.en.md)**　Temporary prefix resolved 2 diagnostics and preserved 2 passing cases.

**[3E · Synthetic pipeline](3e/README.en.md)**　13 digests matched, archive round trip exact, 3 invalid inputs rejected.

**[3D · Host wrapper](3d/README.en.md)**　2 synthetic host links succeeded with 4 diagnostic cases retained.

**[3C · LZFSE](3c/README.en.md)**　3 exact round trips. A stored block bit change went undetected.

**[3B · IIG method selection](3b/README.en.md)**　Only the remote case emitted Sum_Invoke in the implementation. Generated code was not executed.

**[3A · IIG host generator](3a/README.en.md)**　Declaration and parse checks passed. Method implementation unverified.

**[2Z · MIG generation](2z/README.en.md)**　Sum interface generated. Unknown type rejected.

**[2Y · Archive replay](2y/README.en.md)**　All 3 archive cases passed. Dynamic linking remains blocked.

**[2X · cctools build](2x/README.en.md)**　Archive checks passed. ld64 requires libSystem.

**[2W · cctools host dependencies](2w/README.en.md)**　Both libraries built. Host linking and configuration passed. cctools build pending.

**[2V · Darwin archive linking](2v/README.en.md)**　LLVM 18 selected the required archive member. Pinned cctools remains unverified.

**[2U · Patched Clang verification](2u/README.en.md)**　All 4 features passed. Full toolchain verification pending.

**[2T · Clang configuration](2t/README.en.md)**　The 3136-step dry run passed. One limited build started. Compiler verification pending.

**[2S · LLVM source identity](2s/README.en.md)**　Restoring Git line endings in 6 files reproduced the pinned root tree. No compiler build.

**[2R · LLVM archive range check](2r/README.en.md)**　The new archive passed gzip validation. A Git tree mismatch stopped preparation before patching.

**[2Q · Clang source and patch round trip](2q/README.en.md)**　The Clang subtree matched. All 7 original files were restored after testing the patch. The full LLVM transfer timed out before compilation.

**[2P · Darwin archive indexes on Windows](2p/README.en.md)**　The ARM64 reference resolves in both archive orders. All four XNU feature queries returned false.

**[2O · Ordinary object-format and toolchain readiness](2o/README.en.md)**　Stock Clang emits Mach-O relocatable objects; the full UniXNU-specific toolchain is not installed, and isolated setup and peak resource needs remain unverified.

**[2N · Public board and memory-capacity evidence](2n/README.en.md)**　Public source and prior static samples each total 8 GiB; official RAM SKUs and target runtime remain unknown.

**[2M · Actual config-text generation](2m/README.en.md)**　Original doconf emitted the public template options; actual O3 configuration and runtime remain unknown.

**[2L · Early mapping reachability](2l/README.en.md)**　The template selects regular ARM64 files. Actual guard execution remains unknown.

**[2K · DRAM consumers](2k/README.en.md)**　Both early mapping paths reject a zero DRAM base if reached. O3 reachability remains unknown.

**[2J · Disjoint memory and ADT](2j/README.en.md)**　Both static samples total 8 GiB over a 65.5 GiB span. Actual memory ownership is unknown.

**[2I · Modules and board selection](2i/README.en.md)**　Four offline plans cover Q81A and Q18. The current ADT generator rejects the three static RAM ranges as direct input.

**[2H · ARM64 kernel page configuration](2h/README.en.md)**　The selected UniXNU branches give 16 / 16 and 4 / 4 KiB hardware / VM pairs. O3 support remains unknown.

**Research question**　Which early platform checks can the Pad 9 Pro Max and Xiaomi 18 Fold share? Both stock firmware samples describe the same CPU, PSCI, timer, GIC and memory configuration. Board selection, peripheral wiring and memory ownership require separate verification. We have run neither physical O3 hardware nor macOS.

Run `python -B stages/review.py` from the repository root. It needs only the Python 3.11 standard library and works offline without firmware. It checks relationships among public evidence, the 2E diagnostic sequence and 4 negative log cases, then runs 10 test groups for 2F and 13 for 2G. It skips Zig recompilation, OTA extraction and QEMU startup. In this mode firmware identity checks compare only archived digests. To reconstruct actual files, see the [reproduction steps](reproduce.en.md).

[Stage dependency graph](index.json) · [Passed checks and exit codes](evidence/tests.json) · [Evidence checksums](records.py) · [2A baseline](../docs/uefi.en.md)

| Stage | Historical experiment and result | Public evidence |
| --- | --- | --- |
| [2B](2b/check.py) | Only Q81A passed the original board check among 7 inputs | [Device matrix](evidence/matrix.json) |
| [2C](2c/extract.py) | Independent phone and original tablet packages shared the base tree. Only the Q18 overlay differed among 11 entries | [Field and wiring differences](evidence/differences.json) |
| [2D](2d/o3.py) | 8 host check groups passed. Selected descriptions matched across boards | [Shared fields and digests of both independent inputs](evidence/common.json) |
| [2E](2e/reader.zig) | 8 Zig tests passed, including 2 from the original module. One virtual boot produced 67 diagnostic lines | [Filtered diagnostics](evidence/2e.txt) |
| [2F](2f/contract.py) | A separate second virtual boot recorded 63 descriptors. All 10 offline test groups passed | [Memory map values](evidence/2f.txt) |
| [2G](2g/granules.py) | 13 test groups passed. Interval and per-4 KiB algorithms agreed | [Statistics for three granule sizes](evidence/geometry.json) |

## 2B · Comparison devices

| Device | Board and codename | Role |
| --- | --- | --- |
| Pad 9 Pro Max | Q81A · yingtian · O3 | Original target. 2A accepts only this board |
| Xiaomi 18 Fold | Q18 · lhasa · O3 | 2B used the tablet package overlay. From 2C onward we used an independent phone package |
| Pad 7S Pro, Pad 7 Ultra | O81A · violin, O80 · jinghu · O1 | Port DTS files from [pinned upstream revisions](../research/sources.json) supply cross-generation negative cases |
| Xiaomi 15S Pro | O2S · dijun · O1 | Unsampled candidate for comparing methods only |
| Pad 9 Pro | Q81 · shuntian · Qualcomm | Separate platform, unsampled. Similar names cannot establish a Q81A match |

Sources include [Xiaomi's public branch list](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/README/README.md), [O3 board sources](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3) and a [third-party model index](https://github.com/KHwang9883/MobileModels/blob/master/brands/xiaomi_cn.md). [Identity tests](2b/boundary.zig) also cover Q1, whose retail model remains unconfirmed, and two synthetic negatives changing only model or only compatible. No physical device identity has been authenticated.

## 2C · What independent firmware changed

Tablet OS4.0.100.3.XBMCNXM and phone OS4.0.100.1.XPNCNXM came from different OTAs. For the phone we fetched only metadata, verification properties and ranges for two partitions. We verified 12 dtbo operations, 98 vendor_boot operations and both partition digests. The full package signature remains unchecked. After matching overlays by id, rev and model, the independently merged Q18 tree had an additional amg_flip1 preset value of 4 compared with the proxy sample. This may be version-specific. The tablet entry still rejected the [independent phone sample](2c/boundary.zig).

The [board comparison](2c/compare.py) found 3147 path differences including symbols and reference renumbering. This count cannot measure hardware differences. [After resolving references](2c/wiring.py), tablet UFS showed a GPIO 66 configuration, USB peripheral and signal parameters differed, and the phone display chain included an additional dsi_display1. Touch and panel match strings also differed.

## 2D · Shared parsing and separate board selection

The [identity check](2d/profiles.py) requires the expected board, both root strings and the merged sample digest to match. The [verifier](2d/verify.py) covers swapped boards, the old Q18 sample, O1, other boards, corrupt inputs and field errors. Both CPU topologies are 4+4+2. Both specify SMC for PSCI and timer PPIs in the order 13, 14, 11, 10. Both have the same three static RAM ranges and 44 reservation children. Actual interrupts, SMC calls and memory allocation remain untested.

## 2E · One virtual boot and three sources

The [diagnostic](2e/probe.zig) first reads the generic virt device tree from QEMU's UEFI table, then the embedded Q81A and Q18 samples separately. Each sample produces 23 description lines. The environment uses a dual-core Cortex-A72, TCG, GICv3, 512 MiB and EDK II without emulating O3 peripherals.

| Observation | VM firmware table | Static replays of both boards |
| --- | --- | --- |
| CPU and PSCI | 2 cores, HVC | 10 cores, SMC |
| Two GIC bases | 0x08000000, 0x080a0000 | 0xddc00000, 0xddc80000 |
| RAM ranges | 1 | 3 |
| Fixed, dynamic and placeholder nodes | 0, 0, 0 | 31, 12, 1 |

The virtual timer frequency was 62500000 Hz. For the UEFI memory map, 2E recorded only the total entry count. [Log validation](2e/verify.py) rejects mixed sources, altered dynamic request counts, changed PSCI values and missing return markers. In both virtual experiments the monitor ended the VM after return to the firmware menu. Both processes exited with code 0.

## 2F · Address ranges and handoff limits

A [separate read-only capture](2f/snapshot.zig) read the memory map before printing. It contained 3024 bytes with stride 48. Original indices 61 and 62 describe low-address MMIO, so sorting by address retains the original indices. The other 61 entries cover virtual RAM. Type 7 totals 494407680 bytes. This snapshot cannot establish allocatable O3 space or a final handoff map.

Each board's static data includes 30 enabled fixed ranges, 7 enabled dynamic requests, 1 empty placeholder and 6 disabled nodes. Dynamic requests total 412745728 bytes. Actual addresses remain unknown. A window does not imply allocation. [Synthetic tests](2f/test_contract.py) check only units, bit width, bounds and conflicts in a single-segment model. We did not serialize boot_args, call ExitBootServices or use an Android device tree as an Apple device tree.

See [UEFI 2.11 section 7](https://uefi.org/specs/UEFI/2.11/07_Services_Boot_Services.html), [device tree reservations](https://devicetree-specification.readthedocs.io/en/latest/chapter3-devicenodes.html), [XNU ARM64 boot fields](https://github.com/apple-oss-distributions/xnu/blob/main/pexpert/pexpert/arm64/boot.h#L56-L74) and [Apple device tree definitions](https://github.com/apple-oss-distributions/xnu/blob/main/pexpert/pexpert/device_tree.h#L72-L83).

## 2G · 16 KiB remains a candidate

[UEFI page counts](https://uefi.org/specs/UEFI/2.11/07_Services_Boot_Services.html) use units of 4096 bytes. [Arm translation granules](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/LearnTheArchitecture-MemoryManagement-101811_0100_00_en.pdf#page=18) depend on the processor and configuration. Check XNU's [hardware page settings](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/arm64/proc_reg.h#L1672-L1678) and [reported VM page size](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/arm/vm_param.h#L63-L99) separately. The [UniXNU reference configuration](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/arm64e.md#L32) cannot establish O3 support for the same combination.

The [per-unit cross-check](2g/test_granules.py) covers 147457 units of 4 KiB in the virtual snapshot. Counts include only complete homogeneous ranges of type 7 with attribute mask 0x8. EFI attribute masks cannot establish the CPU's active cache settings.

| Candidate granule | Complete homogeneous QEMU bytes | Excluded type 7 edge bytes | O3 fixed reservation boundaries |
| --- | ---: | ---: | --- |
| 4 KiB | 494407680 | 0 | All aligned |
| 16 KiB | 494354432 | 53248 | All aligned |
| 64 KiB | 494206976 | 200704 | One granule spans two no-map ranges |

The 64 KiB case crosses a boundary at 0x137f8000. Both sides are reserved. This cannot quantify loss on hardware. The highest static O3 RAM range ends at 0x1060000000 exclusive. Representing the addresses requires at least 37 bits, which does not imply a selectable 37-bit mode. Gaps between the three RAM ranges prevent deriving XNU memory size directly from the end-to-end span.

## Failures and outstanding conditions

- The same-package Q18 from 2B cannot replace an independent sample. Subsequent digest checks retain the 2C negative case.
- The first 2D test expected the wrong CPU mapping error type. The forward variant hit the numbering check first. The reverse variant hit the duplicate reference check. Both remain in the suite.
- In 2E a one-character transcription error in the initial digest stopped input validation. We corrected it against the original data. A restricted-environment Zig test and formatting run exited with 3221225477 and 1 respectively. Both later passed locally. The cause remains unconfirmed.
- The independent 2F snapshot supplies per-entry fields missing from 2E. It cannot establish identical maps across boots. The first archive review failed because tuples and JSON arrays differed in representation. Restoring the JSON handoff resolved the failure.
- Target XNU build options, actual translation capabilities, firmware runtime memory map, reservation placement and ownership, virtual mappings and Apple device tree lifetime remain unknown. Static material alone cannot resolve them.

The [repository license](../LICENSE) covers original contributions. Upstream sources, specifications, tools, firmware and other third-party material retain their respective rights. This directory distributes no stock images, device tree binaries, VM firmware, kernels or device logs.
