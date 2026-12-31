# 3X · Optional feature selection in generic emulation

3W observed an illegal instruction when an LSE binary ran under a lower-feature generic emulator CPU. Here the baseline and optional atomic add operations are compiled as separate ordinary Linux user-space objects. The baseline program selects a path using the emulated process's public HWCAP_ATOMICS information. It neither reads a physical device nor forces an unavailable feature.

| Generic emulated configuration | Automatic | Baseline requested | Optional requested |
|---|---|---|---|
| Cortex-A53 model, LSE not reported | Baseline succeeds | Baseline succeeds | Explicitly rejected |
| max model, LSE reported | Optional succeeds | Baseline succeeds | Optional succeeds |

Static and dynamic ELFs run every case plus invalid-mode controls: 16 actual executions in total, with 10 successes, two explicit unsupported-feature rejections and four invalid-argument rejections. No illegal-instruction termination occurred. Every successful case executes 10,000 ordinary atomic additions and matches independent modulo-2⁶⁴ accumulated and final values.

Disassembly confirms LL/SC (ldaxr and stlxr) for the baseline object and ldaddal for the optional object; the selector and baseline use ordinary ARMv8-A compilation without cross-object LTO. Two complete records match. The optional implementation is selected only when the emulated public capability bit is present. No security mechanism is modified, and XRING hardware capability or Darwin feature-selection behavior is not inferred.

[Baseline](baseline.c) · [Optional implementation](optional.c) · [Selector](select.c) · [Execution probe](probe.py) · [Results](checks.json). Independent generic user-space emulation only, not target hardware, target-system compilation or boot.
