# 2I · 模块依赖与板级配置

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**两块板可以共用静态资源检查，仍需各自的板级配置和 UEFI 适配。** Q81A 和 Q18 各完成 16 KiB 候选与 4 KiB 对照，共 4 份离线方案。两板均不满足所查 Apple 设备树生成器的直接内存输入条件。没有编译 XNU、执行引导或接触真机。

[组合模型](plan.py) · [测试](test_plan.py) · [来源核对](upstream.py) · [版本锁定](upstream.json) · [依赖图与结果](plans.json) · [验收记录](checks.json)

## 责任与复用

按 [UniXNU 贡献规则](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/CONTRIBUTING.md#L5-L26) 分配责任。当前只在本研究仓表示逻辑边界。`research.o3`、`board.yingtian`、`board.lhasa` 和检查节点是合成占位。未创建上游可用的板包或 SoC 仓。固定[设备清单](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml#L7482-L7492)中的 [O1 参考](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml#L2663-L2673)不能替代 O3 样本。未沿用其他平台的寄存器或板级策略。

| 层 | 可用的接口或证据 | 仍需实现或验证 |
| --- | --- | --- |
| 通用 ARM64 与 OS | [架构配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/profile.toml#L1-L11)选择 ArmDTPlatform、ArmCpu、XnuPrelink。[OS 配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L18)锁定 arm64e、macos-27.3-26C5035r 和 XNU 12377.121.6 | 复核最终源码、补丁和 ABI，实际构建未知 |
| XRING O3 | [2D 数据](../evidence/common.json)中的 4+4+2 CPU、PSCI SMC、定时器 PPI 13/14/11/10、GICv3、3 段 RAM 和 44 个保留子节点 | 独立实现共享描述、平台操作和资源转换。时钟、复位、定时器频率、中断路由及内存归属均缺实测 |
| Q81A · yingtian | [2C 接线](../evidence/differences.json)中有 UFS 引脚和 USB 重驱动器引用 | 独立匹配面板、触摸、USB 参数和存储接线 |
| Q18 · lhasa | 独立手机包有额外 DSI 引用，未见上述两种引用 | 另配显示链路、触摸与外围资源。缺少属性不能证明缺少器件 |
| UEFI | [通用包](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/UniXNUPkg.dsc#L50-L58)和[板级固件配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/firmware.py#L12-L21)有各自接口 | 每板需独立确认固件卷、入口、交接数据及返回路径。两板的固件文件与入口 HOB 均标为未知 |

模型将预期板型、代号、根型号、兼容串、[合并样本摘要](../2d/profiles.py)与板级资源绑定。平板包内的 Q18 替代样本、跨板互换及 O1 均被拒绝。没有把静态身份当成真机认证。

## 版本与接口

[组件目录](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/components.toml#L3-L77)的 revision 和[子模块](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/.gitmodules#L1-L12)在父提交 `bd69c18` 中的 gitlink 是两个独立来源。gitlink 是父树记录的子仓提交。[工具目录](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/components.toml#L358-L376)与[工具子模块](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/.gitmodules#L52-L54)也有差异。下表列出短标识，完整提交、文件对象、声明的配方和产物在版本锁定文件中。此轮选用 gitlink 核对接口，目录声明只作对照，不假定两组代码等价。

| 组件 | 目录 / gitlink | 证据与限制 |
| --- | --- | --- |
| ArmDTPlatform | `e8bd8d5d` / `8491e986` | [平台检查](https://github.com/UniXNU/ArmDTPlatform/blob/8491e9868afb0571385a875a9c1a4cb3f0dadd18/ArmDTPlatform.cpp#L228-L249)需要 cpus、arm-io、defaults、options 和 [chosen 下的 NVRAM 代理](https://github.com/UniXNU/ArmDTPlatform/blob/8491e9868afb0571385a875a9c1a4cb3f0dadd18/ArmDTPlatform.cpp#L164-L175)。原厂 FDT 尚未完成这种转换 |
| ArmCpu | `42c850d5` / `3c8744fc` | [GIC 接口](https://github.com/UniXNU/ArmCpu/blob/3c8744fc103254033712706f8c45d31d4e386a72/ArmCpu.cpp#L518-L548)检查 arm-io/intc、区间与步长。[PSCI 入口](https://github.com/UniXNU/ArmCpu/blob/3c8744fc103254033712706f8c45d31d4e386a72/ArmCpu.cpp#L848-L854)读取方法。静态跨度 0x280000 除以允许的步长 0x40000 得 10 个位置，仅算术吻合 |
| XnuPrelink | `dde468a0` / `0ac4483f` | [预链接工具](https://github.com/UniXNU/XnuPrelink/blob/0ac4483f0ae82dda136c6fb831e43ddeb7924c30/emit_prelink.py#L309-L324)接受 4096 或 16384 字节。保留作宿主工具候选，没有运行它 |
| DarwinBoot | `980cb3c6` / `e27fa7b0` | [组件说明](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/README.md#L1-L8)提到多内存区交接。仅作固件接口参考，清单没有为它声明此 OS 的兼容性 |

[源码解析](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L142-L203)优先采用显式本地来源，再考虑设备、SoC、基础目录及 Git 来源。[目录回退](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/components.py#L98-L126)与[已填充子模块](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L209-L233)可能给出不同源码。实际来源须单独记录。模型只接受本次查阅的仓库与 gitlink 配对，不代表上游禁止其他选择。空 ABI 列表记为未知。未来真实 [SoC 来源](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L275-L295)还须锁定自身版本。

## 配置与拒绝条件

- [配置合并](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L62-L83)依次经过架构、SoC、OS、板与匹配的 OS 覆盖，随后移除指定键。[字典递归合并，列表整体替换](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L9-L16)。[补丁顺序](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/patches.py#L14-L33)另计。这里只保留已有架构与 OS 序列，未假设存在 O3 补丁。
- [组件依赖](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/components.py#L20-L49)先访问提供者。上述 4 项均未声明组件依赖。模型额外建立审核依赖，`review_dependencies` 将消费者映射到前置项，`review_order` 是一种合法顺序。[内核归档](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L125-L177)只模拟独立配方。未给标记时按选择顺序排列，显式 `component:` 标记须覆盖所需配方。仅 ArmDTPlatform 与 ArmCpu 进入内核归档。嵌入式提供者、别名与任意脚本不在模型内。
- [2H](../2h/README.md) 的最终布尔选项优先于架构页值。[预链接参数](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L409-L418)可显式覆盖自动页值。模型用 `page_bytes` 表示该参数，仅允许与内核相同，拒绝 4096 和 16384 交叉组合。此限制属于本研究验收条件。
- [2D 解析](../2d/o3.py)确认单个内存节点有 3 个区间。[ADT 生成器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L324-L341)要求单节点且只有 1 个区间。模型仅复核这个必要条件，不运行生成器，不合并空洞或挑选内存窗口。[CPU 与总线导出](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L409-L445)还需时基、启动核次序与唯一导出名称。[RAM 盘驱动](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L327-L350)读取入口参数 HOB，[2A](../../docs/uefi.md) 的 EFI 配置表和 QEMU 回放都不能证明该 HOB 存在。

## 离线复核

Windows x64，Python 3.11.9 标准库。在仓库根目录执行，无需联网、固件或设备。

```sh
python -B stages/2i/plan.py
python -B stages/2i/test_plan.py -v
python -B stages/2h/pages.py
python -B stages/2h/test_pages.py
python -B -m unittest
python -B stages/review.py
```

若已有包含指定提交的 UniXNU 本地 Git 仓库，可将 `UNIXNU_SOURCE` 换成其目录。以下只读命令核对父树 18 个路径、4 个 gitlink 和 4 项目录记录。它不拉取或执行上游代码，也不验证本地子仓的工作树。另通过公开 GitHub 文件接口核对了 4 个 gitlink 版本的文件对象。

```sh
python -B stages/2i/upstream.py UNIXNU_SOURCE
```

`/potato-reframe` 分开配置合并、源码来源和执行条件。`/potato-verify` 用固定输入与独立断言复核。初版曾误收空对象作为归档列表，也误收整数 1 作为布尔引脚标记。已收紧类型并加入 `test_strict_types`。20 项新测试和 49 项既有回归通过，各命令退出 0。反例覆盖缺失依赖、循环、输出冲突、列表替换、补丁逆序、版本混用、错板与伪造的 UEFI 可用状态。合成单区间仅通过形状检查。

**下一项离线工作**　以不含真实地址的合成数据检查多段内存、排除区和 ADT 字段消费者之间的约束。只有确认通用框架确需改动时再评估 Fork。进一步真机只读核实需另获明确许可。

[本仓 MITNA-1.0](../../LICENSE) 适用于原创内容。上游[根许可](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/LICENSE#L1-L6)为 BSD-2-Clause-Patent，[贡献规则](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/CONTRIBUTING.md#L101-L103)保留各目录许可，包括[固件包](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/LICENSE#L1-L6)和 [RAM 盘驱动](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/LICENSE#L14-L23)。此处不分发上游实现、固件或设备日志。
