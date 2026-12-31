# 2Y · 静态归档与 SDK 依赖

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[2X 动态库实验](../2x/README.md)仍受阻。[Apple 构建说明](https://developer.apple.com/videos/play/wwdc2018/415/?time=934)区分链接时的 SDK 桩文件和运行时实现。[固定链接器诊断](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/InputFiles.cpp#L1652)要求链接 libSystem。[上游说明](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/README.md#L38-L39)指出文本桩依赖 TAPI，现有配置日志明确显示未启用 TAPI。

在 2Q、2R、2S、2T、2W、2X 隔离目录按名称查询，匹配的 SDK 与 `libSystem.tbd` 都属于 LLVM 测试输入。未发现可确认授权且兼容的实际链接输入。未使用样例替代系统库，未下载 SDK 或重新链接。这个限制针对该用户态实验，不能据此判定其他构建路径也需要 SDK。

在本目录运行 `python3 -B probe.py "$CLANG" "$CONFIG"`，参数为 [2U 编译器](../2u/README.md)和已构建工具的配置目录。按 `/potato-verify` 核实[脚本](probe.py)与[记录](checks.json)。首次列表检查遗漏 `__.SYMDEF SORTED`，退出 1。要求索引在首位后，正序、逆序、缺少第二成员这 3 组均通过，退出 0。5 次提取逐字节一致，缺员时符号 `_second` 消失。未运行对象，也未证明链接器选取行为。

[工具清单](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L283-L317)中的 mig、migcom、iig 以及宿主包装工具和 lzfse 均未在 PATH 中找到。flex、bison、公开 Mach 消息头和 libclang 已找到。下一候选为核对 `bootstrap_cmds-138` 的 MIG 生成器依赖，不需要本次动态库输入。iig 还需核对固定源码及上游补丁。未启动这些任务。原创内容沿用[项目许可](../../LICENSE)，上游许可不变。
