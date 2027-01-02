# 4N · 窗口外内存的容量反例

[English](README.en.md) · [检查程序](check.py) · [结果](results.json)

**额外一个窗口外表项可能反而减少模型接纳量。** 这是合成描述符与两个固定版本之间的接口实验。没有在平板上运行，没有验证可启动窗口。本实验的表是 darwinboot-memory-outside，区别于 4M 的窗口内排除表。

## 实际执行的部分

在 Linux x86-64 主机以 GCC 14.2、C11 的 -O0 和 -O2 分别编译固定的 [MemoryWindow.h](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L288-L434) 与 [WindowSize.h](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/WindowSize.h)。用最小 UEFI 类型定义和内存读写函数调用原版 DarwinOutsideRanges，采用 64 KiB 对齐、1 MiB 最小长度，不释放启动服务内存。三条合成描述符借用 [4M](https://github.com/Iristar16/UniXNU-XRING/tree/af127d5a145d4bc6d13b85265dd4db8b76f6762b/stages/4m) 的几何。为隔离表项效应，三段都假设为普通空闲内存，忽略全部真实保留区。分别把中段和高段作为固定窗口输入，未运行窗口选址。6 种描述符顺序 × 2 种窗口 × 2 种表容量共 24 例，两档优化输出逐字节一致。

## 静态推算的部分

只模拟 [XNU 补丁两道检查](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L375-L419)。假设 DRAM 边界为 [0, 8 GiB)，保留边界内且位于主窗口下方的整段，再判断这些段合并后的首尾跨度是否超过 4 GiB。各端点已经对齐，未执行 XNU。表格只计窗口外数量。

| 合成主窗口 | 槽数 | C 实跑返回的段（GiB） | 筛选后跨度 | 模型接纳量 |
| --- | ---: | --- | ---: | ---: |
| 中段 | 1 | [0, 2.5) | 2.5 GiB | 2.5 GiB |
| 中段 | 2 | [0, 2.5) 和 [64, 65.5) | 2.5 GiB | 2.5 GiB |
| 高段 | 1 | [4, 8) | 4 GiB | 4 GiB |
| 高段 | 2 | [0, 2.5) 和 [4, 8) | 8 GiB | 0 |

DarwinBoot 以段长选取最大的若干段。XNU 的这条路径还受整组地址跨度约束。多给一个槽位时，两段长度之和为 6.5 GiB，首尾跨度为 8 GiB，模型整组放弃。不能据此把真实设备设为一个槽。板级所有权、实际固件表、首段零基址、窗口选择和 XNU 调用路径都未验证。后续应分开比较通用加载器的返回量与指定消费者的接纳量。

## 复现

从上面固定提交的 DarwinBootPkg/Driver 取得两份同名头文件的原始字节。程序校验 Git blob 后在临时目录编译，要求可信的本机 cc 和 Python 3.11+，无需 SDK、固件或设备。在本目录运行以下命令。

```sh
python3 -IB check.py /path/to/DarwinBootPkg/Driver > local.json
cmp local.json results.json
```
