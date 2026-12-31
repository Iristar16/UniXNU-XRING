# 3Y · Cross-target ABI layout evidence from one public Clang

**The same ordinary freestanding C source was actually compiled for three targets.** Unlike the earlier compiler work in 2O/2U, this experiment compares elementary ABI representations rather than merely proving that a file format can be emitted.

Seven public packages (57,472,972 bytes) from the authenticated 3T Debian trixie index were verified by size, hash and package metadata, then extracted independently to obtain Clang 19.1.7 (Debian 3+b1). No system installation or Apple SDK was used. Each target was compiled with -ffreestanding and -nostdinc; no target linking or execution occurred.

| Observation (bytes except precision bits) | x86_64 Linux | AArch64 Linux | arm64 Apple macOS 13 target |
|---|---:|---:|---:|
| Pointer | 8 | 8 | 8 |
| long double size | 16 | 16 | 8 |
| long double alignment | 16 | 16 | 8 |
| long double significand precision | 64 | 113 | 53 |
| Ordinary structure containing long double | 48 | 48 | 32 |
| Structure value/id/ptr offsets | 16/32/40 | 16/32/40 | 8/16/24 |

Twenty-seven size, alignment, offset and numeric-format observations per target (81 total) were extracted from LLVM IR constants. Object headers identify Linux x86_64 ELF, AArch64 ELF and Apple arm64 Mach-O (MH_OBJECT). Nine static assertion cases produced three correct long-double size passes and six rejections of incorrect sizes or 32-bit pointer assumptions. Two complete observation records were byte-identical.

**Significance:** identical instruction-set family, pointer width and source do not guarantee ABI compatibility; even equal storage sizes do not establish identical numeric formats. Raw structure memory is not a defined cross-target protocol. These are static compiler-target observations, not evidence of actual Apple libraries, SDK, XRING hardware, macOS system building or booting.

[Package manifest from authenticated index](manifest.json) · [Isolated extraction](prepare.py) · [Original layout fixture](layout.c) · [Static probe](probe.py) · [Full comparisons](checks.json). Original experiment and metadata only; no third-party packages or target binaries redistributed.
