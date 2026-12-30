# 2J · 多段内存与 Apple 设备树

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**建议先在 O3 共享层保留完整的区间清单，暂不 Fork。** 直接导入两板的多段 FDT 需要适配输入侧。仅放宽生成器的检查无法让所选下游接口覆盖全部静态 RAM。若目标只是验证一个已证明归属的子集，目前没有证据要求修改通用内核接口。

[数学模型](intervals.py) · [对照程序](review.py) · [测试](test_memory.py) · [版本锁定](sources.json) · [结果](results.json) · [验收与失败](checks.json)

## 先分清三个量

`/potato-reframe` 将“连续”拆成物理区间是否相邻、生成器接受几段输入、内核管理窗口里哪些页真正归它。物理总量是互不重叠区间的长度之和，首尾跨度还包含空洞，所有权另需运行时证据。借用区间并集核算覆盖率，再按接口逐层核对消费者。两种方法都无法从静态文件确认分配权。

[2D 固定摘要](../evidence/common.json)与 [2I 两板绑定](../2i/plans.json)交叉核对。Q81A 与 Q18 分别来自独立 OTA，合并树摘要不同，以下字节几何相同。表内以 GiB 表示半开区间。

| 静态区间 | 长度 | 至下一段的空洞 |
| --- | ---: | ---: |
| [0, 2.5) | 2.5 | 1.5 |
| [4, 8) | 4 | 56 |
| [64, 65.5) | 1.5 | 无 |

总长 8 GiB，跨度 65.5 GiB，空洞共 57.5 GiB。若从最低地址连续取 8 GiB，会误计 1.5 GiB 空洞并漏掉高处 1.5 GiB。两种错误在总量上恰好抵消。每份样本有 30 个启用固定区间，共 792920064 字节。7 个动态请求共 412745728 字节，另有 1 个空占位和 6 个禁用节点。分配范围无法给出实际落点。保留可复用标志不授予当前使用权。两板的 `usable_bytes` 均为 `null`。

## 从格式到实现

