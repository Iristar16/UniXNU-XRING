# UniXNU-XRING · 2B–4P 实验索引

**简体中文** · [English](README.en.md) · [项目首页](../README.md)

**[4P · 把窗口外筛选计入选址](4p/README.md)**　根据 Q18/Q81A 静态区间构造模拟内存图，在主机上比较 10,768 个候选。真机可用容量仍未知。

**[4O · 在主机上核对窗口外内存的筛选结果](4o/README.md)**　用合成输入运行上游 C 函数，完成 48 组 4N 对照和 22 组边界测试。未在真机运行。

**[4N · 窗口外内存的容量反例](4n/README.md)**　24 组 DarwinBoot 主机对照。增加表项可能降低 XNU 模型接纳量，未在真机运行。

**[4M · 多段内存与 ADT](4m/README.md)**　15 项主机对照通过。移动高段后，除随机种子外解码结果不变，真机归属未验证。

**[3L · Libc 特性头生成](3l/README.md)**　三种配置可复现，15 组宏对照与缺失平台反例通过，未验证完整 SDK。

**[3M · 公开头文件生成与来源核验](3m/README.md)**　33/33 独立检查通过，完整 SDK 仍未验证。

**[3N · 官方发行版来源一致性](3n/README.md)**　同一发行版来源与六个相同输入已确认，目标兼容性仍未验证。

**[3O · 发行版配对 DriverKit 依赖复核](3o/README.md)**　10 项元数据检查通过，目标依赖缺口仍存在。

**[3P · 独立计数器数学](3p/README.md)**　162,817 个独立合成主机用例零差异，非硬件实测。

**[3Q · 有限事件队列公平性](3q/README.md)**　255,212 个合成顺序操作零差异，含优先级饥饿反例。

**[3R · 通用记录健壮解析](3r/README.md)**　121,000 个合成输入零差异，含 6,000 组大小端对照。

**[3S · 独立三阶段闭环](3s/README.md)**　24,576 个合成事件数量守恒、零差异。

**[3T · 通用 AArch64 用户态执行](3t/README.md)**　21 个公开包验证，普通静态/动态 AArch64 ELF 实际仿真运行成功；非目标系统或硬件。

**[3U · AArch64 跨架构差分执行](3u/README.md)**　每种链接配置 539,029 用例及完整流水线与本机记录精确一致。

**[3V · 普通并发 SPSC 队列](3v/README.md)**　三个构建并发执行 2,052,000 个合成事件零差异。

**[3W · 原子指令特性差分](3w/README.md)**　实际 LL/SC 与 LSE 指令观察，复现低特性模拟模型非法指令反例。

**[3X · 可选特性自动选择](3x/README.md)**　16次通用仿真实际运行，10成功、6次预期拒绝。

**[3Y · 跨目标 ABI 静态布局证据](3y/README.md)**　三个编译目标，81项布局观察与6个错误假设拒绝。

**[3Z · 普通函数调用 ABI 静态比较](3z/README.md)**　三个目标实际汇编观察，变参与窄参数约定差异。

**[4A · 跨目标可重定位对象比较](4a/README.md)**　8个普通对象、68条重定位，两类格式反例均拒绝。

**[4B · 普通AArch64 Linux实际链接](4b/README.md)**　80,016次用例执行精确一致，三个真实链接反例拒绝。

**[4C · 普通共享库接口](4c/README.md)**　60,012次用例执行精确一致，五个实际加载/接口反例拒绝。

**[4D · 普通弱符号对照](4d/README.md)**　8个跨目标对象；80,032次Linux执行一致、两个真实链接反例拒绝。

**[4E · 弱引用归档成员选择](4e/README.md)**　60,024次Linux执行；显式引用与弱引用的归档选择实际差异。

**[4F · 普通C++虚调用ABI](4f/README.md)**　类布局及this调整跨目标有差异，30,012次普通Linux/本机执行一致。

**[4G · 普通固定字节接口边界](4g/README.md)**　168,000次执行一致，内部布局不同而规范输出相同。

**[4H · 公开证据验收闸门](4h/README.md)**　30个精确证据文件、18项拒绝对照，明确目标就绪边界。

**[4K · 跨架构覆盖率验证](4k/README.md)**　普通 ARM64 Linux 静态/动态覆盖率、主机对照及五次执行合并，不涉及目标系统。

**[4L · 归档缓存中断恢复](4l/README.md)**　模拟单写者文件异常复现陈旧缓存命中，候选修复七项对照通过，不涉及目标构建。

**[4J · 普通用户态覆盖率验证](4j/README.md)**　认证公开 Clang 19 profile runtime，两次执行计数一致，缺失及损坏输入拒绝。

