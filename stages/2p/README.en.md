# 2P · Checking Darwin archive indexes on Windows

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Observed result**　Two independent builds produced the same 1016-byte archive. After reversing member order the checker still found the unique definition for the caller's external reference. Ordinary Clang reported no XNU-specific features on either target. The experiment stopped at static archiving and inspection.

[Experiment](probe.py) · [Format reader](darwin.py) · [Tests](test_darwin.py) · [Versions](sources.json) · [Observations](results.json) · [Checks](checks.json)

## From an object header to an external reference

[2O](../2o/README.en.md) verified the format of individual relocatable objects. We used `/potato-sharpen` to narrow the question to one cross-object call. Can a compiler, archiver and independent reader corroborate it without linking, and can a wrong index invalidate the result? We tried two library members first and selected checks that distinguish a missing index from a wrong one.

| Observation | Result |
| --- | --- |
| Original header-free C, `arm64-apple-macos11` | Caller 416 bytes, provider and unrelated member 376 bytes each |
| Caller outside the archive | `_sample` refers to undefined `_scale` with one external `ARM64_RELOC_BRANCH26` |
| Normal and reversed order | Both resolve to `provider.o`. The archive bytes change on reversal |
| Unindexed control | 904 bytes. Both archives give identical `ar t` lists. The independent tool lists `__.SYMDEF` only for the indexed archive |
| Reconstruction | After `ranlib` the archive matches the directly indexed one byte for byte. Objects and archive rebuilt in a separate directory have identical sizes and SHA-256 digests |

We read the caller using [Mach-O symbol types](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L300-L321), [symbol entries](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L1080-L1086), [relocation fields](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L1042-L1046) and [branch type](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L450-L464). Exported definitions are compared against the [writer layout](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/ArchiveWriter.cpp#L668-L704), [member offsets](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/Archive.cpp#L1175-L1182) and [string table](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/Archive.cpp#L1292-L1306). Independent `bsdtar` reads the index and both members to standard output for byte comparisons. Our reader checks the symbol-to-offset relationship. It accepts only the fixture's single text section, ordinary ARM64 objects, extended member names and small Darwin index. Rejecting duplicate definitions is a uniqueness requirement of this experiment.

## Failure boundaries and tools

- The reader rejected 6 cases covering no index, no provider, duplicate definitions, a mixed x86_64 member, swapped target offsets and truncation. The first 4 use real archives and the last 2 mutate copies in memory. An archive command can succeed while the result fails our requirements. [Archiver options](https://llvm.org/docs/CommandGuide/llvm-ar.html) `s` and `S` control the index comparison.
- [Upstream pins](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L27-L28) for UniXNU `bd69c18` specify LLVM `58c46ba`. Those sources serve only to check formats and requirements. Actual tools were Clang and the LLVM archiver 19.1.7 bundled with Zig 0.14.1. This Zig did not recognize the `ld64.lld` subcommand. No linker was invoked.
- The [installer target](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L212-L228) `arm64e-apple-macos26.0` was compared by preprocessing alone. Both targets define `__aarch64__` and only the latter defines `__arm64e__`. The two positive controls for ordinary builtins and attributes passed. The [installer query](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L49-L49) for `__builtin_xnu_type_summary` and the other 3 features in the [patch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/llvm-xnu-builtin-type.patch#L1-L8) all returned false. No patch was applied. Target macros establish only frontend target recognition.

## Reproduction and stopping point

Windows x64, Python 3.11.9 standard library, the 0.14.1 Windows x86_64 package from the [official Zig index](https://ziglang.org/download/index.json) and bsdtar 3.8.9 provided by system `tar`. The measured package digest matches the index and the executable matches the packaged one. Replace `ZIG_EXE` with the local Zig executable path and run from the repository root. Quote paths with spaces. Use `--tar` to specify bsdtar if needed. No WSL installation, SDK or system configuration changes are required.

```sh
python -B stages/2p/probe.py --zig ZIG_EXE
python -B stages/2p/probe.py --zig ZIG_EXE --check
python -B stages/2p/test_darwin.py -v
python -B -m unittest discover -s stages/2o -p test_probe.py -v
```

`/potato-verify` checked both probe commands. Each made 27 host tool calls in the main trial and 4 in the independent rebuild, all exiting 0. Another 10 format tests and 5 existing tests passed. `--check` compares the full record including tool versions and digests. Differences on other hosts require separate interpretation. Compilation uses temporary directories cleaned on exit. The repository retains only source, public version references and summaries.

The specialized toolchain still needs an isolated workspace, pinned inputs and a verified build-space budget. The next evidence needed is an actual pass of the feature gate by the required compiler. Linker extraction, target ABI, XNU builds and O3 hardware remain unverified. No boot files were generated, no target code ran and no device was accessed. Original work retains the [project license](../../LICENSE). Upstream licenses are unchanged.
