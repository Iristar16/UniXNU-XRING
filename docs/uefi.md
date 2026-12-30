# 第二阶段 A · ARM64 UEFI 入口与设备树验证

**简体中文** · [English](uefi.en.md) · [项目首页](../README.md)

**2026-12-30 · 主机与 QEMU 已验证 · O3 真机未验证**

本轮只回答一个问题。能否让同一套板级检查逻辑在 ARM64 UEFI 里运行，识别 Q81A 样本，拒绝不匹配的数据，并把控制权交还给固件？五个 QEMU 场景均符合预期。实际使用的是 QEMU 自带的 EDK II 和虚拟 Cortex-A72，未模拟玄戒 O3 片上外设。

[EFI 入口](../uefi/main.zig) · [板级检查](../uefi/platform.zig) · [测试专用入口](../uefi/replay.zig) · [结构化结果](../research/uefi.json) · [串口实录](../research/uefi-serial.txt)

## 已实现的边界

- `yingtian-probe.efi` 是 AArch64 PE32+ EFI 应用，机器号 0xAA64，子系统 10。它依赖已有 UEFI 固件提供系统表、Boot Services 和输出控制台。当前没有生成板级固件卷、Android 启动镜像或 macOS 载荷。
- 程序报告当前异常级别、架构计时器频率、文件系统和块设备协议可见性、GOP 模式及内存描述符计数。只查询协议，不执行磁盘读写、屏幕模式切换或直接访问外设寄存器。
- 普通入口通过 EFI 配置表查找 DTB，检查指针对齐和描述符范围。只处理 4 MiB 内、版本 17 的指定布局，要求头与主体都在同一可读数据描述符内。内存图缓冲区为 128 KiB。表缺失、超界或型号不匹配时报告原因，不推断板型。
- 回放程序直接解析编译时嵌入的本地样本，明确打印 `source=embedded-test-only`。这条路径没有测试小米固件是否会发布 DTB，也没有获取运行时修订。
- Q81A 检查根节点的型号与兼容字符串、GIC 两个基址、内存区间、固定保留区及 `/chosen` 的内存盘字段。保守计入含 reg 的禁用保留项，不能据此判断可分配内存。程序不解引用样本中的物理地址，不调用 ExitBootServices，不加载下一级镜像。所有正常诊断路径都以返回固件为终点。

## 对 UniXNU 接入的影响

锁定版本的 [UniXNURamDiskDxe.c](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L227-L253) 先检查固定地址 `0xA70FF000` 的 mailbox，再尝试读取 `/chosen/linux,initrd-start` 与 `linux,initrd-end`。驱动从 [入口参数 HOB](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L327-L352) 获取设备树。当前诊断应用使用的 EFI 配置表和该 HOB 是两种不同来源。

| 观察 | 对后续实现的约束 |
| --- | --- |
| `o1_entry=reserved` | O1 记录的 PC 落在 Q81A 样本的保留区，不能据此设置 O3 装载地址 |
| `mailbox=outside` | 固定 mailbox 的 24 字节范围不属于样本声明的三个 RAM 区间。不得假设 O3 可以读它。实际映射未知 |
| `initrd=missing` | 静态树中缺少两个字段。运行时是否补全未知。不能仅凭文件系统协议可见就判定 UniXNU 载荷可用 |

因此下一步需要证明引导入口、设备树来源和载荷所有权，再选择固件交接方式。当前没有移植上游 RAM disk DXE，也没有验证 DarwinBoot 或 XNU。

## 五种场景

| 场景 | 数据来源 | 观察结果 | EDK II 再次进入菜单 |
| --- | --- | --- | --- |
| acpi | 普通入口，QEMU 默认配置 | NoTable，未报告目标板 | 是 |
| virt-dt | 普通入口，关闭 ACPI，添加虚拟 GPU | OtherBoard，GOP 1280×800、格式 3 | 是 |
| q81a | 原厂合并 DTB 回放 | 3 个内存区间、31 个固定保留区间、GIC 基址匹配 | 是 |
| violin | Pad 7S Pro 移植树回放 | OtherBoard | 是 |
| jinghu | Pad 7 Ultra 移植树回放 | OtherBoard | 是 |