**[4I · 上游更新复核](4i/README.md)**　两个上游提交、129处文档/目录变化，未见新构建源码或目标证据。

**[3K · 公开头文件](3k/README.md)**　3 个固定源码树中找到部分声明，依赖不完整，暂停编译。

**[3J · 启用 TAPI 的 ld64](3j/README.md)**　有效桩链接成功，3 组错误桩被拒，未运行产物。

**[3I · libtapi](3i/README.md)**　6 组 API 对照符合预期，原 ld64 忽略有效桩。

**[3H · LLVM TextAPI](3h/README.md)**　6 组文本桩对照符合预期，ld64 兼容性未验收。

**[3G · 生成接口](3g/README.md)**　MIG 和 IIG 生成成功，2 组语法检查均因缺少头文件或声明而失败。

**[3F · 宿主头文件](3f/README.md)**　临时副本消除 2 项诊断，保留 2 项通过结果。

**[3E · 合成数据流水线](3e/README.md)**　13 项摘要匹配，归档往返一致，3 个错误输入被拒绝。

**[3D · 宿主包装器](3d/README.md)**　2 组合成宿主链接成功，保留 4 组诊断。

**[3C · LZFSE](3c/README.md)**　3 组往返一致。原样块单比特变化未被检测。

**[3B · IIG 方法选择](3b/README.md)**　仅 remote 组在实现文件中出现 Sum_Invoke，未执行生成代码。

**[3A · IIG 宿主生成器](3a/README.md)**　声明和解析日志通过，未验证方法实现。

**[2Z · MIG 生成](2z/README.md)**　加法接口生成成功，未知类型被拒绝。

**[2Y · 归档复核](2y/README.md)**　3 组静态实验通过，动态链接仍受阻。

**[2X · cctools 构建](2x/README.md)**　归档通过，ld64 要求链接 libSystem。

**[2W · cctools 宿主依赖](2w/README.md)**　两库已构建，宿主链接和配置通过，尚未编译 cctools。

**[2V · Darwin 归档链接](2v/README.md)**　LLVM 18 按需提取归档成员，指定版 cctools 尚未验收。

**[2U · 专用 Clang 验收](2u/README.md)**　4 项专用特性通过，完整工具链尚未验收。

**[2T · Clang 配置](2t/README.md)**　3136 步空跑通过，已启动一次受限编译，尚未验收编译器。

**[2S · LLVM 源码核验](2s/README.md)**　还原 6 份文件的 Git 行尾后，完整根树匹配。尚未编译。

**[2R · LLVM 归档续传检查](2r/README.md)**　新归档通过 gzip 检查，Git 根树不匹配，已在应用补丁前停止。

**[2Q · Clang 源码与补丁往返验证](2q/README.md)**　Clang 子树与固定版本一致，补丁实验结束后 7 份原文件均完整恢复。LLVM 完整源码下载超时，尚未编译。

**[2P · 在 Windows 核验 Darwin 静态库索引](2p/README.md)**　两种成员顺序下均能找到 ARM64 引用的定义。四项 XNU 专用特性查询均返回假。

**[2O · 通用对象格式与工具链准备](2o/README.md)**　现有通用 Clang 可生成 Mach-O 可重定位对象；完整 UniXNU 专用工具链未安装，安全隔离与峰值资源仍待验证。

**[2N · 公开板型与内存容量证据](2n/README.md)**　公开源码与此前静态样本均合计8 GiB，官方RAM SKU及真机运行时仍未知。

**[2M · 实际配置文本生成](2m/README.md)**　原始 doconf 已生成通用模板选项；O3 目标配置及运行时仍未知。

**[2L · 早期映射检查能否到达](2l/README.md)**　模板选中普通 ARM64 文件，是否实际触发检查仍未知。

**[2K · 物理内存边界的消费者](2k/README.md)**　两条早期映射路径均会拒绝零基址。O3 是否触发仍未验证。

**[2J · 多段内存与 ADT](2j/README.md)**　两板静态 RAM 合计各为 8 GiB，首尾跨度为 65.5 GiB。实际内存归属未知。

**[2I · 模块依赖与板级选择](2i/README.md)**　四份离线配置覆盖 Q81A 与 Q18。两板静态 RAM 均有三段，无法直接作为当前 ADT 生成器的内存输入。

**[2H · ARM64 内核页配置](2h/README.md)**　所选 UniXNU 分支分别得到 16 / 16 和 4 / 4 KiB 硬件页与 VM 页组合。O3 支持情况仍未知。

**研究问题**　Pad 9 Pro Max 和小米 18 Fold 可以共用哪些早期平台描述检查？两份原厂固件的 CPU、PSCI、定时器、GIC 和内存描述一致。身份选择、外设接线和内存所有权必须另行核实。没有运行过 O3 真机，也没有启动 macOS。

