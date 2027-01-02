# UniXNU-XRING

[简体中文](README.md) · **English**

**[4P · Window selection after both range filters](stages/4p/README.en.md)**　10,768 host candidates scored against synthetic maps based on Q18/Q81A static geometry. Hardware capacity remains unknown.

**[4O · Host check of outside-memory filtering](stages/4o/README.en.md)**　48 comparisons with 4N and 22 boundary cases run isolated C functions with synthetic inputs. No device run.

**[4N · Outside-memory capacity](stages/4n/README.en.md)**　24 DarwinBoot host cases. An extra table entry can reduce the amount retained by the XNU model. No device run.

**[4M · Disjoint DRAM in ADT](stages/4m/README.en.md)**　15 host checks. Moving a bank leaves the decoded tree unchanged apart from the seed. Hardware ownership remains unknown.

**[3L · Libc feature header generation](stages/3l/README.en.md)**　Three configurations reproduced; 15 macro fixtures plus missing-platform rejection; not a complete SDK.

**[3M · Public header generation and provenance](stages/3m/README.en.md)**　33/33 isolated checks; complete SDK still unverified.

**[3N · Official distribution provenance](stages/3n/README.en.md)**　Same release provenance and six unchanged inputs; target compatibility unverified.

**[3O · Release-aligned DriverKit dependency review](stages/3o/README.en.md)**　10 metadata checks; no matching missing headers, dependency gap remains.

**[3P · Independent counter arithmetic](stages/3p/README.en.md)**　162,817 synthetic host cases, zero mismatches; no hardware measurement.

**[3Q · Bounded event queue fairness](stages/3q/README.en.md)**　255,212 synthetic sequential operations, zero mismatches; priority-starvation counterexample.

**[3R · Generic robust record parsing](stages/3r/README.en.md)**　121,000 synthetic inputs, zero mismatches; 6,000 endian pairs.

**[3S · End-to-end standalone pipeline](stages/3s/README.en.md)**　24,576 synthetic events, exact conservation and zero mismatches.

**[3T · Generic AArch64 user-mode execution](stages/3t/README.en.md)**　21 verified public packages, ordinary static/dynamic AArch64 ELF executed; no target OS or hardware.

**[3U · AArch64 differential execution](stages/3u/README.en.md)**　539,029 cases per linking configuration and full pipeline exactly match native records.

**[3V · Concurrent SPSC user-space queue](stages/3v/README.en.md)**　2,052,000 synthetic threaded events, three builds, zero mismatches.

**[3W · Atomic feature differential](stages/3w/README.en.md)**　Actual LL/SC vs LSE code generation and lower-feature emulated illegal-instruction counterexample.

**[3X · Optional feature selection](stages/3x/README.en.md)**　16 actual generic emulated runs; 10 successes and six intentional rejections.

**[3Y · Cross-target static ABI evidence](stages/3y/README.en.md)**　Three compiler targets; 81 layout observations and six incorrect-assumption rejections.

**[3Z · Static call ABI comparison](stages/3z/README.en.md)**　Three compiler targets; variadic layout and narrow argument differences observed directly.

**[4A · Cross-target relocatable-object comparison](stages/4a/README.en.md)**　Eight ordinary objects, 68 relocation entries and two actual invalid format controls.

**[4B · Actual AArch64 Linux ordinary linkage](stages/4b/README.en.md)**　80,016 case executions, exact match and three negative links.

**[4C · Ordinary shared-library API](stages/4c/README.en.md)**　60,012 input executions, exactly matching; five actual loading/API rejections.

**[4D · Ordinary weak-symbol comparison](stages/4d/README.en.md)**　Eight objects; 80,032 Linux case executions match, two actual link errors reject.

**[4E · Weak archive member selection](stages/4e/README.en.md)**　60,024 Linux case executions; explicit reference versus weak archive selection.

**[4F · Ordinary C++ virtual ABI comparison](stages/4f/README.en.md)**　Class and thunk offsets differ across targets; 30,012 generic Linux/native executions match.

**[4G · Ordinary fixed-byte ABI boundary](stages/4g/README.en.md)**　168,000 input executions; canonical outputs unaffected by differing internal layouts.

**[4H · Evidence gate](stages/4h/README.en.md)**　30 exact evidence blobs, 18 rejection controls and explicit target readiness boundaries.

**[4K · Cross-architecture coverage](stages/4k/README.en.md)**　Ordinary AArch64 Linux static/dynamic profiles, native comparison and five-run merge; no target system execution.

**[4L · Archive-cache interruption recovery](stages/4l/README.en.md)**　Mocked single-writer failure reproduces a stale cache hit; seven candidate controls pass. No target build.

**[4J · Ordinary user-space coverage](${p}README.en.md)**　Verified public Clang 19 profile runtime; two runs, exact counters, missing and corrupt input rejections.

