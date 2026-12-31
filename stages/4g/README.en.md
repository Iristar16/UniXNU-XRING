# 4G · Ordinary fixed-byte interface across differing internal layouts

**168,000 synthetic input executions across three ordinary native/Linux configurations match exactly.** The actual 3Y/3Z/4F static observations show why internal type, stack and C++ class layouts must not themselves become a universal data contract. This stage invents an ordinary C boundary unrelated to any existing system protocol: input/output byte buffers, 32-bit lengths and status code, with explicit version, endian marker and integer decoding.

| Observation | x86_64 Linux | AArch64 Linux | Apple arm64 compiler target |
|---|---|---|---|
| Internal C++ Work size/alignment (bytes) | 32 / 16 | 32 / 16 | 16 / 8 |
| External LLVM IR parameter types | ptr, i32, ptr, i32 | same | same |
| Return | i32 | same | same |

Internal layout is permitted to vary; the data boundary emits only canonical little-endian bytes rather than copying a native structure. Matching external IR types are insufficient to prove every target calling convention or direct cross-OS linkage.

Each actual Linux or native build handles 56,000 synthetic requests:
- 24,000 valid requests (12,000 endian pairs produce identical canonical results).
- 13,953 null-pointer/incorrect-length, 12,047 magic/version/byte-order, and 6,000 insufficient-capacity rejections.
- Every rejected fixture leaves output unchanged; successful ones write only the specified byte count and preserve the tail.
- Independent Python field decoding and modulo-2³² arithmetic agree exactly. Native x86_64 and static/dynamic AArch64 Linux QEMU results match; two complete records are byte-identical.

[Original C/C++ boundary](contract.cpp) · [Independent input driver](driver.c) · [Probe](probe.py) · [Results](checks.json). Apple static compilation only; no target SDK, linking, execution, actual system ABI adaptation or device access.