在仓库根目录运行 `python -B stages/review.py`。只需 Python 3.11 标准库，无需联网或固件。它检查公开证据间的关系、2E 诊断顺序及 4 个日志反例，运行 2F 的 10 组和 2G 的 13 组测试。它不会重新编译 Zig、提取 OTA 或启动 QEMU。固件身份在这个模式下只比对归档摘要。实际文件重建见[复现步骤](reproduce.md)。

[阶段依赖图](index.json) · [通过项与退出码](evidence/tests.json) · [证据校验值](records.py) · [2A 基线](../docs/uefi.md)

| 阶段 | 历史实验与结果 | 公开证据 |
| --- | --- | --- |
| [2B](2b/check.py) | 7 个输入中只有 Q81A 通过原板型检查 | [设备矩阵](evidence/matrix.json) |
| [2C](2c/extract.py) | 独立手机包和原平板包有相同底树，11 项中仅 Q18 叠加层不同 | [字段和接线差异](evidence/differences.json) |
| [2D](2d/o3.py) | 8 组主机检查通过，两板选定描述相等 | [共用字段及两个独立输入摘要](evidence/common.json) |
| [2E](2e/reader.zig) | 8 项 Zig 测试通过，含 2 项原模块测试。一次虚拟启动输出 67 行诊断 | [筛选后的诊断行](evidence/2e.txt) |
| [2F](2f/contract.py) | 独立的第二次虚拟启动记录 63 个描述符。10 组离线测试通过 | [内存图数值](evidence/2f.txt) |
| [2G](2g/granules.py) | 13 组测试通过，按区间和按 4 KiB 单元两种算法一致 | [三档粒度统计](evidence/geometry.json) |

## 2B · 哪些设备可以对照

| 设备 | 板型与代号 | 用途 |
| --- | --- | --- |
| Pad 9 Pro Max | Q81A · yingtian · O3 | 原目标。2A 只接受此板型 |
| Xiaomi 18 Fold | Q18 · lhasa · O3 | 2B 借用平板包中的叠加层，2C 起改用独立手机包 |
| Pad 7S Pro、Pad 7 Ultra | O81A · violin、O80 · jinghu · O1 | [上游固定版本](../research/sources.json)的移植 DTS，用于跨代反例 |
| Xiaomi 15S Pro | O2S · dijun · O1 | 未取样，只列为方法对照候选 |
| Pad 9 Pro | Q81 · shuntian · Qualcomm | 独立平台，未取样，不按名称匹配 Q81A |

