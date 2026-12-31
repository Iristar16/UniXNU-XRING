# 2X · cctools 构建与链接限制

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

**工具构建通过，动态库链接失败。** 复核 [2W 固定源码及依赖](../2w/README.md)后，沿用原配置和 Clang 18.1.3。使用 2 个低优先级任务，内存上限 1536 MiB。构建耗时 47.59 秒，峰值 369 MiB，退出 0。实测 cctools 1030.6.3、ld64 956.6。见 [6 份宿主程序摘要](checks.json)。没有全局安装。

在原配置目录的上一级运行[构建脚本](build.sh)与[诊断脚本](probe.py)。变量分别指向本阶段目录和 [2U 编译器](../2u/README.md)。使用独立 Linux 用户环境，不提供 SDK。

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" "$CLANG" config
```

合成样例用 `libtool` 创建静态库，`ranlib` 建索引，`ar` 列出 2 个成员，`lipo` 确认 arm64，`nm` 检出 `_extra` 和 `_twice`。输入对象引用后者。

未提供归档时 ld64 因 `_twice` 未定义退出 1。加入归档后 ld64 不再报告该符号，但要求链接 `libSystem.dylib`，仍退出 1。两个调用均警告默认框架目录不存在。首次期待链接成功的实验退出 1。按 `/potato-verify` 分离归档与失败诊断后，复核脚本退出 0，只表示复现了上述结果。未证明成员选择或动态库可用。[2V](../2v/README.md) 的通用链接结果不能代替本项。

后续需核实获授权且与链接器兼容的系统库输入。未运行产物、操作设备或构建内核。原创内容沿用[项目许可](../../LICENSE)，上游许可不变。
