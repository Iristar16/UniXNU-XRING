# 3U · Generic AArch64 differential and end-to-end execution

**The exact 3P–3S standalone experiments were actually executed as static and dynamic AArch64 Linux user-mode programs in QEMU, matching the previously published native x86_64 records exactly.** This is generic cross-architecture validation, not XRING hardware or target-OS testing.

All 11 prior public files (original C source, probes, results) match their pinned Git blob SHA-1 values. Reuse the verified 3T GCC 14.2.0 and QEMU user 10.0.13, without another toolchain download or build. Each of the three C programs produces both static and dynamic ELF64 (EM_AARCH64=183), with interpreter presence checked.

| Original experiment | Synthetic cases per linking configuration | Static/dynamic vs published host |
|---|---:|---|
| 3P counter arithmetic | 162,817 | Exact match |
| 3Q bounded event queue | 255,212 | Exact match |
| 3R invented record parser | 121,000 | Exact match |
| Total | 539,029 | 1,078,058 case executions across the two configurations |

The original 3S end-to-end experiment is likewise reused without rewriting its oracle. Each AArch64 linking configuration completed 96 scenarios and 24,576 synthetic events. Delivery-order SHA-256, record-output SHA-256 and the full machine-readable result exactly match the native record. The claim applies to these deterministic sequential models only. Concurrency, real system ABI, hardware timing, XRING silicon, Darwin or macOS boot are not established.

[Independent differential probe](probe.py) · [Results and ELF metadata](checks.json). Original experiment and hashes only; no toolchain or binary redistribution.
