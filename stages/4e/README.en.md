# 4E · Weak references and ordinary archive member selection

**60,024 actual AArch64 Linux ordinary arithmetic case executions match an independent oracle exactly.** Reuse the exact five public 4D original C blobs and add a caller with an explicit reference to the ordinary optional function. A member's presence in a static archive does not imply that the member is selected into a final link.

| Linux archive/input configuration | Optional member defined in final executable |
|---|---|
| Weak reference only; strong definition in archive | No |
| Weak reference only; weak definition in archive | No |
| Required and optional members in the same archive | No; only required dependency satisfied |
| Explicit strong reference; strong definition in archive | Yes |
| Explicit strong reference; weak definition in archive | Yes |
| Strong definition object linked directly | Yes |

Each actual static-link configuration executes 10,004 inputs. Final ELF defined-symbol tables and QEMU user output confirm fallback or member selection against independent modulo-2³² arithmetic. An additional real link control: placing a traditional GNU archive with the required provider before the reference fails without producing an output. Archive membership alone is not proof that a dependency was resolved.

For ordinary Apple arm64 objects, public LLVM tools only build and inspect Darwin archive member and symbol-index metadata (required_add and optional_add). No Apple archive is linked, and Linux member-selection behavior is not extrapolated to an Apple linker. Repeated results match exactly. No SDK or physical device involved.

[New ordinary caller](strong_driver.c) · [Archive and execution probe](probe.py) · [Results](checks.json). Standalone generic user-space test only.
