# 2Q · Clang source and patch round trip

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Verified**　The Clang source subtree matches the official commit. The UniXNU patch applied to isolated copies of 7 original files and added 2 files. Reversal restored the original file set and every byte. This checkpoint establishes neither full LLVM configuration nor availability of a new compiler.

[Pinned inputs](sources.json) · [Subtree check](check_clang.py) · [Tree identity](tree_check.py) · [Patch experiment](check_patch.py) · [Results](patch-result.json) · [Counterexamples](test_prep.py) · [Checks](checks.json)

**Where this run stopped**　We made 1 attempt to download the full LLVM archive. The transfer reached the chosen 1200-second limit after receiving 255290861 bytes. curl exited 28 and the waiting job exited 21 without automatic retry. The retained partial file suffices to verify the Clang subtree above. It cannot establish the LLVM root identity. No source, build or installation directories for full configuration were created. Resuming requires a complete archive for the pinned commit followed by root verification and a host resource check.

## Why two checks matter

[2P](../2p/README.en.md) found missing features in stock Clang. We used `/potato-sharpen` to ask two questions before allocating resources to a full build. Does the entire frontend directory match the selected commit? Can the patch apply, reject repetition and restore every original file?

- [LLVM commit](https://github.com/llvm/llvm-project/commit/58c46bae21181fb4240cf964461bea738d96d50e) `58c46ba` has root tree `90f2288` and Clang subtree `8c582c8`. These are distinct checks. An [archive rule](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/.gitattributes#L1) expands [one metadata file](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/clang/bindings/python/.git_archival.txt). We restore the verified original only in a disposable copy and reconstruct Git tree identity from directories, file modes, symlink targets and contents. The complete Clang subtree matched.
- The [official patch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/llvm-xnu-builtin-type.patch) from UniXNU `bd69c18` passed both SHA-256 and Git object checks. All 7 inputs matched independently obtained full Git IDs. All 9 outputs matched the abbreviated IDs supplied by the patch. The full output IDs were measured in this experiment and retained for comparison.

| Check | Observation |
| --- | --- |
| Check, apply, recheck, reverse check, reverse | Git exited 0, 0, 1, 0, 0 in order. Rejection on recheck was expected |
| Deliberately incomplete patch input | Exit 1 before creating source or build directories |
| Stock Clang 18.1.3 | Frontend feature gate exited 1 before compilation |
| Offline tests | 6 passed, including comparison with Git's own object calculations |

## Reproducing the verified portion

Ubuntu 24.04 LTS, Python 3.12.3, Git 2.43.0, unprivileged user. Copy the scripts and JSON files here into a separate Linux scratch workspace. Supply the [pinned source archive](https://codeload.github.com/llvm/llvm-project/tar.gz/58c46bae21181fb4240cf964461bea738d96d50e) as `llvm.tar.gz`, the unexpanded metadata above as `archival.source` and the original patch as `builtin.patch`, preserving upstream bytes. Replace `CLANG_18` with the stock compiler path. The final command is an expected failure.

```sh
python3 -B check_clang.py llvm.tar.gz archival.source
python3 -B check_patch.py llvm.tar.gz builtin.patch --check
python3 -B test_prep.py -v
python3 -B features.py CLANG_18
```

`/potato-verify` checked exit codes and actual contents. The first two commands read only fully received entries of the incoming archive. A complete archive works for reproduction. They do not check later archive contents. The malformed-input control placed only a patch containing `incomplete input` in another empty user directory and invoked the [configuration script](prepare.py) with `python3 -B prepare.py`, resolving the script and dependencies outside that directory.

## Remaining gates

The configuration script requires a fresh workspace under the user's home. Only after full extraction and root verification can it patch the isolated copy, verify the outputs, check CMake cache values and run a Ninja dry run. Options follow the [pinned build function](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L211-L228). Scope is limited to AArch64, Clang and resource headers with Release, assertions enabled and one concurrent link. Full configuration, build and [positive feature checks](features.py) are unverified at this checkpoint. Available host tools and matching subtree identity cannot establish those outcomes.

Once the complete archive is available, the following commands describe the next gate. Place the inputs, scripts and JSON files above in a fresh directory under the user's home. Preparation requires at least 24 GiB free on that filesystem. Check the host's physical disk separately. The environment uses Clang and LLVM 18.1.3, CMake 3.28.3 and Ninja 1.11.1. Use isolated low-priority user jobs with memory limits of 800 MiB for configuration and 2304 MiB for compilation. Proceed only after each command succeeds and host resources are sufficient. Stop on failure.

```sh
python3 -B prepare.py
ninja -C build -j2 install-clang install-clang-resource-headers
python3 -B features.py prefix/bin/clang
```

Acceptance requires 4 positive feature queries, an ARM64 Mach-O relocatable object from synthetic C and rejection of an invalid attribute with the expected diagnostic. The object is inspected in a temporary directory without linking or execution.

No full installer, kernel or device operations were run. Only original scripts, source references and non-personal summaries are included. The [project license](../../LICENSE) covers original work. Upstream sources and patches retain their respective licenses.