**[4I · Upstream update review](stages/4i/README.en.md)**　Two upstream commits, 129 docs/catalog changes; no observed new build source or target evidence.

**[3K · Public headers](stages/3k/README.en.md)**　3 pinned trees yielded partial declarations. Compilation paused for missing dependencies.

**[3J · TAPI-enabled ld64](stages/3j/README.en.md)**　Valid stub linked, 3 negative cases rejected. No target execution.

**[3I · libtapi](stages/3i/README.en.md)**　6 API cases matched expectations. Original ld64 ignored the valid stub.

**[3H · LLVM TextAPI](stages/3h/README.en.md)**　6 stub cases matched expectations. ld64 compatibility remains unverified.

**[3G · Generated interfaces](stages/3g/README.en.md)**　MIG and IIG generated text. The 2 syntax checks failed due to missing headers or declarations.

**[3F · Host headers](stages/3f/README.en.md)**　Temporary prefix resolved 2 diagnostics and preserved 2 passing cases.

**[3E · Synthetic pipeline](stages/3e/README.en.md)**　13 digests matched, archive round trip exact, 3 invalid inputs rejected.

**[3D · Host wrapper](stages/3d/README.en.md)**　2 synthetic host links succeeded with 4 diagnostic cases retained.

**[3C · LZFSE](stages/3c/README.en.md)**　3 exact round trips. A stored block bit change went undetected.

**[3B · IIG method selection](stages/3b/README.en.md)**　Only the remote case emitted Sum_Invoke in the implementation. Generated code was not executed.

**[3A · IIG host generator](stages/3a/README.en.md)**　Declaration and parse checks passed. Method implementation unverified.

**[2Z · MIG generation](stages/2z/README.en.md)**　Sum interface generated. Unknown type rejected.

**[2Y · Archive replay](stages/2y/README.en.md)**　All 3 archive cases passed. Dynamic linking remains blocked.

**[2X · cctools build](stages/2x/README.en.md)**　Archive checks passed. ld64 requires libSystem.

**[2W · cctools host dependencies](stages/2w/README.en.md)**　Both libraries built. Host linking and configuration passed. cctools build pending.

**[2V · Darwin archive linking](stages/2v/README.en.md)**　LLVM 18 selected the required archive member. Pinned cctools remains unverified.

**[2U · Patched Clang verification](stages/2u/README.en.md)**　All 4 features passed. Full toolchain verification pending.

**[2T · Clang configuration](stages/2t/README.en.md)**　The 3136-step dry run passed. One limited build started. Compiler verification pending.

**[2S · LLVM source identity](stages/2s/README.en.md)**　Restoring Git line endings in 6 files reproduced the pinned root tree. No compiler build.

**[2R · LLVM archive range check](stages/2r/README.en.md)**　The new archive passed gzip validation. A Git tree mismatch stopped preparation before patching.

**[2Q · Clang source and patch round trip](stages/2q/README.en.md)**　The Clang subtree matched. All 7 original files were restored after testing the patch. The full LLVM transfer timed out before compilation.

**[2P · Darwin archive indexes on Windows](stages/2p/README.en.md)**　The ARM64 reference resolves in both archive orders. All four XNU feature queries returned false.

**[2O · Ordinary object-format and toolchain readiness](stages/2o/README.en.md)**　Stock Clang emits Mach-O relocatable objects; the full UniXNU-specific toolchain is not installed, and isolated setup and peak resource needs remain unverified.

**[2N · Public board and memory-capacity evidence](stages/2n/README.en.md)**　Public source and prior static samples each total 8 GiB; official RAM SKUs and target runtime remain unknown.

**[2M · Actual config-text generation](stages/2m/README.en.md)**　Original doconf emitted the public template options; actual O3 configuration and runtime remain unknown.

**[2L · Early mapping reachability](stages/2l/README.en.md)**　The template selects regular ARM64 files. Actual guard execution remains unknown.

**[2K · DRAM consumers](stages/2k/README.en.md)**　Both early mapping paths reject a zero DRAM base if reached. O3 reachability remains unknown.

**[2J · Disjoint memory and ADT](stages/2j/README.en.md)**　Both static samples total 8 GiB over a 65.5 GiB span. Actual memory ownership is unknown.

**[2I · Modules and board selection](stages/2i/README.en.md)**　Four offline plans cover Q81A and Q18. The current ADT generator rejects the three static RAM ranges as direct input.

**[2H · ARM64 kernel page configuration](stages/2h/README.en.md)**　The selected UniXNU branches give 16 / 16 and 4 / 4 KiB hardware / VM pairs. O3 support remains unknown.

**Xiaomi Pad 9 Pro Max · XRING O3 · Q81A · Feasibility of a native macOS port**