EL1、62.5 MHz、GOP 分辨率均属于虚拟机。格式 3 表示仅 BLT，未证实线性帧缓冲区可用。串口保留了 EDK II 在应用运行前报告的随机数、固件卷写入工作区、TPM 和部分驱动启动异常。本轮不验证这些服务。验收要求在应用退出标记**之后**看到固件启动 BootManagerMenuApp，单独的退出打印不算成功。记录裁去控制字符和菜单动画。

## 最小复现

可先独立验证已提交的串口文本、JSON、知识图谱和两个反例，无需工具链或网络。

```sh
python -m unittest -v test_efi_lab test_research.Evidence.test_graph
```

本轮使用 Windows x86_64、Python 3.11.9、[Zig 0.14.1](https://ziglang.org/download/0.14.1/zig-x86_64-windows-0.14.1.zip)、[QEMU Windows 20261218](https://qemu.weilnetz.de/w64/qemu-w64-setup-20261218.exe) 中的 QEMU 11.2.0 与 edk2-stable202608。工具包的校验值可查 [Zig 索引](https://ziglang.org/download/index.json) 和 [QEMU SHA-512](https://qemu.weilnetz.de/w64/qemu-w64-setup-20261218.sha512)。实验用固件 SHA-256 记录在 `research/uefi.json`。其他版本的串口输出和协议枚举可能不同。

将 `ZIG`、`QEMU` 和 `QEMU_EFI` 环境变量分别指向 zig、qemu-system-aarch64 和 edk2-aarch64-code.fd 的本地路径。以下命令按目标任选一条。完整实验要求先完成[第一阶段构建](reproduce.md)，本地已有样本时无需重新下载。

```sh
# 只编译普通入口并运行基础单测
python efi_lab.py

# 普通入口和两种虚拟固件配置，无小米样本
python efi_lab.py --qemu

# 完整实验，含五项 Zig 单测和五个 QEMU 场景
python efi_lab.py --samples --qemu
```

脚本检查 PE 头与源文件格式。QEMU 使用 TCG、512 MiB RAM、单个只读 FAT 目录，不启用网络或宿主设备直通。每个场景最多等待 45 秒，观察返回后结束虚拟机。输出位于 `local/stage2/out/`。样本回放二进制包含第三方 DTB，只用于本地验证，不要上传。构建时间戳可能改变 PE 摘要，跨环境以输入摘要和可见行为作比较。

## 真机门槛与回滚

本轮停在虚拟验证。未连接、解锁、刷写或擦除设备。进入真机只读调查前需设备所有者明确授权，并确认实际型号、RAM 规格及完整系统构建号。最小只读信息是系统可见的引导锁状态、运行时根节点型号、内存与保留区间、chosen 中是否有 initrd 字段。只保留脱敏汇总，不采集账号、序列号和完整启动参数。若系统未公开这些信息，保留未知。只读信息不能证明允许临时引导，任何启动实验都需另行评估和授权。

本阶段为单独提交，回滚可在新分支撤销该提交。第一阶段基线为 [a5a2c1e](https://github.com/Iristar16/UniXNU-yingtian/commit/a5a2c1e0c62d240b62b61c448e23ac95f25348b3)，原始固件缓存和上游仓库不受影响。

参考 [UEFI 系统表](https://uefi.org/specs/UEFI/2.10/04_EFI_System_Table.html)、[设备树格式](https://devicetree-specification.readthedocs.io/en/latest/chapter5-flattened-format.html)、[QEMU ARM 系统模拟](https://www.qemu.org/docs/master/system/target-arm.html)。
