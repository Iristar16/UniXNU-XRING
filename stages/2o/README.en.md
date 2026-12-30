# Stage 2O: public toolchain and ordinary object-format checks

This stage checks public toolchain prerequisites, ordinary compiler interfaces and relocatable objects only. It does not involve a physical device, firmware, SDK, kernel, boot or signing operations.

## Observed experiment

Ubuntu 24.04 Clang 18.1.3 compiled one original dependency-free function into an ARM64 Mach-O relocatable object (536 bytes) and an AArch64 ELF relocatable object (1064 bytes). The independent `file` utility and Python header classifier agreed. Neither object was linked or executed; temporary objects were automatically removed. Rerun `probe.py`; `test_probe.py` uses fabricated headers to reject incorrect architectures, truncation and nonrelocatable types.

From the repository root, run `python3 -B stages/2o/probe.py` and `python3 -B -m unittest discover -s stages/2o -p test_probe.py -v` to reproduce the checks.

## Upstream dependencies and remaining gates

- Pinned UniXNU `bd69c18a676cbd106c6b0ec2ca0903cbbac884a1` [requirements](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/guide/requirements.md) and [installer](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py) require project-patched Clang, not stock Clang.
- LLVM is pinned to `58c46bae21181fb4240cf964461bea738d96d50e`. Its [version file](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/cmake/Modules/LLVMVersion.cmake) reports 24.0.0git; its [license](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/LICENSE.TXT) is Apache-2.0 with LLVM Exceptions.
- cctools-port `1030.6.3-ld64-956.6` resolves to `627072c3720a03efd0ce061161c10b0ca09b8fc7`; its [README](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/README.md) and [APSL 2.0 notice](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/APPLE_LICENSE) were checked, without implying one license for every file. UniXNU's root license is BSD-2-Clause-Patent; third-party terms remain separate.
- `ld64.lld-18` was present, but `llvm-config`, `mig`, `iig`, and `lipo` were not. Relocatable format support proves neither project-specific compiler behavior nor linking compatibility.
- UniXNU's public Releases query returned no items; nine visible CI artifacts held website files and logs. No verifiable prebuilt specialized toolchain was found in this check. LLVM 23.1.8 public Linux X64 archives are approximately 1.2–2.0 GB compressed and the source archive is about 179 MB, a scale comparison only. They are not the pinned version and were not downloaded.

## Installation cost and decision

Upstream supports custom prefix, `UNIXNU_TOOLCHAIN`, `TMPDIR`, `--check`, `--package-manager none`, and job count. Normal installation nevertheless writes system-level shims; this is not a purely user-level isolated installation. Upstream notes that the LLVM build tree uses several GB. The specified build limits Clang to AArch64 and installs its resources; the actual full build peak remains unmeasured. Free capacity on other fixed volumes does not automatically increase physical space available to an existing WSL virtual disk. A suitable isolated workspace with an explicit capacity budget and legitimate permissions should be selected before validating dependencies. No specialized tools were installed, no global changes made, and neither specialized toolchain nor target build readiness is claimed.
