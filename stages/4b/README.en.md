# 4B · Actual ordinary AArch64 Linux object linkage and execution

**80,016 ordinary arithmetic case executions across four actual AArch64 Linux builds match the native and independent mathematical reference exactly.** Reuse the two original 4A provider/consumer source blobs and add an independent user-space driver checking ordinary external variables, pointer relationships, function calls and legitimate data updates. No original source or physical device is modified.

| AArch64 Linux build | ELF type | Interpreter | Cases |
|---|---|---|---:|
| PIC static | EXEC | absent | 20,004 |
| Non-PIC static | EXEC | absent | 20,004 |
| PIC dynamic PIE | DYN | present | 20,004 |
| Non-PIC dynamic | EXEC | present | 20,004 |

Clang 19 emits ordinary relocatable objects. Authenticated AArch64 GCC/binutils with isolated public glibc perform actual Linux linkage. QEMU user 10.0.13 runs all four binaries (EM_AARCH64=183). Native x86_64 execution of the same 20,004 inputs also matches the independent Python modulo-2³² arithmetic oracle. All output SHA-256 values agree.

Three actual negative link controls were rejected without an output file: missing provider (undefined reference), duplicate provider (multiple definition), and passing an ordinary Apple arm64 Mach-O object to a Linux ELF linker (unrecognized format). Nothing is linked or executed for the Apple target. Two complete result records match exactly.

The cloud workspace initially lacked the 3T toolchain; the same 21 packages were restored from the previously authenticated index and exact published manifest. The basic arithmetic result matches the original 3T record byte-for-byte. No global installation, SDK, actual device or target system.

[Original driver](driver.c) · [Actual link/execution probe](probe.py) · [Machine-readable results](checks.json). This establishes standalone ordinary AArch64 Linux user-space behavior and negative linking cases, not Apple/XRING compatibility or boot.
