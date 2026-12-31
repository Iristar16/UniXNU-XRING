# 4D · 普通弱符号、可选依赖与强定义覆盖

**80,032 个实际 AArch64 Linux 普通用户态算术用例执行，结果均符合独立数学参考。** 四个独立自创 C 模块在 AArch64 Linux ELF 和 Apple arm64 Mach-O 下编译为普通可重定位对象（8 个对象）。没有链接或运行 Apple 目标。

| 逻辑角色 | ELF 静态符号 | Mach-O 静态符号 |
|---|---|---|
| 可选未定义函数 | Weak + Undefined | Undef + WeakRef |
| 必需未定义函数 | Global + Undefined | Undef，无 WeakRef |
| 可选弱定义 | Weak 定义 | WeakDef |
| 普通强定义 | 非弱定义 | 无 WeakDef |

上述为公共 Clang 19.1.7 和 LLVM 19 readobj 的实际观察，并非对任意平台运行时加载规则的证明。

仅在普通 AArch64 Linux 下，使用已验证 GCC/binutils 链接，QEMU user 运行 4 种提供者组合的静态和动态版本（8 种配置各10,004个整数输入）：

- 缺少可选 provider：合法回退，计算为输入加 8。
- 仅弱定义：输入加 18。
- 弱/强两者分别以两种顺序传入：均选择强定义，输入加 30。
- 缺少必需 provider、重复强定义的两个真实链接反例均明确拒绝且无输出产物。

原算术按模2³²计算，独立 Python 参考验证所有输出；两次完整记录一致。以上仅限该普通 Linux 链接环境。Mach-O 静态符号类别不能直接证明 Apple 链接器/加载器行为；未使用专有 SDK、未访问设备或构建目标系统。

[普通调用方](consumer.c) · [必需提供者](required.c) · [弱定义](optional_weak.c) · [强定义](optional_strong.c) · [输入驱动](driver.c) · [验证脚本](probe.py) · [机器结果](checks.json)。
