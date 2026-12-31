# 3A · IIG host generator

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

The [UniXNU recipe](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L308-L317) selects the [Nyktis port](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/README). We verified the full Git tree and patch digest before patching a private copy. The binary reported `DriverKit-440` and depended on `libclang-18.so.18`. The banner does not establish equivalence with Apple's implementation.

Following `/potato-verify`, the [synthetic probe](probe.py) checked Apple and AArch64 macros under default parsing. Valid input exited 0. The header contained `Sum` and the parse log recorded an integer result and 2 integer arguments. The implementation file was emitted without `Sum`. Method implementation generation remains unverified. Changing the second parameter type to `AbsentType` produced exit 1 with an unknown type diagnostic.

Use Clang, LLVM and libclang 18.1.3, GNU patch 2.7.6 and Python 3.12 in an unprivileged Ubuntu 24.04 workspace. Extract the [recorded](checks.json) revision into `source` and save `scripts/linux/iig-port-darwin-target.patch` from the pinned UniXNU revision as `upstream.patch`. Set the variable to this stage directory. Run the [build script](build.sh) and probe.

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" work/iig
```

No generated code was compiled or run. No device or system service was contacted. Full toolchain verification remains open. Upstream retains its [MIT license](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/LICENSE) and [third-party notices](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/NOTICE). Only original scripts and summaries are published under the [project license](../../LICENSE).
