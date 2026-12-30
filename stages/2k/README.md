# 2K · 物理内存边界的消费者

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**新增发现**　假如把 Q81A 或 Q18 静态首段的零基址直接交给 XNU，且早期映射走到下述检查，两条 pmap 实现都会因基址为零而触发 panic。即使选择单段也需单独核实这一前提。当前生成器已先拒绝多段输入。没有 O3 调用轨迹，不能推断实际启动结果。

[引用清单](sites.json) · [依赖图](graph.json) · [复扫](scan.py) · [校验](review.py) · [反例](test_trace.py) · [记录](checks.json)

## 问题与证据

沿用 [2J](../2j/README.md) 的 XNU 12377.121.6 `ac9718f` 和 UniXNU `bd69c18`。[架构序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/patches/xnu/series#L19-L96)与 [OS 序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu/series#L4-L56)用于判断补丁归属。用 `/potato-reframe` 将“可否只交接一段”拆为物理地址分类、内核管理范围和统计口径。用编译器的数据依赖追踪区分写入与读取，用集合差检查漏算和误算。两者均无法确定运行时归属。

| 依赖 | 源码行为 | 推断边界 |
| --- | --- | --- |
| 设备树 | [生成器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L336-L344)从单段产生 `dram-base` 和 `dram-size`。[普通](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L560-L570)和 [SPTM](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/arm_init_sptm.c#L1016-L1026) 初始化从 chosen 读取到 `gDramBase`、`gDramSize`，并从基址换算首页号 | 缺属性会触发 panic。[文件选择](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/files.arm64#L10-L54)受配置控制。两条路径分开分析 |
| 区间判定 | [宏](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/mach/arm/vm_param.h#L350-L360) `is_dram_addr` 用无符号差值与大小比较，表示单一区间。`isphysmem` 使用另一对管理范围变量 | 两种判定都不能证明页归属，也不含完整的空洞或保留区清单 |
| 早期映射 | [io_map](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/io_map.c#L68-L101) 在早期直接或经包装调用 `pmap_map_bd_with_options`。[普通](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/pmap/pmap.c#L1915-L1959)与 [SPTM](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/pmap/pmap.c#L1374-L1421) 先检查对齐，再要求基址和大小非零，逐页检查分类一致性，按分类处理 WCOMB | 零值检查在选项分派之前。若错误跨度吞掉空洞，逐页分类也可能一致 |
| 映射属性 | [普通](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/pmap/pmap.c#L5966-L6042)与 [SPTM](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/pmap/pmap.c#L6501-L6577) 的 `wimg_to_pte` 各有 6 处宏引用，涉及 IO、RT、POSTED 系列和 WCOMB。存在直接调用与操作表分派 | 部分选择依赖 `HAS_FEAT_XS`。图列出调用点，未解析运行时函数指针 |
| 首页号 | `pmap_first_pnum` 影响[基数树](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/vm/vm_resident.c#L2963-L3156)索引、插入、反查与[根初始化补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/payload-radix-root-at-startup.patch#L26-L34)。另有 SPTM 空闲位图、休眠和 [MTE 单元](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/vm/vm_mteinfo.c#L1226-L1239)使用 | 线性页数组、SPTM、休眠和 MTE 各有条件。改变基址会影响相对索引 |
| 标签存储 | [监控路径](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/arm_vm_init.c#L1823-L1881)在 `XNU_MONITOR` 和 `HAS_MTE` 下用大小扩展映射末端。[SPTM](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/pmap/pmap.c#L2363-L2465)用基址作标签页正反换算，用大小校验帧数，并有反向查询用于转储 | 断言、编译条件和运行时启用条件有别。未确认 O3 使用这些分支 |
| 管理与统计 | [管理区](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/arm_vm_init.c#L1823-L1881)由 `physBase` 与 `memSize` 定界并向下对齐末端，`memSizeActual` 为零时回退。[引导器统计](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/machine_routines_common.c#L1247-L1279)另算差值，[非 SPTM 补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/memwired-booter-size-accounting.patch#L16-L29)处理实际值非零但小于跨度的情况 | 单凭物理大小无法推出统计量。图仅追踪选定统计路径 |
| 窗外接纳 | [补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L379-L418)把物理边界与管理基址共同用于低侧候选筛选。[后续路径](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L549-L591)逐页接纳或拒绝，统计增量可封顶 | 候选字节、接纳页数、报告增量三者可能不同 |

## 覆盖和反例

Apple 归档 6113 个常规文件中，两个全局名命中 36 行，其中内核目录 23 行含声明、诊断和注释，测试 11 行，LLDB 2 行。另查 `is_dram_addr` 共 19 行，含定义及每条路径的 9 处引用。`pmap_first_pnum` 共 39 行。计数有交集。ECC、模拟标签测试、调试工具与同名的 i386 映射函数均未计为 ARM64 实机调用。

UniXNU 扫描 281 个补丁、2 份序列和 1 个生成器。两个全局名命中 3 行，其中 [2 行](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/zzz-boot-progress.patch#L182-L183)只是上下文，新增的 1 行是窗外筛选。扩展词表按行去重后，XNU 为 26 文件 172 行，UniXNU 为 4 文件 7 行。依赖图的 27 条边从输入指向消费者，含条件和旁路对照。行号指原始文件或补丁自身。

按 [2D](../evidence/common.json) 与 [2J](../2j/results.json) 的两板静态区间，从最低点连续计入 8 GiB 会误收及漏掉各 1.5 GiB，改用 65.5 GiB 跨度则多收 57.5 GiB。单段零基址反例仍触发零值条件，非零基址多段反例仍有空洞。只缩小管理窗口无法同时证明整个物理分类正确。虚拟机记录不参与板级推断。

扫描对完整行做大小写无关的字面子串搜索。清单包括注释和非调用命中。未展开拼接标识符、外部模块、生成源码或任意层间接调用。未应用补丁集或编译验证分支。源码依赖图不承诺完整的运行时调用图。

## 复现与停止条件

Windows x64，Python 3.11.9 标准库。前两条命令只用仓内摘要。完整复扫另需 Git、本地 [Apple 快照](https://codeload.github.com/apple-oss-distributions/xnu/tar.gz/ac9718fb1af618d5ce8678d0dc6e8a58f252216f) 命名为 `XNU.tar.gz` 和含固定提交的本地 UniXNU 仓库路径 `UniXNU`，均可替换为实际路径。仅从归档流和 Git 对象读取，不解包或执行上游代码。

```sh
python -B stages/2k/review.py
python -B stages/2k/test_trace.py -v
python -B stages/2k/scan.py XNU.tar.gz UniXNU
python -B stages/2j/review.py
python -B stages/2j/test_memory.py
python -B stages/review.py
```

`/potato-verify` 记录首次下载在 75 秒时超时，弃用不完整输入。完整归档与 2J 固定的 4 个 XNU 对象一致。复扫比对文件内容索引、命中行及图引用范围。新增 8 项测试、14 项区间回归与 23 项既有检查均通过，退出码为 0。未测试设备。

**建议停在接口边界。** O3 共享层保留原始分段与保留区。通用层分别表达物理分类、管理子集、统计和归属未知状态。暂不 Fork。若保留零基址且确认到达该检查，需在上游映射接口层讨论零值语义。下一步先取得目标编译配置与早期调用可达性证据。选择管理子集另需获准只读取得的运行时内存图、保留区落点、页能力和归属。没有生成 ADT、启动参数、映射或载荷。原创材料沿用[项目许可](../../LICENSE)，上游各自许可不变。
