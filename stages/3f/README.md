# 3F · 宿主头文件声明顺序

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

在 x86_64 Linux 使用 [3D](../3d/README.md) 的参数和依赖，libc6-dev 2.39-0ubuntu8.14，libbsd-dev 0.12.1-1build1.1。从本目录运行[探针](probe.py) `nice -n 15 python3 -B probe.py "$RECIPE" "$HEADERS" "$BUILD"`。见[原始与临时摘要](checks.json)。固定[上游模板](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L52-L72)沿用[原许可](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/LICENSE) BSD-2-Clause-Patent。

按 potato-no-patch 复现原失败，用 `-E -H` 追踪首个错误声明，再按 potato-verify 检查宿主编译与链接退出码。只在临时前缀头的 `bsd/unistd.h` 前依次插入 `sys/types.h` 和 `errno.h`。编译参数不变。

- 严格 C11 下 BSD 头第 61 行的 `getmode` 先使用 `mode_t`，原先类型定义直到后续头文件才出现。提前引入类型头后顺序恢复。GNU11 原本就先定义类型。

- C++17 下前缀头第 7 行先在函数内声明 `program_invocation_short_name`，随后 `copyfile.h` 第 6 行引入 `errno.h`，第 46 行以 C 链接再次声明。提前引入后系统声明在先，冲突消失。

| 样例 | 原版 | 临时副本 |
|---|---|---|
| C11 + copyfile.h | 1 | 0 |
| GNU11 + copyfile.h | 0 | 0 |
| C++17 普通 | 0 | 0 |
| C++17 + copyfile.h | 1 | 0 |

初版探针退出 1，误以为两声明间不应有任何 C 链接块。改用行标记核对声明来源及系统声明所在块，同一修正通过，退出 0。所有样例都引用 `getprogname`，仅检查 ELF，未运行产物。

脚本、包装器与兼容复制头的摘要保持不变。临时目录退出即清理。未修订上游或已安装工具。下一项独立问题是生成接口需要哪些公开头文件。动态链接仍缺合法 libSystem 输入，TAPI 未配置。
