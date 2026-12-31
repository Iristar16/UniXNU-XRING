# 4A · Ordinary cross-target relocatable symbols and relocations

Two original ordinary C translation units (provider and consumer) were compiled with the public Clang 19.1.7 from 3Y for AArch64 Linux ELF and Apple arm64 Mach-O, using PIC and non-PIC options. Three additional public LLVM packages (17,307,528 bytes) authenticated by the same official signed index were extracted privately without root. One official package initially returned HTTP 503; retrying the same official URL once succeeded with indexed size, SHA-256 and package metadata verified. No system installation or third-party binary redistribution.

## Static results

Four target/option combinations produce two relocatable objects each (eight objects and 68 relocation entries). Each consumer has three unresolved ordinary external names (public_add, public_pointer, public_value), all defined by the corresponding provider; bias and local_value remain local. Apple objects prefix public C symbol names with underscores. Names are normalized for comparison only; no linking is performed.

| Fixture semantics | AArch64 ELF | arm64 Mach-O |
|---|---|---|
| External function call | R_AARCH64_CALL26 | ARM64_RELOC_BRANCH26 |
| Pointer data | R_AARCH64_ABS64 | ARM64_RELOC_UNSIGNED (8-byte field here) |
| PIC external data reference | ADR_GOT_PAGE / LD64_GOT_LO12_NC | GOT_LOAD_PAGE21 / GOT_LOAD_PAGEOFF12 |
| Local data reference | ADR_PREL_PG_HI21 etc. | PAGE21 / PAGEOFF12 |

In this fixture, ELF non-PIC references to the two external data names no longer use GOT relocation categories. Apple consumer relocation records match across the PIC/non-PIC flags. This is an observed property of the fixed targets and source rather than a general compiler or relocation guarantee.

Two actual format controls (a truncated object and passing Mach-O to the ELF-specific readelf) are rejected. Four abstract missing-provider set comparisons identify the absent name; they are not linker errors. Repeated static records match. No SDK, target linking, target execution or device access.

[Original provider](provider.c) · [consumer](consumer.c) · [Static probe](probe.py) · [Results](checks.json) · [Additional package manifest](manifest.json). Actual relocatable-object static evidence only, not target linking, hardware or macOS boot.
