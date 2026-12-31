# 3Z · Static ordinary call-ABI comparison for three targets

The same public Clang 19.1.7 from 3Y compiles original ordinary arithmetic, narrow-integer and aggregate arguments, and variadic calls. LLVM IR and assembly provide actual compiler observations. Following a cloud workspace reset, all seven authenticated packages were restored according to the published 3Y manifest and the original layout observation matched exactly. No system installation, target SDK, target linking or execution.

| Observation | x86_64 Linux | AArch64 Linux | arm64 Apple macOS 13 target |
|---|---|---|---|
| va_list size / alignment (bytes) | 24 / 8 | 32 / 8 | 8 / 8 |
| Narrow integer LLVM IR extension | signext / zeroext | absent in this fixture | signext / zeroext |
| Three-float aggregate parameter | vector and scalar | three-element array with alignstack(8) | three-element array |
| Large aggregate return | sret | sret | sret |

For the same ordinary variadic call, AArch64 Linux assembly calls directly, while Apple arm64 places the two variadic arguments in stack locations at byte offsets 0 and 8. After the first eight integer parameters exhaust registers, the two byte arguments are placed at stack offsets 0 and 8 on the Linux target and 0 and 1 on the Apple target. Nine va_list size assertions across the targets yield three correct passes and six rejected assumptions. Repeated complete records match.

Primary reference comparison: [Arm AAPCS64](https://github.com/ARM-software/abi-aa/blob/47ff1c95a125e34ada367b497684e5b3fd4670a9/aapcs64/aapcs64.rst) for generic parameter passing, and [Apple ARM64 conventions](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms) for its narrow-integer and variadic rules. These reproducible compiler observations apply to selected ordinary fixtures, not every type, optimization level or actual target OS.

[Original pure C fixtures](calls.c) · [Static probe](probe.py) · [Results](checks.json). Linux signatures or stack argument layouts cannot be assumed interchangeable with Apple ARM64 conventions. The target system has not been built or booted, and there is no XRING physical-device evidence.
