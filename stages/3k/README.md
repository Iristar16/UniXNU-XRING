# 3K · 公开头文件能否满足生成接口

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

**依赖未闭合，暂停编译。** 使用 [3G](../3g/README.md) 算术接口的诊断和目标 `arm64-apple-macos13.0`。最低部署版本无法确定 SDK 版本。没有证据证明以下发布版构成与生成器匹配的用户态头集合。

MIG 需要的 [string.h](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/include/string.h#L58-L62) 存在于 Libc-1752.100.10。[下一层](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/include/_string.h#L61-L66)需要类型、可用性和系统声明。XNU-12377.121.6 提供部分候选，包括 `_size_t.h` 和 `_null.h`。现有 [cctools 兼容头](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/include/sys/cdefs.h#L1-L4)在 Apple 目标下通过 `include_next` 继续寻找 sys/cdefs.h，原搜索路径没有下一份。若直接使用 [Libc 源码头](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/include/sys/cdefs.h#L35-L41)，其默认 ARM 分支还要求 `libc-features.h`，三个树中均无此文件名。尚需核实目标特性生成规则和实际安装布局。

IIG 的 [DriverKit/IORPC.h](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/IORPC.h#L33-L241) 与 IOKit 同名头具有相同 Git 对象。找到 6 项候选声明，详见[记录](checks.json)。Mach 描述符依赖条件分支。匹配的名字不能证明 ABI 一致。[OSObject.iig](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/OSObject.iig#L38-L51) 在非内核且非 IIG 处理阶段包含 string.h 与 `DriverKit/OSMetaClass.h`。三树均未找到该路径或对应 iig 输入。libkern 的同名文件未用作替代。

[公开规则](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/Makefile#L6-L7)使用 SDKROOT 与 GNU++2b，而合成解析用 C++17。该差异仍需核实。以上仅追踪候选依赖，不代表算术样例直接包含 OSObject，也不排除其他发布渠道。未尝试拼装 SDK、编译或运行。

按 potato-verify 在本目录执行 [探针](probe.py) `python3 -B probe.py`，退出 0。GitHub 树元数据未截断，Libc、XNU、[IOKitUser](https://github.com/apple-oss-distributions/IOKitUser/tree/323ead896d04424f87184d8f6ff0cce811aab106) 的文件对象条目分别为 1497、6113、334。探针检查路径与固定对象，声明和分支由人工核对。各仓根许可为 APSL 2.0，Libc 字符串头另有 Berkeley 条款。仅发布原创分析和元数据。
