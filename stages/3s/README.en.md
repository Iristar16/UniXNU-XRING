# 3S · Three-stage end-to-end experiment

**96 scenarios, 24,576 synthetic input events, zero mismatches.** Reuse the original C11 clock arithmetic (3P), bounded queue (3Q) and independent record parser (3R). All three original source files match the published Git blob SHA-1 values; none was modified.

| Stage | Observation |
|---|---:|
| Initial synthetic events | 24,576 |
| Clock range/overflow rejection | 7,663 |
| Valid time conversion | 16,913 |
| Queue backpressure rejection | 9,797 |
| Unique delivered records | 7,116 |
| Queue operations (including controls and empty requests) | 24,125 |

Clock conversion outputs drive queue input. Actual delivered IDs and converted time drive subsequent encoding and parsing. Independent arbitrary-precision, list-based, and canonical-record digest oracles verify each step. Every valid-clock record is accounted for by backpressure or unique delivery; the overall input count is conserved.

The record stage contains 1,840 cases: 460 valid endian cases, 460 truncations, 460 duplicate-record cases, and 460 content changes that remain format-valid. Truncations and duplicate records are rejected; valid records and valid mutations match the independent oracle. An external digest comparison identifies content changes, but format checks must not be confused with authentication.

[End-to-end probe](probe.py) · [Results](checks.json). Repeated runs and optimized/UBSan host builds agree under a fixed seed. This verifies a synthetic standalone user-space pipeline, not actual OS, firmware, device formats, real timing, hardware or target boot.
