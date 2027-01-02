# 4P · 把窗口外筛选计入选址

[English](README.en.md) · [检查程序](check.py) · [80 组对照](summary.csv) · [原始汇总](results.json)

**在固定 6 GiB 窗口的主机实验里，只提高候选起点下限，覆盖量就增加了 384 MiB。** 这项收益来自原来在窗口上方、被筛掉的内存。窗口内部计入的字节数没有变化。改用 4 GiB 窗口也能得到相同的覆盖量，且模拟的连续头部需求更小。

这里的覆盖量是窗口内扣完排除区的区间，与窗口外筛选保留区间的并集长度，包含映像和引导预留。未执行页映射、逐页探测、内存接纳或完整内核。未连接设备、未刷机。Q18 和 Q81A 的可用 RAM 保持未知。

## 主对照

固定参数为 16 KiB 页、32 MiB twig、链接偏移 0、两张表各 64 个槽、128 MiB 模拟映像。窗口外采用 64 KiB 对齐和 1 MiB 最小段长。单位均为 MiB，起点下限为 0 表示没有额外下限。

| 窗口 | 起点下限 | 选中起点 | 连续头部 | 窗口内 | 窗口外 | 覆盖量 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,048 | 0 | 4,096 | 160 | 2,048 | 1,803.4375 | 3,851.4375 |
| 4,096 | 0 | 4,096 | 192 | 4,096 | 1,803.4375 | 5,899.4375 |
| 6,144 | 0 | 1,664 | 224 | 4,608 | 907.4375 | 5,515.4375 |
| 6,144 | 2,048 | 2,048 | 224 | 4,608 | 1,291.4375 | 5,899.4375 |
| 8,192 | 0 | 32 | 256 | 5,877.875 | 21.9375 | 5,899.8125 |
| 16,384 自动 | 0 | 1,664 | 384 | 4,992 | 907.4375 | 5,899.4375 |

6 GiB 窗口从 1,664 MiB 移到 2,048 MiB，末端从 7,808 MiB 到 8,192 MiB。原先在窗口上方的 384 MiB 进入窗口，原先在开头的 384 MiB 移到下方，仍能由窗口外路径计入。链接偏移设为 16 KiB 后，净收益为 383.984375 MiB。把两张表都缩至 8 槽、偏移为零时，净收益为 396 MiB。该表中的数值依赖具体假设。

自动尺寸按高段首尾跨度计算，在离散布局中触及 16 GiB 上限。8 GiB 对照多保留了 384 KiB，来自一段短于 1 MiB 的碎片。把窗口外门槛和对齐都降为 4 KiB，零偏移下 8 与 16 GiB 的差异消失。8 GiB 方案的头部只需 256 MiB，自动方案需 384 MiB。单项指标无法决定真机选址。

## 输入与方法

1. **静态证据**来自 [Q18/Q81A 的共同记录](https://github.com/Iristar16/UniXNU-XRING/blob/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/evidence/common.json)。三段合计 8 GiB，跨度 65.5 GiB。扣掉 30 个启用的固定保留项，含可复用项，去重后保留区共 756.1875 MiB。7 个动态项和一个占位项未定位。剩余 13 段一律模拟为普通空闲 EFI 描述符，这是偏乐观假设。实际固件内存图和所有权待取证。
2. **主机执行**复用 [4O 的测试环境](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/4o)。编译 DarwinBoot 的自动定长、选址、排除及窗口外函数，并提取 [窗口内补丁](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L220-L311)和[窗口外补丁](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L327-L422)中的 C 函数。设备树、内核全局变量、页表、物理地址转换和 panic 处理均由主机桩代替。假设分配前后可用范围相同。未执行真正的固件分配、失败重试和 ExitBootServices。
3. **搜索算法**固定窗口尺寸后，从下限 0 和每个模拟空闲段内的 32 MiB 网格点调用 DarwinWindowStart。每次保留加载器排名第一的起点，同一组中按起点去重。比较两种页表几何、两种链接偏移、1/2/8/64 槽、五档尺寸。以覆盖量降序排名，平手依次优先小窗口、低下限、低起点。这是有限网格搜索。手动尺寸单独固定，只有自动行使用动态定长函数结果。实际[驱动调用路径](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1163-L1214)可能覆盖配置尺寸。
4. **独立复核**使用 Python 区间运算检查头部连续、排除区完整、页对齐、无保留区和空洞混入、无双计、窗口外区间在映射范围内。假设窗口外消费者看到的 DRAM 为 [0, 8 GiB)。窗口内另列超出该范围的字节数。特别是单槽下选择 64 GiB 高段的个别高分案例只反映局部规则，不能推断这段能启动。[零基址问题](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a/stages/2k)仍在。

主扫描共 16 组参数、80 行窗口结果、10,768 个组内去重候选。Linux x86-64 上 GCC 14.2 的 -O0 与 -O2、描述符正序与逆序均得到相同结果，不把重复验证计入用例数。

### 单独的门槛实验

模拟 [DarwinBoot 的另一种窗口外参数](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1437-L1443)，保持所有描述符均为普通空闲内存，只比较筛选参数。4 KiB 对齐、4 KiB 最小段长下，1,097 个额外候选中有 66 个未通过区间包含检查，都出现在 16 KiB 链接偏移组。它们未参与排名，默认值受影响时以 null 表示。对应条件的默认与最佳不能直接求差。主表采用较粗门槛，无此类未评分项。这里仅核对区间，无法判断真实映射和运行结果。

## 上游对照

- 两个等长的 2 GiB 模拟段上，同为 2 GiB 的窗内量，较低起点只能覆盖 2 GiB，较高起点还能保留低段，总计 4 GiB。
- 对 [sheng #287](https://github.com/UniXNU/UniXNU-sheng/issues/287)，使用完全假设的 2 + 22 GiB 布局。16 GiB 主窗口加 2 GiB 低段只覆盖 18 GiB，另有 6 GiB 在窗口上方。模拟扣除 448 KiB 后覆盖量相应减少。这不是该用户设备的实测布局。
- 对 [UniXNU #367](https://github.com/UniXNU/UniXNU/issues/367)，12 个分别长 1 到 12 MiB 的分离段填入 8 槽，保留长度 5 到 12 MiB 的八段。测试只说明固定版本的选段行为，未重现历史故障。

## 离线复现

使用可信的小端 64 位 Linux、Python 3.11+ 和 cc。准备 [XRING](https://github.com/Iristar16/UniXNU-XRING/tree/7f84c746914b64aabf86a6bbfb566e23e1be1d3a)、[DarwinBoot](https://github.com/UniXNU/DarwinBoot/tree/e27fa7b0708023282b7bc9850e2b913efe96b51c) 和 [UniXNU](https://github.com/UniXNU/UniXNU/tree/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c) 对应提交。程序按 Git blob 校验依赖，在临时目录编译。DarwinBoot.c 只用于固定驱动版本。JSON 中地址和长度默认以字节计，区间为左闭右开。CSV 的增量比较同一行固定尺寸下有无下限搜索的差异，JSON 中 gain 则相对自动尺寸的默认起点。

```sh
python3 -IB check.py /path/to/UniXNU-XRING /path/to/DarwinBoot/DarwinBootPkg/Driver \
  /path/to/UniXNU/profiles/os/macos-27.3-26C5035r/patches/xnu-12377 > local.json
cmp local.json results.json
python3 -IB summary.py local.json > local.csv
cmp local.csv summary.csv
```
