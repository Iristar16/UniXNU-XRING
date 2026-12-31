# 3W · Generic AArch64 atomic code generation and feature differential

Motivated by 3V's acquire/release assumptions, this stage examines independent ordinary C11 integer atomics (loads, stores, add, exchange and compare-exchange). Actual instruction mnemonics were extracted for eight functions under three build configurations. No user device or hardware register was accessed.

| Operation | ARMv8-A baseline | ARMv8.1-A + LSE |
|---|---|---|
| Relaxed / acquire load | ldr / ldar | ldr / ldar |
| Relaxed / release store | str / stlr | str / stlr |
| Relaxed atomic add | ldxr + stxr | ldadd |
| Acquire-release atomic add | ldaxr + stlxr | ldaddal |
| Sequentially consistent exchange | ldaxr + stlxr | swpal |
| Acquire-release compare-exchange | ldaxr + stlxr | casal |

GCC 14.2.0 uses two explicit AArch64 architecture configurations with outline atomics disabled to observe direct instructions in this experiment. Native x86_64 shows mov, lock xadd, xchg and lock cmpxchg. These observations apply only to the fixed build configurations, not all compilers or programs.

## Actual user-mode execution comparison

- Native x86_64, both AArch64 variants under QEMU generic max, and the baseline variant under the lower-feature generic Cortex-A53 model all match an independent arithmetic expectation.
- **The LSE variant terminates with signal 4 (illegal instruction) on that lower-feature emulated model.** This is a concrete counterexample to selecting higher architecture features without verification. No device or system setting was changed; core dumps were disabled for the test subprocess.
- Two complete machine-readable result records match. Finite user-mode emulation establishes observations for these binaries and emulator configurations, not physical XRING CPU capabilities or physical memory ordering.

[Original atomic operations](atomic_ops.c) · [Disassembly and execution probe](probe.py) · [Machine-readable record](checks.json). A next independent experiment can test baseline/optional-path selection using public process capability information within generic emulated Linux user space.
