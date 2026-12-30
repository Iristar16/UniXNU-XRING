# 玄戒 O3 适配 UniXNU 的可行性

**简体中文** · [English](feasibility.en.md) · [项目首页](../README.md)

2026-12-30 · 第一阶段 · 设备为小米 Pad 9 Pro Max（yingtian / Q81A）

## 决策

建议继续研究**可恢复的启动入口和内存交接**。暂不制作刷机镜像。首个有价值的真机结果是能观察到受控入口、取得硬件交接信息并正常返回原系统。XNU 启动、macOS 用户空间和图形加速分别需要独立证据。

锁定的 [UniXNU 设备清单](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml) 有两款 XRING O1 设备，未找到 yingtian 或 XRING O3。另一个 [O3-XNU-Build](https://github.com/nolove3000/O3-XNU-Build/blob/dce15319b2a7ec22b5c68d19d5850d23242e5283/README.md) 的范围是 AVF 虚拟环境下的控制台和内核链接检查，无法据此推断实体设备的引导情况。

## 证据从哪里来

- 从小米 OTA 中恢复 [六个分区](../research/ota.json)。`vendor_boot` 的启动参数含 `yingtian` 和外部版本号，启动配置含 `xring_o3_asic`。内部构建标识另见清单的 `post-build`。
- 基础 DTB 长 275,590 字节。DTBO 表中只有索引 8 同时包含 `XiaoMi Xring_o3 Q81A PAD` 与 `xiaomi-touch-yingtian`，ID 为 `0x19040000`。用 libfdt 合并后根节点型号正确。实机启动时仍可能有固件修订。
- 小米的 [bsp-lhasa-x-oss 分支](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3) 含 [Q81A 板级配置](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad_overlay.dtso#L309-L348) 和 [yingtian 模块清单](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xiaomi-modules/xring-configs/6.18/o3_yingtian/modules_list.bzl#L22-L23)。以固件实物取值为主，开源分支只用来交叉核对，尚未证实其与该 OTA 完全同源。

## 能复用到什么程度

下表为原厂 O3 静态树与 [O1 参考配置](https://github.com/liang1228/UniXNU-xring-o1-common/blob/42939304126d8d211d0a5f234c2f0ec7cd6487be/dts/xring-o1.dtsi) 的比较。地址为十六进制。O1 DTS 仅描述移植用资源子集，部分节点禁用。详细数值见[三机对照](../research/comparison.json)。

| 项目 | yingtian / O3 | violin / O1 | 工程判断 |
| --- | --- | --- | --- |
| CPU | 10 个节点，4+4+2，reg 从 0 到 0x900 | 10 个节点，reg 序列相同 | 可研究 ArmCpu 枚举逻辑，重新验证调度分组和各核能力 |
| PSCI 与定时器 | SMC，PPI 13/14/11/10 | SMC，同一组 PPI | 可对照接口。中断标志单元不同，尚未测得 CNTFRQ |
| GICv3 分发器 / 重分发器 | DDC00000 / DDC80000 | EBC00000 / EBC80000 | stride 均为 40000，映射基址须独立声明 |
| UFS / DWC3 | CC340000 / CC500000 | E1A40000 / E1AC0000 | 可参考驱动结构，时钟、PHY、复位、DMA 必须单独核实 |
| GPU | D2000000，单一 IRQAW | E9F80000，JOB、MMU、GPU 三路 | 不可套用 O1 中断模型，需确认 GPU 版本、固件及地址转换 |
| DPU | D0000000，双 DSI、DSC | [固件代码](https://github.com/liang1228/uefi-violin/blob/3d3c271134112473363ab51a3f62996f451a2383/Platforms/Xiaomi/ViolinPkg/Library/ViolinPlatformLib/ViolinMem.c#L74-L85) 使用 E7000000 | 首先判断有无可继承的显示缓冲区，不能由面板尺寸推导有效行跨度 |
| 触摸与无线 | SPI15、NVT36536E，MT6653 模块线索 | 上游报告 SPI9、NVT-36536，MT6639 | 均需重新核对总线和固件协议，模块名不能证明硬件工作 |

### 为什么不能直接移植 O1 BootShim

[violin 的 BootShim 注释与常量](https://github.com/liang1228/uefi-violin/blob/3d3c271134112473363ab51a3f62996f451a2383/BootShim/BootShim.S#L6-L35) 记录了启动 PC、FDT 和日志区。O3 的 [memdump 保留区](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_reserved_memory.dtsi#L20-L26) 为半开区间 `[0x10000, 0x810000)`，带有 `no-map`。O1 观察到的 PC `0x200000` 在其中。这证明直接沿用布局没有依据，**不能据此断言 O3 实际会被加载到该地址**。

Q81A 静态内存三段合计 8 GiB，其中从 4 GiB 开始的一段仅长 4 GiB。O1 的 11.75 GiB 连续窗口不适用。O3 的 44 个保留子节点中有 31 个带固定区间、12 个带动态分配范围、1 个空节点，含禁用项。不能把静态合计当成用户设备容量，也不能把剩余空间直接当成可写内存。需要对应 SKU 的运行时设备树和实际内存映射。

### 启动条件与 macOS 条件

`android_esp` 为 FAT12，内含 1,585,152 字节的 ARM64 EFI 应用，出现 GBL 字符串。原厂 Android 头为 v4，Linux 内核含 ARM64 Image 与 PE/COFF 头。O1 参考 BootShim 的头部在偏移 0x3c 填零，未提供相同的 PE 入口。先确认目标固件接受的入口类型、参数和异常级别。参见 [AOSP GBL 概述](https://source.android.com/docs/core/architecture/bootloader/generic-bootloader)。这些静态证据不表明设备允许自定义启动，也不代表固件已提供 UniXNU、DarwinBoot 或 GOP。

[macOS 配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/macos.md#L1-L44) 要求满足 [arm64e 条件](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/arm64e.md#L24-L35)。所有启用核心需支持指针认证，EL1 必须能操作所需寄存器，EL0/EL1 指令行为需实测。默认 16 KiB CPU 页要求 TGran16，另有 4 KiB 构建选项。Android 内核名的 4k 后缀和 vendor ramdisk 中的 16K 名称都不足以决定 XNU 页表方案。启动参数提到 pKVM、SMMU 与显示模块，不能据此断定自定义启动时的 EL2 状态或外设访问权限。

## 假设与验证条件

| 编号 | 假设 | 第一阶段结果 | 下一条可判定证据 |
| --- | --- | --- | --- |
| H1 | ARM CPU、PSCI、定时器接口可部分复用 | 静态支持 | 单核时钟稳定、定时中断计数递增，再验证多核 |
| H2 | 可原样沿用 O1 内存布局 | 样本否定 | 新方案需运行时内存图和逐区间不重叠证明 |
| H3 | O1 GPU 中断配置可直接使用 | 样本否定 | 获取实际 GPU 型号、固件 ABI 和中断路由 |
| H4 | 零售机支持可恢复的非持久自定义启动 | 未验证 | 对应固件、授权状态、受支持的启动方式及返回原系统记录 |
| H5 | 目标执行环境允许完整 PAC | 未验证 | 每类核心的能力和受控 EL1/EL0 实测结果 |
| H6 | 能继承当前显示缓冲区 | 未验证 | 实测 GOP 或扫描输出、宽高、行跨度、格式与受保护区域边界 |

## 后续顺序

1. 收集用户设备的系统版本、SKU、授权状态与可读的运行时设备树。只读信息不足时保留未知值。没有受支持的引导与恢复路径时停在主机研究。
2. 确认入口类型、EL、FDT 和实际内存图，单独设计 O3 固件层。首个实验只要求可观测、能安全返回，避免写入存储。
3. 验证单核、PAC、定时器和 GIC 后再进入 XNU。分别记录 XNU 日志、只读根卷、用户空间、显示和输入，最后处理 GPU、无线、音频及电源管理。

截至本阶段，没有确认能够启动的镜像，也没有足够证据估计到达桌面的时间。
