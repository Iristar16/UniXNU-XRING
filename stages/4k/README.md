# 4K：普通 ARM64 Linux 与主机覆盖率对照

在 4J 普通主机实测基础上验证同一原创程序的跨架构可重复性。仅使用普通 AArch64 Linux 用户态 QEMU 仿真和 x86_64 Linux，不涉及目标系统、实际设备、内核或真实硬件。

- 官方 Debian trixie 签名 Release 再核验，arm64 Packages.xz 大小 9,614,816、SHA-256 固定；公开 compiler-rt 19.1.7 相同版本 arm64 包 2,023,796 字节经索引、包元数据和摘要验证后非 root 解包。许可为 Apache-2.0 with LLVM exceptions。归档成员 19 个均为 ELF AArch64。
- ARM64 Linux 动态执行两次、静态执行一次，主机独立执行两次；各自结果 63。动态与原生主机覆盖率字段完全一致，静态单次计数按运行次数比例一致。
- 跨架构五份真实 profile 合并：evaluate 次数 35，三处真假分支计数 10/25、5/20、10/10；主循环 35/5；覆盖 9/10 分支。重复运行 JSON 一致。
- 使用错误 x86_64 归档进行普通 ARM64 Linux 链接被真实拒绝，不接受错架构输入。

[包清单](manifest.json) · [原创复现](probe.py) · [实测](checks.json) · [4J 原样例](../4j/branch.c)。复现需 3T、3Y、4A、4J 的认证隔离工具以及本阶段 package；核验已签名 Release 与固定 arm64 索引后，非 root 解包，使用 probe.py 参数指定各工具根及 4J 同一源文件。第三方包、二进制及 profile 原件不分发。

此验证明确不是 UniXNU 目标依赖闭环、实际系统启动或上游内核修复。4H 目标验收条件仍未满足。