Independent bring-up research for Xiaomi Pad 9 Pro Max. An AArch64 UEFI diagnostic runs under QEMU/EDK II. No device boot, UniXNU handoff or macOS result has been demonstrated.

[Feasibility](docs/feasibility.en.md) · [Reproduction guide](docs/reproduce.en.md) · [Experiments and failures](docs/experiments.en.md) · [Device evidence](docs/devices.en.md) · [Knowledge graph](research/graph.json)

## Current findings

**[Stages 2B–4P · Research index and review](stages/README.en.md)** We compared independent firmware samples from the Pad 9 Pro Max and Xiaomi 18 Fold, ran read-only diagnostics, modeled memory handoff and analyzed page granularity. Live observations in QEMU describe a generic ARM64 VM. Both boards are represented by static samples only. Neither has boot evidence from physical hardware. [Offline checks](stages/review.py) · [Stage relationships and evidence](stages/index.json)

**Stage 2A · The ARM64 UEFI diagnostic ran in QEMU and returned to the firmware menu.** All 5 emulated scenarios and 5 Zig tests passed. Q81A data came from an embedded stock device tree sample. Boot, Recovery, desktop access and peripherals remain unverified on hardware. This repository has no flashable package. Never write intermediate files to a device.

[UEFI build and verification](docs/uefi.en.md) · [Zig source](uefi/) · [Experiment data](research/uefi.json) · [Serial logs](research/uefi-serial.txt)

In the `OS4.0.100.3.XBMCNXM` sample, the tools identified Q81A among 11 overlays, merged the device tree and compared it with public configurations for two O1 tablets. All three have 10 CPU nodes, the same PSCI calling convention and the same architected timer interrupt numbers. **The O1 boot address cannot be reused as is.** The reference board's recorded `0x200000` falls inside a reserved region in the static O3 tree. GIC, UFS, USB and GPU register addresses also differ.

| Device | Work completed here | Native macOS evidence on hardware |
| --- | --- | --- |
| Pad 9 Pro Max · yingtian | Verified six stock OTA partitions, recompiled the device tree and replayed it in QEMU | None |
| Xiaomi 18 Fold · lhasa | Verified two partitions from an independent OTA, compared static data and tested cross-board rejection | None |
| Pad 7S Pro · violin | Compiled upstream DTS and compared interrupts, memory and peripherals | Cited revision reports only iPadOS progress on hardware |
| Pad 7 Ultra · jinghu | Compiled upstream DTS and checked the shared O1 description | Host checks only in the cited revision |

## Quick verification

With Python 3.11 you can check the public data and parsers offline after cloning. The full device tree build requires about 96 MB of additional public inputs. See the [reproduction guide](docs/reproduce.en.md).

```sh
git clone https://github.com/Iristar16/UniXNU-XRING.git
cd UniXNU-XRING
python -m unittest -v
python -B stages/review.py
```

| Entry point | Purpose |
| --- | --- |
| [fetch.py](fetch.py) and [sources.json](research/sources.json) | Pin 31 inputs from 7 repositories by commit and SHA-256 |
| [ota.py](ota.py) and [ota.json](research/ota.json) | Download selected ranges, verify and reconstruct partitions. The manifest identifies metadata-only entries |
| [board.py](board.py) and [board.json](research/board.json) | Parse boot headers, EFI, DTB and DTBO and merge board settings |
| [build.py](build.py) and [comparison.json](research/comparison.json) | Compile DTBs for three devices, compare resources and detect reserved-region conflicts |
| [efi_lab.py](efi_lab.py) and [test_efi_lab.py](test_efi_lab.py) | Cross-compile ARM64 EFI and verify evidence of boot and return in the emulator |
| [test_research.py](test_research.py) | Test corrupt inputs, architecture mismatches, address boundaries, differences between devices and evidence chains |
| [graph.json](research/graph.json) | Trace devices, chips and hypotheses to individual evidence fields |

## Contributing

We welcome redacted evidence for other OS versions and memory configurations. Use the [device evidence template](docs/devices.en.md#evidence-submission-template) to document the sample, source, method, results and outstanding checks. Keep stock images, keys, device identifiers and unredacted logs out of submissions.

This independent community project has no affiliation with Xiaomi, Apple or [upstream UniXNU](https://github.com/UniXNU/UniXNU). The [MIT + NO ANTHROPIC License (MITNA-1.0)](LICENSE) covers original code and documentation here. It is a source-available license without OSI approval. Rights previously granted under the [MIT License](https://github.com/Iristar16/UniXNU-XRING/blob/4769345e444bfeb03f8bc48d5fd80f11e80c6868/LICENSE) remain in effect. Third-party projects and firmware retain their own licenses. Download them as needed into the ignored `local/` directory.
