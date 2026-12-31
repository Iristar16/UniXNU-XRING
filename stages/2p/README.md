# 2P · 在 Windows 核验 Darwin 静态库索引

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**实测结果**　两次独立构建产生相同的 1016 字节静态库。交换成员顺序后，校验器仍能从调用方的外部引用找到唯一定义。普通 Clang 在两个目标下都未报告 XNU 专用特性。实验止于静态归档和读取。

[实验脚本](probe.py) · [格式读取](darwin.py) · [测试](test_darwin.py) · [版本](sources.json) · [实测数据](results.json) · [验收记录](checks.json)

## 从对象头到外部引用

[2O](../2o/README.md) 已验证单个可重定位对象的格式。本轮用 `/potato-sharpen` 收窄问题，要求在不链接的条件下，用编译器、归档器和独立读取工具核对一项跨对象调用，并尝试用错误索引推翻结果。先用两个库成员做原型，再选择能区分无索引和错索引的检查。

| 观测 | 结果 |
| --- | --- |
| 原创无头文件 C，`arm64-apple-macos11` | 调用方 416 字节，定义方和无关成员各 376 字节 |
| 调用方独立于库 | `_sample` 引用未定义的 `_scale`，有一条外部 `ARM64_RELOC_BRANCH26` |
| 正序与反序 | 两次都找到 `provider.o`。反序时库字节改变 |
| 无索引对照 | 904 字节。两份库的 `ar t` 列表相同。独立工具只在有索引的库中列出 `__.SYMDEF` |
| 重建 | `ranlib` 补建后与直接生成的库逐字节一致。独立目录重编的对象和库的大小与 SHA-256 均一致 |

按 [Mach-O 符号类型](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L300-L321)、[符号项](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L1080-L1086)、[重定位字段](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L1042-L1046)及[分支类型](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/BinaryFormat/MachO.h#L450-L464)读取调用方。比较库成员的导出定义与[写入规则](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/ArchiveWriter.cpp#L668-L704)对应的[成员偏移](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/Archive.cpp#L1175-L1182)和[字符串表](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/lib/Object/Archive.cpp#L1292-L1306)。独立的 `bsdtar` 通过标准输出读回索引与两个成员，逐字节交叉核对。偏移和符号的对应关系由本项目的读取器核对。它只接受夹具使用的单代码节、普通 ARM64 对象、扩展成员名和小型 Darwin 索引。拒绝重复定义是本实验的唯一性要求。

## 失败边界和工具链

- 6 个反例均由读取器拒绝，包括无索引、缺定义、重复定义、混入 x86_64、交换两条索引的目标偏移和截断。前 4 个使用实际归档，后 2 个在内存修改副本。归档命令可以成功，结果仍可能不符合本实验要求。[归档器选项](https://llvm.org/docs/CommandGuide/llvm-ar.html)中的 `s` 和 `S` 用于有无索引对照。
- [上游固定版本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L27-L28)为 UniXNU `bd69c18` 所指的 LLVM `58c46ba`。这些源码只用于核对格式和要求。实测为 Zig 0.14.1 自带的 Clang 与 LLVM 归档器 19.1.7。该 Zig 未识别 `ld64.lld` 子命令。没有调用链接器。
- 另对照[安装器目标](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L212-L228) `arm64e-apple-macos26.0`，仅预处理。两个目标均有 `__aarch64__`，只有后者有 `__arm64e__`。普通内建和属性两个阳性对照通过。[安装器查询](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L49-L49)的 `__builtin_xnu_type_summary` 和[补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/llvm-xnu-builtin-type.patch#L1-L8)涉及的另外 3 项均返回假。未应用补丁。目标宏只能证明前端识别目标。

## 复现与停止条件

Windows x64、Python 3.11.9 标准库、[Zig 官方版本清单](https://ziglang.org/download/index.json)中的 0.14.1 Windows x86_64 压缩包及系统 `tar` 提供的 bsdtar 3.8.9。实测包摘要与清单一致，使用的程序与包内程序相同。用本地 Zig 程序路径替换 `ZIG_EXE`，在仓库根目录运行。工具路径含空格时请加引号。可用 `--tar` 指定 bsdtar。无需安装 WSL、SDK 或更改系统配置。

```sh
python -B stages/2p/probe.py --zig ZIG_EXE
python -B stages/2p/probe.py --zig ZIG_EXE --check
python -B stages/2p/test_darwin.py -v
python -B -m unittest discover -s stages/2o -p test_probe.py -v
```

`/potato-verify` 核对了两次实验命令，每次主试验和独立重编分别有 27 和 4 次工具调用，均退出 0。另有 10 项格式测试和 5 项既有测试通过。`--check` 对照完整结果，包括工具版本和摘要，其他环境的差异需要单独解释。脚本只在临时目录编译，结束时清理。仓库仅保留源码、公开版本引用和摘要。

专用工具链仍需独立工作区、固定源码和经确认的构建空间预算。下一项证据是所需编译器实际通过特性检查。未验证真实链接器提取、目标 ABI、XNU 构建或 O3 硬件。没有生成引导文件、执行目标代码或接触设备。原创材料沿用[项目许可](../../LICENSE)，上游许可不变。
