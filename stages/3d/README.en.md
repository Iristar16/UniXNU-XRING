# 3D · Linux host wrapper

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

The pinned UniXNU [template](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L52-L121) forces a prefix header into host Clang and searches [compatibility headers](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L274-L281) after system headers. Only a standalone `-c` suppresses appended libraries. The ARM branch of the [writer](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L320-L330) was not tested.

Use the cctools inputs from [2X](../2x/README.en.md) on x86_64 Linux. Pass upstream setup-toolchain.py, cctools/include and the build root containing both archive subdirectories in order. Run the [probe](probe.py) via `python3 -B probe.py "$RECIPE" "$HEADERS" "$BUILD"`. After checking the [digest](checks.json), extract only constants and the `host_cc` function. Use Clang selected by llvm-config and a temporary directory without installation. Diagnostics depend on local headers and English messages.

Following potato-verify, check arguments, link traces and ELF headers. GNU11 with `copyfile.h` and C++17 without that header compiled and linked arithmetic samples with exit 0. Spaced filenames and macro forwarding worked. The driver selected system ld and traces included libmacho, libstuff, uuid and bsd. Archive member use was not established. Outputs were never run.

The first strict C11 compilation lacked `mode_t` in a BSD header. Then C++17 with `copyfile.h` exposed conflicting language linkage for `program_invocation_short_name` between the prefix and errno.h. Both failures were retained alongside missing macro and invalid option tests, all exiting 1. The wrapper was unchanged. Final probe exit was 0.

Host ELF results do not cover the C++ standard library, full toolchain integration or Darwin dynamic linking. The missing authorized libSystem input and unconfigured TAPI from [2Y](../2y/README.en.md) remain unresolved.
