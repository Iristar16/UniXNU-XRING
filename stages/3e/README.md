# 3E · 合成数据流水线验收

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

在 x86_64 Linux 非 root 环境用 Python 3.12.3 从本目录运行[探针](probe.py)。按顺序提供专用 Clang 文件、cctools 构建根、MIG 前缀、IIG 和 LZFSE 可执行文件、固定 setup-toolchain.py、cctools/include。需要 llvm-config 18.1.3 与此前构建输入。参数指向本地可信副本。

`nice -n 15 python3 -B probe.py "$CC" "$BUILD" "$MIG" "$IIG" "$LZFSE" "$RECIPE" "$HEADERS"`

按 potato-verify 比对[实测记录](checks.json)。13 项 SHA-256 对应现有构建快照，其他构建可能被拒绝。未覆盖全部系统库与头文件。以下为各项实测结果。

- [Clang](../2u/README.md) 24.0.0git 生成 400 字节 ARM64 Mach-O 可重定位对象。[cctools](../2x/README.md) 1030.6.3 生成 592 字节归档。[LZFSE](../3c/README.md) 压至 320 字节。解压结果和提取成员分别与原归档、原对象逐字节一致。大小仅为本次观测。

- 首次符号检查退出 1，遗漏 nm 的空行和成员标题。改为精确验证空行、`back.a(sample.o):` 和唯一符号 `_sample_twice` 后通过。归档索引及成员顺序也已检查。

- [MIG](../2z/README.md) bootstrap_cmds-138 通过算术接口并拒绝未知类型。[IIG](../3b/README.md) DriverKit-440 的 3 组有效输入中仅 remote 产生调用包装标记，未知类型被拒。仅静态检查生成文本。

- [宿主包装器](../3d/README.md) GNU11 与普通 C++17 算术链接通过。严格 C11 缺 mode_t、C++17 含 copyfile.h 的链接声明冲突、缺宏及非法选项均复现。未执行任何产物。

- 总退出 0。分别把 LZFSE 路径、MIG 前缀换成不存在的路径，再独立用 LZFSE 替代 IIG 参数，均退出 1，依次报告文件、驱动缺失和摘要不符。

优先独立定位宿主头兼容问题，再评估接口文本编译需要的公开头文件。[动态链接](../2y/README.md)仍缺合法 libSystem 输入，TAPI 未配置。未验收完整工具链或设备运行。
