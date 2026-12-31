# 4J：独立普通用户态覆盖率运行库

**边界：** 仅普通 x86_64 Linux 用户态原创算术程序。未构建目标内核、未链接 Apple 目标、未执行任何真实设备操作；不代表上游问题或目标系统已解决。

上游文档增量审核（4I）未发现新的目标构建依赖。这里仅独立验证公开 Clang 19.1.7 覆盖率工具本身，包来自 Debian trixie 已签名索引，核验包名、版本、架构、大小及 SHA-256。公开 [Debian 包](https://packages.debian.org/trixie/libclang-rt-19-dev) 的许可声明为 Apache-2.0 with LLVM exceptions；仅私有非 root 解包，不发布其二进制或第三方源码。

观察：

- 没有 profile archive 时，普通编译链接真实拒绝。
- 使用隔离资源和匹配的公开普通主机 runtime，两次独立执行求和均为 63，产生两份真实 profile。
- 合并后 evaluate 执行 14 次，三个条件真假计数分别为 4/10、2/8、4/4；主循环 14/2；覆盖 9/10 分支（90%），2/2 函数。
- 损坏及缺失 profile 均拒绝。重复运行输出完全一致。
- 初次仅链接归档的尝试虽执行算术但没有生成 profile，保留为失败观察；最终使用普通编译器覆盖率驱动在隔离资源目录执行。

[固定包清单](manifest.json) · [原创样例](branch.c) · [复现脚本](probe.py) · [实测数据](checks.json)

复现需要 3Y、4A 已认证隔离 Clang/LLVM 工具及本目录公开 runtime 包。按既有认证索引流程检查签名与索引摘要，执行 prepare.py 非 root 解包，再运行 probe.py 指定三个隔离工具根目录。只在普通 Linux 用户态使用。此结果不提供真实目标系统依赖或内核诊断。
