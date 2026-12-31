# 3P · Independent generic counter arithmetic verification

**162,817 synthetic inputs, zero mismatches.** Stage 2D observed generic timer descriptions without a measured runtime frequency. To avoid unresolved target SDK dependencies, this experiment tests hardware-independent integer time conversion and cyclic counter arithmetic. It is not porting code, a hardware driver or an O3 measurement.

| Independent operation | Cases | Accepted | Rejected |
|---|---:|---:|---:|
| Ticks to nanoseconds, floor | 25,158 | 21,998 | 3,160 |
| Nanoseconds to ticks, ceil | 25,158 | 15,021 | 10,137 |
| Cyclic counter delta and half-range ambiguity | 112,501 | 56,276 | 56,225 |
| Total | 162,817 | 93,295 | 69,522 |

Original standalone C11 user-space arithmetic uses quotient/remainder decomposition and range checks without hardware registers or system interfaces. Python arbitrary-precision integers serve as an independent oracle. Cases cover zero/invalid rates, extremes, large random samples, exhaustive small widths and larger-width boundaries. Optimized and undefined-behavior-sanitized host builds produce byte-identical results matching the oracle.

**Mathematical limits:** synthetic rates are restricted to 1–4×10⁹ per second, with unsigned 64-bit results. Flooring error is less than one nanosecond; ceiling error is less than one tick. The cyclic difference is identifiable only under the model assumption that the forward interval is strictly less than half a cycle. A modular delta at or above half-range is rejected. Two samples alone cannot exclude actual longer intervals, reverse direction or multiple wraps; no hardware frequency is assumed.

[Original C11 arithmetic](tick_math.c) · [Independent tests](probe.py) · [Machine-readable results](checks.json). Only the host implementation of this mathematical model is verified; ARM64/XRING hardware, native timing accuracy, boot and target system compilation are not established.
