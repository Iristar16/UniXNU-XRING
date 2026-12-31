# 4C · Ordinary shared-library API and dynamic loading verification

**60,012 ordinary input executions match, and all five actual negative controls reject.** An invented arithmetic library and caller exercise public AArch64 Linux user-space dynamic linkage. This is not an imitation of any Apple or system library.

- Actual ELF dynamic metadata is examined: the ordinary library SONAME is libarithfixture.so.1, the caller has the corresponding DT_NEEDED, and local RUNPATH is $ORIGIN. Compile-time visibility exposes only toy_abi_version and toy_mix, not the internal function.
- Native x86_64, AArch64 QEMU user in a private directory, and the same AArch64 files copied to a second private directory each process 20,004 deterministic integer inputs. All three outputs match an independent modulo-2³² arithmetic oracle.
- Five actual negative controls: missing library, missing API function, wrong-machine library, explicit interface version mismatch, and attempting to link the hidden function. The first three are rejected by dynamic loading/symbol resolution, the version mismatch by the ordinary client, and the hidden function by the linker.
- All fixtures remain in private directories. No system libraries are overwritten, global loader settings changed, proprietary SDK used, or Apple target linked or executed. Two complete result records match exactly.

[Original shared library](library.c) · [Ordinary caller](client.c) · [Probe](probe.py) · [Results](checks.json). This establishes the particular ordinary Linux user-space test interface and runtime arrangement, not real system-library ABI, XRING-device compatibility or macOS boot.
