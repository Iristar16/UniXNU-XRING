# 2V · Darwin 归档与用户态链接

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[2U 编译器](../2u/README.md)配合 LLVM 18.1.3 已能完成本例的归档、符号检查和用户态链接。实测链接器是 `ld64.lld-18`。未构建或验证上游指定的 ld64。

- [UniXNU 脚本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py)第 28、245–280、371–387 行给出分支、构建步骤和验收文件。查询分支 `1030.6.3-ld64-956.6` 得到提交 `627072c3`，按完整提交固定。[配置源文件](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac)第 1、81 行分别确认 cctools 1030.6.3 和 ld64 956.6。
- [清单](checks.json)中 9 个 LLVM 工具均核对了版本。实际调用归档、索引、符号和链接功能的分别为 `llvm-ar`、`llvm-ranlib`、`llvm-nm` 和 `ld64.lld`。其余仅查版本。无前缀的 `ld`、`nm`、`ar`、`ranlib`、`strip` 来自 GNU Binutils 2.42。
- 2T 私有前缀按上游布局检查，缺少 `ld`、`libtool`、`libmacho.a`、`libstuff.a`、`migcom`、`iig`、`xnu-host-cc` 与 `lzfse`。另记录 PATH 查询范围内未找到的名称。未推断其他目录的安装情况。

在 Ubuntu 24.04 的本目录下，将变量指向已验收的编译器，运行 `python3 -B probe.py "$CLANG"`。按 `/potato-verify` 对比 [脚本](probe.py)输出与 `probe` 字段。脚本要求编译器摘要与 2U 一致，仅在临时目录使用合成 C 文件内容。目标为 `arm64-apple-macos13.0`。

不提供静态库时因 `_twice` 未定义退出 1。加入含 2 个成员的 Darwin 归档后退出 0。产物为 `MH_DYLIB`，定义 `_demo` 和 `_twice`，未提取 `_unused`，未解析符号为 0。验证范围为从静态库提取成员并链接到动态库。未加载或运行产物，未生成可执行程序、内核或引导文件。

下一步可核对固定 cctools-port 的用户级构建依赖，尤其是 libdispatch 与 BlocksRuntime。完整工具链和硬件仍未验证。原创内容沿用[项目许可](../../LICENSE)，上游许可不变。
