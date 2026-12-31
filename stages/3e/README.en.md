# 3E · Synthetic pipeline verification

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

Run the [probe](probe.py) here as a non-root user on x86_64 Linux with Python 3.12.3. Supply the custom Clang file, cctools build root, MIG prefix, IIG and LZFSE executables, pinned setup-toolchain.py and cctools/include in order. Requires llvm-config 18.1.3 and earlier build inputs. Use trusted local copies.

`nice -n 15 python3 -B probe.py "$CC" "$BUILD" "$MIG" "$IIG" "$LZFSE" "$RECIPE" "$HEADERS"`

Following potato-verify, compare the [observations](checks.json). The 13 SHA-256 checks identify this build snapshot and may reject other builds. They do not cover every system library or header. Results follow.

- [Clang](../2u/README.en.md) 24.0.0git emitted a 400-byte ARM64 Mach-O relocatable object. [cctools](../2x/README.en.md) 1030.6.3 produced a 592-byte archive. [LZFSE](../3c/README.en.md) compressed it to 320 bytes. Restored archive and extracted member matched their originals byte for byte. Sizes are observations only.

- The initial symbol check exited 1 because it omitted the blank line and member title from nm. Exact checks for the blank line, `back.a(sample.o):` and sole symbol `_sample_twice` passed. Archive index and member order were also checked.

- [MIG](../2z/README.en.md) bootstrap_cmds-138 accepted arithmetic and rejected an unknown type. Of 3 valid [IIG](../3b/README.en.md) DriverKit-440 cases only remote emitted invocation markers. Unknown type rejected. Generated text was inspected statically only.

- [Host wrapper](../3d/README.en.md) GNU11 and plain C++17 arithmetic linked. Strict C11 missing mode_t, C++17 linkage conflict with copyfile.h, missing macro and invalid option diagnostics reproduced. No outputs executed.

- Overall exit 0. Separately replace the LZFSE path and MIG prefix with nonexistent paths, then independently pass LZFSE instead of IIG. Each exited 1 with missing file, missing driver and digest mismatch respectively.

Prioritize isolating host header incompatibilities, then assess public headers for compiling generated interfaces. [Dynamic linking](../2y/README.en.md) still lacks authorized libSystem input and TAPI remains unconfigured. Full toolchain and device operation remain unverified.
