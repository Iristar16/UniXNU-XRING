# 2L · 早期映射检查能否到达

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**结论**　按固定模板的文件选择条件，普通 ARM64 初始化与 pmap 入选，SPTM 对照路径未入选。启动代码在 KMEM 之前有进入零基址检查的条件路径。Q81A、Q18 均缺最终构建和调用证据，实际触发仍未知。

[源码位置与摘要](sources.json) · [来源复核](evidence.py) · [三态模型](reach.py) · [反例](test_reach.py) · [结果](results.json) · [验收](checks.json)

## 文件选择

用 `/potato-reframe` 将 [2K](../2k/README.md) 的条件冲突拆为文件是否入选、控制流能否走到检查、到达时基址是否为零。按构建依赖和程序分支分别核实。静态证据只证明指定条件下的结论。

1. 沿用 [2H](../2h/README.md) 的 [OS 配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L9)和[构建脚本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L857-L861)。UniXNU `bd69c18` 选用 arm64e 配方、XNU 12377.121.6 `ac9718f`，传入 ARM64、BCM2837、DEVELOPMENT。BCM2837 是模板名称。[2I](../2i/README.md) 两板仍是研究占位。
2. [构建规则](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/Makefile#L10-L26)传入小写机器名。[查找顺序](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/SETUP/config/doconf#L184-L195)优先考虑带平台后缀的 SoC 文件，再考虑 SoC 文件。本模型假设[架构序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/patches/xnu/series#L1-L19)提供的机器文件生效且没有更高优先级替换。按[配置展开](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/SETUP/config/doconf#L233-L273)追踪 [DEVELOPMENT](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch#L109-L112) → [KERNEL_DEV → KERNEL_BASE → ARM_EXTRAS_BASE](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch#L25-L28)。
3. 提取的选项有 `config_pmap_ppl`、`nos_arm_asm`、`nos_arm_pmap`，没有 `config_sptm`。[文件表](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/files.arm64#L10-L71)中 SPTM 的 pmap 同时要求汇编选项与 SPTM 选项。[解析器](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/SETUP/config/mkmakefile.c#L481-L513)遇到未满足的正条件会排除文件。普通路径两文件满足条件。[平台文件](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/conf/files.arm64#L1-L9)为标准项。这里只核对这些正条件，未执行配置生成、应用补丁集或推断最终链接。

## 早期时序

[普通入口](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L556-L586)读取 DRAM 属性并调用 `arm_vm_init`，之后初始化串口并推进到 `KPRINTF`。[后续调用](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L627-L690)依次包括控制台、平台中断、CPU 外设和 `machine_startup`。[SPTM 入口](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/arm_init_sptm.c#L1024-L1145)只作顺序对照。按[阶段枚举](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/kern/startup.h#L58-L68)和[状态更新](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/kern/startup.c#L460-L490)，`KPRINTF` 早于 `KMEM`。常规启动沿 [machine_startup](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/machine_routines.c#L515-L531) → [kernel_bootstrap](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/kern/startup.c#L521-L539) → [vm_mem_bootstrap](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/vm/vm_init.c#L106-L136) 才推进至后者。此推导假定前序调用正常返回且没有其他阶段写入。

| 局部路径 | 进入映射的必要证据 | 无法推出的结论 |
| --- | --- | --- |
| [控制台](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_init.c#L547-L554) | [日志检查](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_init.c#L129-L177)经固定区域或有效设备树属性请求 WCOMB。[补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/native-dt-panic-region.patch#L8-L41)还核对属性及长度 | 进入控制台不保证请求映射。两种区域均无证时保留未知 |
| [平台分支](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_init.c#L462-L472) | [控制器路径](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_identify_machine.c#L191-L244)要求非空启动参数、非零 SoC 窗口基址、匹配的主控制器及有效范围 | [硬件导出](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L438-L451)的 [interrupt-controller 空标志](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L205-L228)本身不能证明[字符串匹配](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/gen/device_tree.c#L294-L324)到了 `master`。SoC 窗口基址与 DRAM 基址含义不同 |
| [CPU 外设](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/machine_routines.c#L1364-L1388) | 至少一个相关拓扑字段非零才发起相应请求 | [CPU 节点](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L409-L429)里的亲和性与集群类型不能证明这些字段存在 |

[包装函数](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/machine_routines.c#L1843-L1875)汇入 [io_map](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/io_map.c#L75-L106)。在早期，WCOMB 直接进入带选项函数，普通 IO 经[包装](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/pmap/pmap.c#L2031-L2038)进入。[普通检查](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/pmap/pmap.c#L1915-L1941)和 [SPTM 对照](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/sptm/pmap/pmap.c#L1374-L1403)都先查对齐，再查 DRAM 基址及大小。模型单独研究大小有效时的零基址条件。到达 KMEM 后此早期边不可达。表内各入口独立分析，未穷尽回调、[串口驱动](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_serial.c#L799-L812)或 [FIQ 条件](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_fiq.c#L12-L17)及其[空实现](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/arm/pe_fiq.c#L172-L177)。单条边为假不能排除其他调用。

## 验收与停止条件

模型用 `true` 表示给定前提下已证，`false` 表示该边或事件被排除，`null` 表示未知。6 项输入分别是文件入选、前序完成、调用发生、早于 KMEM、对齐通过和零基址。穷举 729 组三态向量，对照所有未知项取值。对齐失败会先终止该路径，基址未知时仍可证明条件检查可达。两板原始三段均被[单段输入检查](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L334-L344)拒绝。4 和 16 KiB 两档均无法给出实际触发结论。

Windows x64，Python 3.11.9 标准库。前两条命令离线使用仓内摘要。第三条需要 Git、本地 [Apple 固定归档](https://codeload.github.com/apple-oss-distributions/xnu/tar.gz/ac9718fb1af618d5ce8678d0dc6e8a58f252216f) 和含固定对象的 UniXNU 本地路径，替换 `XNU.tar.gz` 与 `UniXNU` 即可。复核 25 份公开文件的摘要、模板依赖和调用顺序。只读文本检查无法证明分支实际执行。

```sh
python -B stages/2l/reach.py
python -B stages/2l/test_reach.py -v
python -B stages/2l/evidence.py XNU.tar.gz UniXNU
python -B stages/2k/review.py
python -B stages/2k/test_trace.py
python -B stages/2i/test_plan.py
python -B stages/2h/test_pages.py
```

`/potato-verify` 记录 9 项新增测试和 40 项相关回归，全部退出 0。下一项有效证据是已有目标构建的配置来源、实际文件清单与宏摘要。若需确认执行，仅在另获许可且已有只读记录时核对板型、调用点、阶段、对齐及基址是否为零等布尔事实。无需原始地址、设备标识或完整日志。没有这些记录则停止，不以新启动补证。本轮未更改构建或内核、未生成引导文件、未连接设备。原创材料沿用[项目许可](../../LICENSE)，上游各自许可不变。
