# 4A · 普通跨目标可重定位对象的符号和重定位关系

使用 3Y 公共 Clang 19.1.7 编译两个独立原创的普通 C 翻译单元（provider 和 consumer），针对 AArch64 Linux ELF 及 Apple arm64 Mach-O，分别测试 PIC 与非 PIC 选项。增加三个经同一个官方签名索引认证的公开 LLVM 辅助包（17,307,528 字节），仅非 root 隔离提取。一个官方包首次返回 HTTP 503，同一官方地址重试一次通过签名索引的大小、SHA-256 与包元数据校验。没有系统安装或第三方二进制再分发。

## 静态结果

四个目标/选项组合，各有两个可重定位对象（8 个对象、68 条重定位条目）。每个 consumer 有三个普通未解析外部名称（public_add、public_pointer、public_value）；对应 provider 均定义它们。bias 与 local_value 是局部符号。Apple 对象中公开 C 名称带下划线前缀，分析时仅用于对照名称；不进行实际链接。

| 样例语义 | ELF AArch64 | Mach-O arm64 |
|---|---|---|
| 外部函数调用 | R_AARCH64_CALL26 | ARM64_RELOC_BRANCH26 |
| 指针数据 | R_AARCH64_ABS64 | ARM64_RELOC_UNSIGNED（本例 8 字节字段） |
| PIC 外部数据引用 | ADR_GOT_PAGE / LD64_GOT_LO12_NC | GOT_LOAD_PAGE21 / GOT_LOAD_PAGEOFF12 |
| 本地数据引用 | ADR_PREL_PG_HI21 等 | PAGE21 / PAGEOFF12 |

在本样例中，ELF 非 PIC 的两个公共数据引用不再用 GOT 类别；Apple 消费对象在 PIC/非 PIC 两个编译选项下的重定位记录一致。这只是当前固定目标和输入的观察，不能据此泛化所有编译或重定位行为。

两个真实格式反例（截断对象、将 Mach-O 交给 ELF 专用 readelf）均拒绝；另有四个抽象缺少 provider 符号的集合对照，分别准确识别缺名，不冒充链接器错误。重复静态记录一致。无 SDK、无目标链接、无目标执行和设备访问。

[原创 provider](provider.c) · [consumer](consumer.c) · [静态验收](probe.py) · [结果](checks.json) · [补充包清单](manifest.json)。这些是实际可重定位对象的静态证据，而非目标系统链接、硬件或 macOS 启动证据。
