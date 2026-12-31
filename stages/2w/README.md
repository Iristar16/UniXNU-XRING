# 2W · cctools 宿主依赖

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

**通过**　两个用户目录共享库构建成功。[2V](../2v/README.md) 固定的 cctools-port 1030.6.3 / ld64 956.6 配置退出 0，探测到 `_Block_release`、`dispatch_once` 和 `dispatch/dispatch.h`。未编译 cctools 或使用专用 ld64。

[上游脚本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py)第 27–29、176–208、245–271 行区分 [2Q 固定 LLVM](../2q/sources.json) 与宿主编译器。这里使用 Ubuntu 24.04 的 llvm-config、Clang 与 LLVM 18.1.3，CMake 3.28.3 和 Ninja 1.11.1。按上游探测，宿主不支持 `-Wno-error=unused-but-set-global`，因此 C 标志留空。未重建 LLVM。未找到 autoconf、automake、libtoolize，现成 configure 脚本足以完成本轮。

[Swift 发布源码](https://github.com/swiftlang/swift-corelibs-libdispatch/tree/024805abec6daa9cdda569fd736b9c7686dfd735)标签 `swift-6.4.0-RELEASE` 同时提供 libdispatch 和 BlocksRuntime。将该源码和 [cctools-port](https://github.com/tpoechtrager/cctools-port/tree/627072c3720a03efd0ce061161c10b0ca09b8fc7) 按[记录](checks.json)中的提交解包到用户主目录下全新工作区的 `dispatch` 和 `tools`，去掉归档顶层目录。首次检查误用 LLVM 固定根入口，退出 1，未构建。改为同一算法分别检查各自的官方 Git 根树，两者均匹配。

将 `S` 设为本阶段目录的绝对路径，使用 Python 3.12 和 Bash，在工作区按顺序运行[准备](prepare.sh)和[合成实验](probe.sh)。实际准备任务限 2 个并行任务、1024 MiB 内存。

```sh
nice -n 15 ionice -c3 bash "$S/prepare.sh"
nice -n 15 ionice -c3 bash "$S/probe.sh"
```

按 `/potato-verify` 验收。合成 Linux 静态库缺少两项依赖时链接退出 1，诊断命中两个库的符号。显式提供两库后退出 0，产物定义 `sample`，ELF 依赖表含两个库。未运行样例，未验证动态加载、Mach-O 专用链接器或硬件。下一步可独立核验固定工具的用户级构建。保留[项目许可](../../LICENSE)及上游许可。