沿用 [2I 来源](../2i/upstream.json)的 UniXNU `bd69c18`、DarwinBoot 子模块 `e27fa7b` 和 [OS 配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L18)所用 XNU 12377.121.6 `ac9718f`。[补丁序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu/series#L33-L56)列出了窗口内排除与窗口外接纳两项补丁。以下结论以这些分支生效为条件，未应用完整补丁集或实际运行任何目标程序。

| 层 | 可核实的条件 | 边界 |
| --- | --- | --- |
| 原厂 FDT | [设备树规范第 3 章](https://devicetree-specification.readthedocs.io/en/latest/chapter3-devicenodes.html)允许多个内存节点或一个节点的多组 reg | [2D](../2d/o3.py)读取一个节点中的 3 段。相邻区间可在数学上合并，原始条目数仍可能触发检查 |
| Apple 设备树格式 | [节点与属性](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/pexpert/device_tree.h#L70-L87)具有计数和可变长度的值 | 格式本身没有规定 RAM 只能有 1 段。新增属性仍需消费者理解 |
| UniXNU 生成器 | [输入检查](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L334-L344)要求恰好一个启用内存节点和一组寄存器范围，输出单对 `dram-base`、`dram-size` | 这是实现约束。[XNU](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L560-L570)将这对值读作 DRAM 边界。不能以总量或含洞跨度冒充连续 RAM |
| ARM64 交接 | [启动字段](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/pexpert/arm64/boot.h#L54-L64)区分 `physBase`、`memSize` 与 `memSizeActual`。[DarwinBoot](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1238-L1244)设置窗口，[排除计算](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L726-L732)可从跨度扣减排除字节 | [XNU 初始化](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/arm_vm_init.c#L1823-L1850)把管理区末端向下对齐，实际大小字段为零时回退到管理区大小。它们不能替代完整物理清单 |
| 主窗口 | [大小检查](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/WindowSize.h#L4-L8)允许 256 MiB 至 16 GiB，步长 2 MiB。[自动大小](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1163-L1207)也受上限约束。[块参数](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L25-L28)为 32 MiB | [排除表是否存在](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L359-L373)会影响加载器路径。[窗口头部](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L168-L182)需要连续空间，不能只看净字节 |
| 窗口内排除 | [生成器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L353-L362)允许 1 至 4096 个槽。[加载器](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L227-L283)容量不足时可合并排除区，牺牲中间空间 | [内核补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L241-L310)忽略零长度、按页向外取整、排序合并并保护头部。加载器统计和最终整页数可能不同 |
| 窗口外 | [生成器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L368-L385)允许 1 至 64 个记录，[加载器](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L288-L308)可描述窗外区间 | [补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L345-L418)扣除保留区并向内取整，仅考虑 DRAM 边界内且在主窗口下方的区间。对齐后的统一映射跨度超过 4 GiB 会放弃这组区间 |

## 为什么只改输入检查仍不够

按上述限制做宽松估计，忽略保留区、所有权、头部及对齐损耗，假定窗外机制可用。56 GiB 空洞大于 16 GiB 主窗口。若覆盖最高段的任意字节，主窗口无法同时触及下方两段。下方最多另计 4 GiB，因此上界为 1.5 + 4 = 5.5 GiB。若不覆盖最高段，则最多覆盖 2.5 + 4 = 6.5 GiB。窗外机制只接纳低地址，不能反过来补回最高段。

**此模型的原始地址覆盖上界为 6.5 GiB。** 这不是可分配量、实机损失或可达到的保证。若运行时布局、补丁或内存消费者不同，必须重新计算。`/potato-delusional` 的挑战是用独立集合枚举尝试推翻区间上界。在 0.5 GiB 单元上核对 8778 组起点和低侧终点，另以 2295 个小域组合和 256 种页掩码核对上界与取整。没有找到超界样本。

## 独立对照与负结果

- **合成数据**　使用字节偏移。256 MiB 单段与有 32 MiB 空洞的同跨度双段，分别得到 256 和 224 MiB 模拟整页所有权。窗口头部按合成已用长度加 `max(span/64, 32 MiB)` 再向上对齐到 16 KiB。仅核对必要条件，不选择真实位置。排除表须精确覆盖所有非归属页，槽不足时直接拒绝。这个无损要求比加载器更严格。
- **虚拟机**　重读 [2F 记录](../evidence/2f.txt)的 63 项描述符，每页按 4096 字节计。去掉 2 项 MMIO 后其余 61 项连续覆盖 512 MiB。只看类型 7 且属性恰为 0x8 的 6 项则有 5 个间隙。按 4 和 16 KiB 整页计算分别为 494407680 和 494354432 字节，与 [2G](../evidence/geometry.json)一致。类型筛选仅用于比较，不能推断最终分配权。
- **拒绝边界**　拒绝错板、替代样本、篡改的记录、重叠、越界、MMIO 冲突、未知归属、不完整动态请求、头部断裂与错误填洞。数学区间可用 2 的 64 次方作为排他端点，模拟窗口不允许该端点进入无符号 64 位字段。首次测试误期望重叠固定区间触发归属冲突，实际更早触发区间重叠，退出 1。只修正断言，单项和全量复核通过。

## 复现与决策

Windows x64，Python 3.11.9 标准库。在仓库根目录离线运行。程序读取已提交摘要，不联网获取源码。`/potato-verify` 记录 14 项新增测试和 69 项回归，最终命令均退出 0。

```sh
python -B stages/2j/review.py
python -B stages/2j/test_memory.py -v
python -B stages/2i/test_plan.py
python -B stages/2h/test_pages.py
python -B -m unittest
python -B stages/review.py
```

**下一步**　只读追踪所有使用 `gDramBase` 与 `gDramSize` 的消费者，验证是否能把物理区间清单与内核管理子集分开。若要直接支持多段输入，优先设计通用生成器的显式多段接口，并把资源清单留在 SoC 层。若还要求覆盖全部静态区间，则需连同加载器和内核窗外映射契约一起评估。没有真实固件内存图、动态保留落点、目标页能力及所有权证据前，不能选择窗口。真机只读验证需另获许可。

本轮没有生成真实 ADT、启动参数、页表或载荷，未运行 XNU、QEMU 或接触设备。原创内容沿用[仓库许可](../../LICENSE)，上游材料保留各自许可。
