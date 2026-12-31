# 2U · Patched Clang verification

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

**Passed**　The single [2T](../2t/README.en.md) build completed. Ninja and the [original post-build check](../2q/features.py) both exited 0. The job ran for 2015 seconds through the end of verification with 2 concurrent jobs and a cgroup peak of 1537 MiB. This excludes earlier configuration. The [source and patch pins](../2q/sources.json) are unchanged. No rebuild occurred.

Following `/potato-verify`, an [independent script](probe.py) tested Clang `24.0.0git`. The default target reported `unknown`, so the probe requested `arm64e-apple-macos26.0` explicitly. The attribute and 3 type builtins returned positive results for all 4 queries. Preprocessing, synthetic C compilation and the invalid attribute check exited 0, 0 and 1 respectively, with the expected diagnostic for the last case.

The temporary arm64e Mach-O relocatable object measured 552 bytes. The script rejected 5 variants covering truncation, wrong architecture, wrong subtype, wrong file type and out-of-bounds load command length. It checks the header and basic lengths only. The object was neither linked nor executed.

## Replay

On Ubuntu 24.04 with Python 3.12, run the following command here with the variable pointing to the existing patched Clang. Compare output with the `probe` field in the [record](checks.json). SHA-256 identifies this binary and sample. Byte-identical builds across environments remain unproven.

`python3 -B probe.py "$CLANG"`

The result covers the patched compiler and this sample only. The next candidate is a version and availability check for the linker and archive tools required by the public build process. The full toolchain, kernel, boot and hardware remain unverified. Only original scripts and summaries are published under the [project license](../../LICENSE). Upstream licenses are unchanged.
