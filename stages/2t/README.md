# 2T · 从已核验源码准备 Clang

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

**检查点**　CMake 与 Ninja 空跑均退出 0。实际编译启动 1 次，采样时进度为 113/3136，日志已有 111 条对象记录。首个对象是 x86-64 ELF 宿主可重定位文件。尚未验收新编译器和专用特性。

**失败与修正**　首次校验器因 2959 行进度和末行完成计数 3135 小于 3136 而退出 1。Ninja 进度行数不能代表命令总数。保留原配置，改用 `%s/%t` 与 `ninja -t commands` 交叉核对，均为 3136 步，确认包含 `XnuTypeSignature.cpp`、Clang 链接和两个安装组件。重新核对 14 个缓存项，另确认已弃用的 `CLANG_ENABLE_ARCMT` 在本版本对应 `CLANG_ENABLE_OBJC_REWRITER=OFF`。没有重新应用补丁或重新配置。

## 核验步骤

- [配置脚本](configure.py)只接受普通用户主目录中的空工作区。复制 [2S](../2s/README.md) 的独立源码树，复核固定 Git 根树。沿用 [2Q 来源](../2q/sources.json) 与[补丁摘要](../2q/patch-result.json)，先验证补丁双重摘要、7 个原文件及 2 个新增路径缺席，再做正向检查、应用和逆向检查。复核 9 个结果文件标识，再查原目录的 7 个输入及 2 个空缺路径。
- 复用 [2Q 构建选项](../2q/prepare.py)。仅选 AArch64 后端，构建模式为 Release，开启断言，限制 1 个链接任务，使用独立用户安装目录。检查 CMake 缓存与 Ninja 生成器，空跑计划须有编译、链接和完整步数。空跑没有执行这些构建步骤。
- 按 `/potato-verify` 区分真实工具输出与合成反例。[3 项测试](test_configure.py)通过，覆盖字节变化、选项缺失或漂移、空计划和截断计划。见[实测记录](checks.json)。

## 复现与资源边界

Ubuntu 24.04，Clang 与 LLVM 18.1.3、CMake 3.28.3、Ninja 1.11.1。将 `S`、`SOURCE`、`PATCH` 分别指向本阶段脚本目录、已核验的源目录和固定补丁，使用绝对路径。在用户主目录下另建空目录执行。无需重新下载。每次复现使用新目录，回滚时弃用该副本。

```sh
python3 -B "$S/test_configure.py" -v
python3 -B "$S/configure.py" "$SOURCE" "$PATCH"
```

本次使用独立用户任务，优先级为 nice 15，磁盘调度为空闲级。配置上限 800 MiB。实际构建须另行检查资源，宿主至少有 3584 MiB 可用内存和 26 GiB 可用磁盘，不足时内存最多等待 10 分钟。单次构建使用 2 个并行任务，内存上限 2048 MiB，交换空间上限 512 MiB，CPU 上限 180%，时限 8 小时。宿主每 15 秒检查一次，低于 1536 MiB 可用内存或 14 GiB 磁盘即停。监控器仅在本地运行，复现脚本不会自动启动构建或设置资源限制。

仅在上述条件全部满足后才可单次运行 `ninja -C build -j2 install-clang install-clang-resource-headers`。构建完成后才可运行 `python3 -B "$S/../2q/features.py" prefix/bin/clang` 检查[合成对象及反例](../2q/features.py)。没有内核、引导或实机验证。原创内容沿用[项目许可](../../LICENSE)，上游许可保持不变。
