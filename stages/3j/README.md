# 3J · 独立 ld64 识别算术库文本桩

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[2W](../2w/README.md) 的固定源码与依赖配合 [3I](../3i/README.md) 的库和生成头。按[上游配置](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac#L501-L550)独立构建 ld64 956.6，TAPI 检测通过，动态依赖 `libtapi.so.17` 匹配原摘要。[2X](../2x/README.md) 的原链接器哈希未变。双任务，1800 MiB 上限，构建日志时间跨度约 46 秒。未安装。

在非 root Linux 环境从此目录运行[构建](build.sh)及[探针](probe.py)，路径均为绝对路径。参数依次为已有依赖工作区、归档任务根、新用户目录（尚不存在）、[2U](../2u/README.md) 编译器和原链接器。使用 LLVM 18 宿主工具。构建日志与退出码留在新目录。

`nice -n 15 bash build.sh "$OLD" "$JOB" "$OUT"`

`nice -n 15 python3 -B probe.py "$CC" "$LD" "$OUT/config/ld64/src/ld/ld"`

按 potato-verify 对照[记录](checks.json)。同一 [3H](../3h/README.md) 有效桩在原版被忽略，退出 1。新版退出 0。静态检查显示依赖 `@rpath/libToySums.dylib`，导入 `_toy_add` 来自该库。缺少 arm64 时报告架构不符。缺符号和仅另一架构导出时都无法解析符号。三项负例均退出 1。

初次探针误判有效样例也会触发 libSystem 诊断，退出 1。[该分支](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/InputFiles.cpp#L1625-L1653)要求动态依赖列表为空等条件。改用静态依赖与符号来源验收，探针退出 0。仍有框架搜索目录缺失警告。未改系统库检查，未提供库实现、验证合法 libSystem 输入或运行目标文件。上游许可保持不变。