参考[小米公开分支表](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/README/README.md)、[O3 板级来源](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3)和[第三方型号索引](https://github.com/KHwang9883/MobileModels/blob/master/brands/xiaomi_cn.md)。[身份用例](2b/boundary.zig)还包括未确认商品型号的 Q1，以及分别只改 model、compatible 的两个合成反例。无真机身份认证结论。

## 2C · 独立固件纠正了什么

平板的 OS4.0.100.3.XBMCNXM 与手机的 OS4.0.100.1.XPNCNXM 来自不同 OTA。手机侧只取元数据、校验属性及两个分区范围，验证 dtbo 的 12 个操作和 vendor_boot 的 98 个操作及两个分区摘要。没有验证整包签名。按 id、rev、model 对齐叠加层，独立 Q18 的合并树比替代样本多出 amg_flip1 的 preset 值 4。此差别可能与版本有关。[独立手机样本](2c/boundary.zig)仍被平板入口拒绝。

[两板对比](2c/compare.py)共发现 3147 个路径差异，含符号与引用编号变化，不能当作硬件差异计数。[解析引用后](2c/wiring.py)，平板 UFS 有 GPIO 66 配置，USB 外围与信号参数不同，手机显示链路多出 dsi_display1。触摸和面板匹配串也不同。

## 2D · 共用解析，分开选板

[身份入口](2d/profiles.py)要求预期板型、根部两个字符串及合并样本摘要都匹配。[检查器](2d/verify.py)覆盖互选、旧 Q18、O1、非目标板、损坏输入及字段错误。CPU 拓扑均为 4＋4＋2，PSCI 描述为 SMC，定时器 PPI 顺序为 13、14、11、10。两板具有相同的三段静态 RAM 和 44 个保留区子节点。未测试真实中断、SMC 或内存分配。

## 2E · 一次虚拟启动，三个不同来源

[诊断程序](2e/probe.zig)先从 QEMU 的 UEFI 表读取通用 virt 设备树，再分别读取嵌入的 Q81A 与 Q18 样本。每个样本有 23 行描述。运行环境是双核 Cortex-A72、TCG、GICv3、512 MiB 和 EDK II，没有模拟 O3 外设。

| 观测项 | 虚拟机固件表 | 两板静态回放 |
| --- | --- | --- |
| CPU 与 PSCI | 2 核，HVC | 10 核，SMC |
| GIC 两段基址 | 0x08000000、0x080a0000 | 0xddc00000、0xddc80000 |
| RAM 区间 | 1 | 3 |
| 固定、动态、占位节点 | 0、0、0 | 31、12、1 |

虚拟计时器频率为 62500000 Hz。2E 只记录 UEFI 内存图条目总数。[日志校验](2e/verify.py)拒绝来源混淆、动态请求计数篡改、PSCI 值变化和缺少返回标志。两个虚拟实验都在返回固件菜单后由监控器退出，进程退出码均为 0。

## 2F · 地址范围与交接限制

[独立只读采集](2f/snapshot.zig)在打印前读取内存图。3024 字节，步长 48。原序号 61 和 62 为低地址 MMIO，故按地址排序时保留原序号。其余 61 条覆盖虚拟 RAM。类型 7 合计 494407680 字节。不能把这份快照视为 O3 的可分配空间或最终交接图。

两板静态数据各有 30 个启用的固定区间、7 个启用的动态请求和 1 个空占位，另有 6 个禁用节点。动态请求合计 412745728 字节，实际地址未知。窗口不表示已分配。[合成测试](2f/test_contract.py)只检查单段模型的单位、位宽、越界和冲突。未序列化 boot_args，未调用 ExitBootServices，未将 Android 设备树作为 Apple 设备树使用。

参考 [UEFI 2.11 §7](https://uefi.org/specs/UEFI/2.11/07_Services_Boot_Services.html)、[设备树保留区](https://devicetree-specification.readthedocs.io/en/latest/chapter3-devicenodes.html)、[XNU ARM64 启动字段](https://github.com/apple-oss-distributions/xnu/blob/main/pexpert/pexpert/arm64/boot.h#L56-L74)和 [Apple 设备树定义](https://github.com/apple-oss-distributions/xnu/blob/main/pexpert/pexpert/device_tree.h#L72-L83)。

## 2G · 16 KiB 是候选假设

[UEFI 页计数](https://uefi.org/specs/UEFI/2.11/07_Services_Boot_Services.html)以 4096 字节为单位。[Arm 转换粒度](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/LearnTheArchitecture-MemoryManagement-101811_0100_00_en.pdf#page=18)取决于处理器和配置。XNU 的[硬件页设置](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/arm64/proc_reg.h#L1672-L1678)和[报告的 VM 页](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/arm/vm_param.h#L63-L99)需要分别核对。[UniXNU 参考配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/arm64e.md#L32)不能证明 O3 支持相同组合。

[逐单元复核](2g/test_granules.py)覆盖虚拟快照的 147457 个 4 KiB 单元。只统计类型 7、属性掩码 0x8 且完整同类的区间。EFI 属性掩码不能确定 CPU 实际缓存设置。

| 假设粒度 | QEMU 完整同类字节 | 排除的类型 7 边缘字节 | O3 固定保留区边界 |
| --- | ---: | ---: | --- |
| 4 KiB | 494407680 | 0 | 全对齐 |
| 16 KiB | 494354432 | 53248 | 全对齐 |
| 64 KiB | 494206976 | 200704 | 一个单元跨两个 no-map 区间 |

64 KiB 的边界在 0x137f8000，两侧均已保留。不能据此计算真机损失。O3 的最高静态 RAM 区间到 0x1060000000（不含），数值覆盖至少需 37 位，不代表存在 37 位可选模式。三段 RAM 之间有空洞，不能直接按首尾跨度推算 XNU 的内存大小。

## 失败记录与未验证条件

- 2B 的同包 Q18 不能替代独立样本。2C 的反例保留在后续摘要检查中。
- 2D 首次测试对 CPU 映射错误类型的预期不正确。正向变体先触发编号检查，反向变体触发重复引用检查。两者均保留。
- 2E 首次录入摘要有一字符错误，输入检查中止。核对原数据后修正。一次受限环境内的 Zig 测试和格式化分别以 3221225477 和 1 退出，后续本地环境下通过，原因未确认。
- 2F 的独立快照补足 2E 未保存的逐项字段。不能证明两次启动的内存图相同。归档复核首次因元组和 JSON 数组的表示差异失败，恢复 JSON 交接后通过。
- 仍缺目标 XNU 构建选项、真实转换能力、固件运行时内存图、保留区落点与所有权、虚拟映射和 Apple 设备树生命周期。仅凭现有静态材料不能确定这些条件。

[仓库许可](../LICENSE)适用于本项目原创贡献。上游源码、规范、工具、固件及其他第三方材料保留各自权利。此目录不分发原厂镜像、设备树二进制、虚拟机固件、内核或设备日志。
