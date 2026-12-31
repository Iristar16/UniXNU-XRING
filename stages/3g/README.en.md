# 3G · Generated interface header gaps

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

**Both generators succeeded and both syntax checks failed.** Following the [UniXNU recipe](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L283-L317) for [MIG](../2z/README.en.md) and [IIG](../3a/README.en.md), reuse the arithmetic examples and [remote annotation](../3b/README.en.md). Use the [3E](../3e/README.en.md) environment and verify 5 tool digests. Following potato-verify, separate generation and compilation status.

Run the [probe](probe.py) here via `nice -n 15 python3 -B probe.py "$CC" "$MIG" "$IIG" "$HEADERS"`. Supply custom Clang, MIG prefix, IIG executable and [cctools include root](https://github.com/tpoechtrager/cctools-port/tree/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/include) in order. Limit lookup to the generated file directory, supplied root and its foreign subdirectory, and Clang builtin headers. Use `arm64-apple-macos13.0` and `-nostdinc -Werror -fsyntax-only -H` without Linux system headers. One pass each, [probe exit 1](checks.json).

- C11 client `ToyUser.c` and its header had 11 distinct literal includes. Only `string.h` was absent from these roots and the compiler reported it missing. Mach header names were present. Transitive dependencies and target ABI compatibility remain unverified. No server compilation was attempted.

- C++17 unit `Math.cpp` and its header had no direct literal includes. The first missing type was `IORPCMessage`. Other missing declarations included `OSObjectRef`, `IORPC` and integer types. Diagnostics reached the limit. The sample lacks declaration context and the complete header set remains unknown. Literal scans neither expand macros nor evaluate conditional branches.

Pause until target user C headers or matching public interface declarations and include order are available with verifiable provenance, versions and usage rights. Recheck each independently. No declarations fabricated, objects emitted, linking or execution. Upstream licenses unchanged.
