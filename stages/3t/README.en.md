# 3T · Generic AArch64 user-space cross-architecture verification

**Ordinary AArch64 Linux user-space ELF executables were compiled and executed on an x86_64 Debian host.** This is an isolated public-toolchain experiment, not evidence of XRING hardware, Darwin or macOS boot.

## Provenance and isolation

- The [official Debian trixie repository](https://deb.debian.org/debian/dists/trixie/) InRelease was verified with the host's Debian archive keyring; three signatures verified. Authenticated Release date: 2026-11-21.
- The amd64 Packages.xz length and SHA-256 match the signed metadata. All 21 public packages (118,059,116 bytes) match their indexed sizes and SHA-256 values and package-internal names, versions and architectures. Extraction occurred in an isolated directory only; no maintainer scripts, system installation, binfmt registration or security-setting changes. Original package licenses are retained with the packages; third-party binaries are not redistributed.
- GCC 14.2.0 (aarch64-linux-gnu), binutils 2.44, QEMU user 10.0.13. Initial assembly failed because the isolated host libraries were not in its dynamic-library search path. Passing the extracted host library directory only to compiler subprocesses resolved it without changing the host's global environment.

## Experiment

| Build/execution | ELF machine | Result |
|---|---|---|
| Native x86_64 | 62 | `0316653ccfdaa989` |
| AArch64 static, QEMU user | 183 | same |
| AArch64 dynamic, QEMU user with isolated public AArch64 libc | 183 | same |
| Independent arithmetic reference | — | same |

Three negative controls (invalid architecture option, x86_64 executable in AArch64 emulator, non-ELF file) were all rejected. Two complete result records were byte-identical. Harmless arithmetic only; no device, real hardware register, kernel or boot payload was involved.

[Package and signature evidence](manifest.json) · [Isolated extraction script](prepare.py) · [Original arithmetic fixture](arith.c) · [Execution probe](probe.py) · [Results](checks.json).

Next, reuse the standalone 3P–3S application experiments for independent differential testing in AArch64 Linux user-mode emulation. This is still not proof of target-device or target-OS compatibility.
