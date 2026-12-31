# 4J: Independent ordinary user-space coverage runtime

**Scope:** Original arithmetic program in ordinary x86_64 Linux user space only. No target kernel build, Apple target link, real-device action, or claimed upstream issue resolution.

The 4I upstream delta showed no new target build dependencies. This experiment independently verifies ordinary public Clang 19.1.7 coverage tools. The [Debian package](https://packages.debian.org/trixie/libclang-rt-19-dev) is pinned to an authenticated trixie index with package identity, version, architecture, size and SHA-256 checks. Its copyright notice specifies Apache-2.0 with LLVM exceptions. Extraction is private and unprivileged; no third-party source or binary is distributed.

- Ordinary linking genuinely rejects the initially missing profile archive.
- With matching public host runtime and an isolated resource directory, two runs each sum to 63 and produce actual profiles.
- Merged evaluate count is 14; branch true/false counts are 4/10, 2/8 and 4/4, loop 14/2; 9/10 branches (90%) and both functions covered.
- Corrupt and missing profiles both reject. Results repeat exactly.
- An initial archive-only experiment produced the arithmetic output but no profile; this was a failed observation. The successful run uses the ordinary compiler coverage driver in an isolated resource directory.

[Package manifest](manifest.json) · [Original fixture](branch.c) · [Reproduction probe](probe.py) · [Measured checks](checks.json)

Reproduce with authenticated isolated 3Y/4A Clang/LLVM tools and the public runtime in this stage. Verify the signed index and pinned hash before running prepare.py for unprivileged extraction, then invoke probe.py with the three extracted roots. Ordinary Linux user space only; this is not target system dependency closure or kernel diagnosis.
