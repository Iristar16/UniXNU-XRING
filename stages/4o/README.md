# 4O · 在主机上核对窗口外内存的筛选结果

[English](README.en.md) · [检查程序](check.py) · [结果](results.json)

**高段窗口下，一槽保留 4 GiB，两槽保留 0。** 在 4N 的合成输入上，DarwinBoot 返回的表直接交给上游补丁中的三个 C 函数，48 组对照全部符合 4N 的预测。这里的保留量只统计 arm_vm_outside_init 返回后表中各区间的长度。未执行映射或页面接纳，不能据此选择真机槽数。

## 证据边界

- 静态来源为 [DarwinBoot 头文件](https://github.com/UniXNU/DarwinBoot/tree/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver)、[UniXNU 补丁](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L327-L420)和 [4N 的结果](https://github.com/Iristar16/UniXNU-XRING/blob/43379207c9be1eb68c73b06cef714ab3cca8d062/stages/4n/results.json)。检查四份原始文件的 Git blob 后，仅去掉补丁新增行的加号，保留 arm_vm_outside_pair、arm_vm_outside_add、arm_vm_outside_init 原文。
- 主机实跑使用 Linux x86-64、GCC 14.2、C11。执行 DarwinOutsideRanges 和上述三个函数。UEFI 类型、设备树属性、启动参数、全局变量和页表常量均由测试程序提供。未执行固件、窗口选址或完整内核。
- 真机证据仍为空。没访问 Q18，没刷机。实际内存所有权、保留表、页表几何、DRAM 边界及可用内存仍未知。

## 对照

三条普通空闲描述符的区间为 [0, 2.5)、[4, 8)、[64, 65.5) GiB。主窗口固定为中段或高段。合成 DRAM 边界为 [0, 8) GiB，gPhysBase 取窗口起点，初始无保留区。枚举 6 种描述符顺序、2 个窗口、2 种容量和 2 组页表参数。分别检查加载器表字节对应的数值、总量、筛选后每个区间和对齐边界。表中只计主窗口外的内存。

| 窗口 | 槽数 | 加载器返回量 | 4N 预测 | 4O 主机保留量 |
| --- | ---: | ---: | ---: | ---: |
| 中段 | 1 | 2.5 GiB | 2.5 GiB | 2.5 GiB |
| 中段 | 2 | 4 GiB | 2.5 GiB | 2.5 GiB |
| 高段 | 1 | 4 GiB | 4 GiB | 4 GiB |
| 高段 | 2 | 6.5 GiB | 0 | 0 |

高段两槽时，两个候选区间覆盖的首尾跨度为 8 GiB，超出补丁允许的 4 GiB。即使将模拟 DRAM 上界增至 65.5 GiB，仍返回空表。若保留表完整扣掉首段，剩余 [4, 8) GiB 可以通过。若首段还剩最末一页，仍会触发整组清空。

## 22 组独立边界测试

直接给消费者传入表，绕过加载器。每种配置测试 11 例，覆盖精确上限、多一页、起点偏移、稀疏小段、DRAM 上界变化、两种首段保留情况、部分页保留、跨窗口、跨 DRAM 边界和禁用开关。

其中一个 4 GiB 区间从 2 MiB 开始。假设 4 KiB 页和 2 MiB twig，对齐后跨度仍为 4 GiB。假设 16 KiB 页和 32 MiB twig，首尾向外对齐后跨度为 4 GiB 加 32 MiB，表被清空。两组参数同时改变，直接影响这条用例的是 twig 对齐。后续评估候选窗口时应记录保留区扣除后的首尾和对齐后跨度，单看空闲总量会漏掉这类变化。

## 离线复现

在可信的 64 位小端 Linux 主机上使用 Python 3.11+ 和 cc。按上面的固定提交准备 MemoryWindow.h、WindowSize.h、补丁和 4N 结果，保持原始换行。在本目录运行以下命令。程序只在临时目录编译和加载主机共享库。两档优化各跑相同的 70 例，要求结果相同。JSON 的 ranges_bytes 与 aperture_bytes 均为左闭右开字节区间，空表的 [0, 0] 为桩初始值。

```sh
python3 -IB check.py /path/to/DarwinBootPkg/Driver \
  /path/to/window-outside-memory-adoption.patch \
  /path/to/stages/4n/results.json > local.json
cmp local.json results.json
```
