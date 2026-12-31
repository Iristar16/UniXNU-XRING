# 3T · 通用 AArch64 用户态跨架构验证

**已实际在 x86_64 Debian 主机上编译并运行普通 AArch64 Linux 用户态 ELF。** 这是一套隔离的公开工具链验证，不是 XRING 硬件、Darwin 或 macOS 启动证据。

## 来源与隔离

- [Debian 官方 trixie 仓库](https://deb.debian.org/debian/dists/trixie/) 的 InRelease 使用主机已有 Debian archive keyring 验证三份签名；已认证 Release 日期 2026-11-21。
- amd64 Packages.xz 以已签名索引中的 SHA-256 和长度核验。21 个公开软件包（118,059,116 字节）均按索引校验大小、SHA-256，以及包内名称/版本/架构。仅在独立目录提取，未执行维护脚本、未安装到系统、未注册 binfmt 或修改安全配置。各包原始许可随包保留，仓库不再分发第三方二进制。
- GCC 14.2.0（aarch64-linux-gnu）、binutils 2.44、QEMU user 10.0.13。首次汇编阶段因隔离库未进入宿主链接器搜索路径失败；将所提取的宿主库目录仅传给编译子进程后成功，主机全局环境不变。

## 实验

| 构建/执行方式 | ELF machine | 输出 |
|---|---|---|
| x86_64 本机 | 62 | `0316653ccfdaa989` |
| AArch64 静态链接，QEMU user | 183 | 同上 |
| AArch64 动态链接，QEMU user、隔离的公开 AArch64 libc | 183 | 同上 |
| 独立数学参考 | — | 同上 |

不合法架构选项、错误架构的 x86_64 ELF、非 ELF 文件三个反例均拒绝。两次完整实验记录逐字节一致。仅使用无害算术；没有接触设备、真实硬件寄存器、内核或引导载荷。

[包和签名证据](manifest.json) · [隔离提取脚本](prepare.py) · [原创算术样例](arith.c) · [执行验证脚本](probe.py) · [结果](checks.json)。

下一步可直接复用 3P–3S 的普通应用实验，与 AArch64 Linux 用户态仿真结果进行独立差分，仍然不能将此视作实际目标机或目标系统兼容性证明。
