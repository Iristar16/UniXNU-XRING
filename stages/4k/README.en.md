# 4K: Ordinary AArch64 Linux and host coverage comparison

This extends 4J with cross-architecture reproducibility of the same original fixture, using ordinary AArch64 Linux user-space QEMU and native x86_64 Linux only. No target OS, actual device, kernel or physical hardware involved.

- The authenticated Debian trixie Release pins the 9,614,816-byte arm64 index by SHA-256. The matching 19.1.7 public arm64 compiler-rt package (2,023,796 bytes) passed index, identity and digest checks, then unprivileged extraction. License notice: Apache-2.0 with LLVM exceptions. All 19 inspected archive members are AArch64 ELF.
- Two ARM64 dynamic runs, one ARM64 static run and two native host runs each return 63. Dynamic and native coverage fields match exactly; single-run static counts scale correctly.
- Merging five real profiles across architectures gives 35 evaluate calls, three true/false branch counts of 10/25, 5/20 and 10/10, loop counts 35/5 and 9/10 covered branches. Repeated experiment JSON matches.
- An ordinary ARM64 Linux link using the wrong x86_64 archive genuinely rejects the incompatible format.

[Package manifest](manifest.json) · [Original probe](probe.py) · [Measured checks](checks.json) · [4J fixture](../4j/branch.c). Reproduce with authenticated isolated 3T, 3Y, 4A and 4J tools plus this arm64 runtime package. Authenticate the signed Release and pinned arm64 index before unprivileged extraction; specify the respective tool roots and the same 4J fixture in the probe. No third-party packages, binaries or raw profiles are distributed.

This is not UniXNU target dependency closure, actual OS boot or an upstream kernel fix. The 4H target acceptance gates remain unsatisfied.
