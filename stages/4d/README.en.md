# 4D · Ordinary weak symbols, optional dependencies and strong definitions

**80,032 actual ordinary AArch64 Linux user-space arithmetic case executions match an independent mathematical oracle.** Four independent original C modules are compiled into ordinary relocatable AArch64 Linux ELF and Apple arm64 Mach-O objects (eight objects). The Apple target is neither linked nor executed.

| Logical role | ELF static symbol | Mach-O static symbol |
|---|---|---|
| Optional undefined function | Weak + Undefined | Undef + WeakRef |
| Required undefined function | Global + Undefined | Undef, no WeakRef |
| Optional weak definition | Weak definition | WeakDef |
| Ordinary strong definition | Non-weak definition | No WeakDef |

These are actual observations from public Clang 19.1.7 and LLVM 19 readobj, not proof of arbitrary runtime-loader behavior.

Only under ordinary AArch64 Linux, the authenticated GCC/binutils link objects and QEMU user runs static and dynamic versions of four provider combinations (eight configurations, 10,004 integer inputs each):

- Optional provider absent: valid fallback, input plus 8.
- Weak definition only: input plus 18.
- Both weak and strong definitions in either order: strong definition selected, input plus 30.
- Missing required provider and repeated strong definition: two genuine link controls reject with no output artifact.

All arithmetic is modulo 2³², checked against independent Python; two complete records match. These results apply to this ordinary Linux linker environment. Mach-O static symbol metadata cannot establish Apple linker/loader behavior. No proprietary SDK, device access or target system build occurred.

[Consumer](consumer.c) · [Required provider](required.c) · [Weak definition](optional_weak.c) · [Strong definition](optional_strong.c) · [Input driver](driver.c) · [Probe](probe.py) · [Machine-readable results](checks.json).
