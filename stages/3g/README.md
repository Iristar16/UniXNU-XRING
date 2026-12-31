# 3G · 生成接口的头文件缺口

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

**两组生成成功，语法检查均失败。** 按 [UniXNU 配方](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L283-L317)对应的 [MIG](../2z/README.md) 和 [IIG](../3a/README.md) 工具复用算术样例及 [remote 注解](../3b/README.md)。沿用 [3E](../3e/README.md) 环境，核对 5 个工具摘要。按 potato-verify 分别记录生成和编译状态。

从本目录运行[探针](probe.py) `nice -n 15 python3 -B probe.py "$CC" "$MIG" "$IIG" "$HEADERS"`。依次传入专用 Clang、MIG 前缀、IIG 可执行文件、[cctools 头目录](https://github.com/tpoechtrager/cctools-port/tree/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/include)。仅搜索生成文件所在目录、指定头目录及其 foreign 子目录、Clang 内置头。使用 `arm64-apple-macos13.0` 和 `-nostdinc -Werror -fsyntax-only -H`，不混用 Linux 系统头。各检查一次，[探针退出 1](checks.json)。

- C11 用户端 `ToyUser.c` 与配套头共有 11 个不同的字面包含名。仅 `string.h` 在上述目录中缺失，编译器也报告找不到它。Mach 头文件名存在，尚未证明传递依赖和目标 ABI 兼容。未检查服务端编译。

- C++17 的 `Math.cpp` 和配套头未发现直接字面包含。首先缺少 `IORPCMessage`，还缺少 `OSObjectRef`、`IORPC`、整数类型等声明。诊断达到上限。样例缺少所需声明上下文，无法从此结果确定完整头文件清单。字面扫描不展开宏，也不判定条件分支。

建议暂停，待有来源、版本及使用权可核实的目标用户态 C 头集合，或与生成器匹配的公开接口声明及包含顺序，再分别复验。未补造声明，未生成对象、链接或执行。上游许可不变。
