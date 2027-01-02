# UniXNU-XRING

**简体中文** · [English](README.en.md)

**[4P · 把窗口外筛选计入选址](stages/4p/README.md)**　根据 Q18/Q81A 静态区间构造模拟内存图，在主机上比较 10,768 个候选。真机可用容量仍未知。

**[4O · 在主机上核对窗口外内存的筛选结果](stages/4o/README.md)**　用合成输入运行上游 C 函数，完成 48 组 4N 对照和 22 组边界测试。未在真机运行。

**[4N · 窗口外内存的容量反例](stages/4n/README.md)**　24 组 DarwinBoot 主机对照。增加表项可能降低 XNU 模型接纳量，未在真机运行。

**[4M · 多段内存与 ADT](stages/4m/README.md)**　15 项主机对照通过。移动高段后，除随机种子外解码结果不变，真机归属未验证。

**[3L · Libc 特性头生成](stages/3l/README.md)**　三种配置可复现，15 组宏对照与缺失平台反例通过，未验证完整 SDK。

**[3M · 公开头文件生成与来源核验](stages/3m/README.md)**　33/33 独立检查通过，完整 SDK 仍未验证。

**[3N · 官方发行版来源一致性](stages/3n/README.md)**　同一发行版来源与六个相同输入已确认，目标兼容性仍未验证。

**[3O · 发行版配对 DriverKit 依赖复核](stages/3o/README.md)**　10 项元数据检查通过，目标依赖缺口仍存在。

**[3P · 独立计数器数学](stages/3p/README.md)**　162,817 个独立合成主机用例零差异，非硬件实测。

**[3Q · 有限事件队列公平性](stages/3q/README.md)**　255,212 个合成顺序操作零差异，含优先级饥饿反例。

**[3R · 通用记录健壮解析](stages/3r/README.md)**　121,000 个合成输入零差异，含 6,000 组大小端对照。

**[3S · 独立三阶段闭环](stages/3s/README.md)**　24,576 个合成事件数量守恒、零差异。

**[3T · 通用 AArch64 用户态执行](stages/3t/README.md)**　21 个公开包验证，普通静态/动态 AArch64 ELF 实际仿真运行成功；非目标系统或硬件。

**[3U · AArch64 跨架构差分执行](stages/3u/README.md)**　每种链接配置 539,029 用例及完整流水线与本机记录精确一致。

**[3V · 普通并发 SPSC 队列](stages/3v/README.md)**　三个构建并发执行 2,052,000 个合成事件零差异。

**[3W · 原子指令特性差分](stages/3w/README.md)**　实际 LL/SC 与 LSE 指令观察，复现低特性模拟模型非法指令反例。

**[3X · 可选特性自动选择](stages/3x/README.md)**　16次通用仿真实际运行，10成功、6次预期拒绝。

**[3Y · 跨目标 ABI 静态布局证据](stages/3y/README.md)**　三个编译目标，81项布局观察与6个错误假设拒绝。

**[3Z · 普通函数调用 ABI 静态比较](stages/3z/README.md)**　三个目标实际汇编观察，变参与窄参数约定差异。

**[4A · 跨目标可重定位对象比较](stages/4a/README.md)**　8个普通对象、68条重定位，两类格式反例均拒绝。

**[4B · 普通AArch64 Linux实际链接](stages/4b/README.md)**　80,016次用例执行精确一致，三个真实链接反例拒绝。

**[4C · 普通共享库接口](stages/4c/README.md)**　60,012次用例执行精确一致，五个实际加载/接口反例拒绝。

**[4D · 普通弱符号对照](stages/4d/README.md)**　8个跨目标对象；80,032次Linux执行一致、两个真实链接反例拒绝。

**[4E · 弱引用归档成员选择](stages/4e/README.md)**　60,024次Linux执行；显式引用与弱引用的归档选择实际差异。

**[4F · 普通C++虚调用ABI](stages/4f/README.md)**　类布局及this调整跨目标有差异，30,012次普通Linux/本机执行一致。

**[4G · 普通固定字节接口边界](stages/4g/README.md)**　168,000次执行一致，内部布局不同而规范输出相同。

**[4H · 公开证据验收闸门](stages/4h/README.md)**　30个精确证据文件、18项拒绝对照，明确目标就绪边界。

**[4K · 跨架构覆盖率验证](stages/4k/README.md)**　普通 ARM64 Linux 静态/动态覆盖率、主机对照及五次执行合并，不涉及目标系统。

**[4L · 归档缓存中断恢复](stages/4l/README.md)**　模拟单写者文件异常复现陈旧缓存命中，候选修复七项对照通过，不涉及目标构建。

**[4J · 普通用户态覆盖率验证](stages/4j/README.md)**　认证公开 Clang 19 profile runtime，两次执行计数一致，缺失及损坏输入拒绝。

**[4I · 上游更新复核](stages/4i/README.md)**　两个上游提交、129处文档/目录变化，未见新构建源码或目标证据。

**[3K · 公开头文件](stages/3k/README.md)**　3 个固定源码树中找到部分声明，依赖不完整，暂停编译。

**[3J · 启用 TAPI 的 ld64](stages/3j/README.md)**　有效桩链接成功，3 组错误桩被拒，未运行产物。

**[3I · libtapi](stages/3i/README.md)**　6 组 API 对照符合预期，原 ld64 忽略有效桩。

**[3H · LLVM TextAPI](stages/3h/README.md)**　6 组文本桩对照符合预期，ld64 兼容性未验收。

**[3G · 生成接口](stages/3g/README.md)**　MIG 和 IIG 生成成功，2 组语法检查均因缺少头文件或声明而失败。

**[3F · 宿主头文件](stages/3f/README.md)**　临时副本消除 2 项诊断，保留 2 项通过结果。

**[3E · 合成数据流水线](stages/3e/README.md)**　13 项摘要匹配，归档往返一致，3 个错误输入被拒绝。

**[3D · 宿主包装器](stages/3d/README.md)**　2 组合成宿主链接成功，保留 4 组诊断。

**[3C · LZFSE](stages/3c/README.md)**　3 组往返一致。原样块单比特变化未被检测。

**[3B · IIG 方法选择](stages/3b/README.md)**　仅 remote 组在实现文件中出现 Sum_Invoke，未执行生成代码。

**[3A · IIG 宿主生成器](stages/3a/README.md)**　声明和解析日志通过，未验证方法实现。

**[2Z · MIG 生成](stages/2z/README.md)**　加法接口生成成功，未知类型被拒绝。

**[2Y · 归档复核](stages/2y/README.md)**　3 组静态实验通过，动态链接仍受阻。

**[2X · cctools 构建](stages/2x/README.md)**　归档通过，ld64 要求链接 libSystem。

**[2W · cctools 宿主依赖](stages/2w/README.md)**　两库已构建，宿主链接和配置通过，尚未编译 cctools。

**[2V · Darwin 归档链接](stages/2v/README.md)**　LLVM 18 按需提取归档成员，指定版 cctools 尚未验收。

**[2U · 专用 Clang 验收](stages/2u/README.md)**　4 项专用特性通过，完整工具链尚未验收。

**[2T · Clang 配置](stages/2t/README.md)**　3136 步空跑通过，已启动一次受限编译，尚未验收编译器。

**[2S · LLVM 源码核验](stages/2s/README.md)**　还原 6 份文件的 Git 行尾后，完整根树匹配。尚未编译。

**[2R · LLVM 归档续传检查](stages/2r/README.md)**　新归档通过 gzip 检查，Git 根树不匹配，已在应用补丁前停止。

**[2Q · Clang 源码与补丁往返验证](stages/2q/README.md)**　Clang 子树与固定版本一致，补丁实验结束后 7 份原文件均完整恢复。LLVM 完整源码下载超时，尚未编译。

**[2P · 在 Windows 核验 Darwin 静态库索引](stages/2p/README.md)**　两种成员顺序下均能找到 ARM64 引用的定义。四项 XNU 专用特性查询均返回假。

**[2O · 通用对象格式与工具链准备](stages/2o/README.md)**　现有通用 Clang 可生成 Mach-O 可重定位对象；完整 UniXNU 专用工具链未安装，安全隔离与峰值资源仍待验证。

**[2N · 公开板型与内存容量证据](stages/2n/README.md)**　公开源码与此前静态样本均合计8 GiB，官方RAM SKU及真机运行时仍未知。

**[2M · 实际配置文本生成](stages/2m/README.md)**　原始 doconf 已生成通用模板选项；O3 目标配置及运行时仍未知。

**[2L · 早期映射检查能否到达](stages/2l/README.md)**　模板选中普通 ARM64 文件，是否实际触发检查仍未知。

**[2K · 物理内存边界的消费者](stages/2k/README.md)**　两条早期映射路径均会拒绝零基址。O3 是否触发仍未验证。

**[2J · 多段内存与 ADT](stages/2j/README.md)**　两板静态 RAM 合计各为 8 GiB，首尾跨度为 65.5 GiB。实际内存归属未知。

**[2I · 模块依赖与板级选择](stages/2i/README.md)**　四份离线配置覆盖 Q81A 与 Q18。两板静态 RAM 均有三段，无法直接作为当前 ADT 生成器的内存输入。

**[2H · ARM64 内核页配置](stages/2h/README.md)**　所选 UniXNU 分支分别得到 16 / 16 和 4 / 4 KiB 硬件页与 VM 页组合。O3 支持情况仍未知。

**小米 Pad 9 Pro Max · 玄戒 O3 · Q81A · 原生 macOS 移植可行性研究**

Independent bring-up research for Xiaomi Pad 9 Pro Max. An AArch64 UEFI diagnostic runs under QEMU/EDK II. No device boot, UniXNU handoff or macOS result has been demonstrated.

[可行性报告](docs/feasibility.md) · [复现实验](docs/reproduce.md) · [实验与失败记录](docs/experiments.md) · [设备证据](docs/devices.md) · [知识图谱](research/graph.json)

## 当前结论

**[阶段 2B–4P · 研究索引与复核](stages/README.md)**　已对比 Pad 9 Pro Max 和小米 18 Fold 的独立固件，完成只读诊断、内存交接模型及页粒度分析。QEMU 中观测的是通用 ARM64 虚拟机。两板均为静态样本，尚无真机启动证据。[离线验证](stages/review.py) · [阶段关系与证据](stages/index.json)

**第二阶段 A · ARM64 UEFI 诊断程序已在 QEMU 中运行并返回固件菜单。** 5 个模拟场景、5 项 Zig 测试通过。Q81A 数据来自嵌入的原厂设备树样本。没有在真机上验证启动、Recovery、桌面或外设。仓库没有刷机包，请勿把中间文件写入设备。

[UEFI 构建与验证](docs/uefi.md) · [Zig 源码](uefi/) · [实验数据](research/uefi.json) · [串口记录](research/uefi-serial.txt)

在 `OS4.0.100.3.XBMCNXM` 样本中，工具从 11 个叠加层里识别出 Q81A，合并出设备树，并用两款 O1 平板的公开配置做了对照。三者都有 10 个 CPU 节点，PSCI 调用方式和架构定时器中断编号一致。**O1 的引导地址不能照搬**。参考板记录的 `0x200000` 落入 O3 静态设备树的保留区，GIC、UFS、USB 和 GPU 的寄存器地址也不同。

| 设备 | 本项目已完成 | 原生 macOS 真机证据 |
| --- | --- | --- |
| Pad 9 Pro Max · yingtian | 原厂 OTA 六分区校验、设备树回编、QEMU 回放 | 无 |
| Xiaomi 18 Fold · lhasa | 独立 OTA 两分区校验、静态对照与跨板拒绝测试 | 无 |
| Pad 7S Pro · violin | 编译上游 DTS，比较中断、内存及外设 | 引用版本仅报告 iPadOS 真机进度 |
| Pad 7 Ultra · jinghu | 编译上游 DTS，核对共享 O1 描述 | 引用版本仅有主机验证 |

## 快速验证

使用 Python 3.11，克隆后即可在断网环境检查公开数据和解析器。完整设备树构建另需下载约 96 MB 公开输入，见[复现指南](docs/reproduce.md)。

```sh
git clone https://github.com/Iristar16/UniXNU-XRING.git
cd UniXNU-XRING
python -m unittest -v
python -B stages/review.py
```

| 入口 | 用途 |
| --- | --- |
| [fetch.py](fetch.py) 与 [sources.json](research/sources.json) | 按提交和 SHA-256 固定 7 个仓库中的 31 份输入 |
| [ota.py](ota.py) 与 [ota.json](research/ota.json) | 分段下载、校验和还原选定分区，清单标明哪些分区只读取了元数据 |
| [board.py](board.py) 与 [board.json](research/board.json) | 解析启动头、EFI、DTB 与 DTBO，合并板级配置 |
| [build.py](build.py) 与 [comparison.json](research/comparison.json) | 编译三款设备的 DTB，对比资源，检测保留区冲突 |
| [efi_lab.py](efi_lab.py) 与 [test_efi_lab.py](test_efi_lab.py) | 交叉编译 ARM64 EFI、验证模拟器启动与返回证据 |
| [test_research.py](test_research.py) | 损坏输入、错误架构、地址边界、跨设备差异和证据链测试 |
| [graph.json](research/graph.json) | 设备、芯片、假设及可定位到字段的证据 |

## 如何贡献

欢迎补充不同系统版本、内存规格的脱敏证据。按[设备记录模板](docs/devices.md#证据提交模板)注明样本、来源、方法、结果和未验证项。请勿上传原厂镜像、密钥、设备标识或未经处理的完整日志。

这是独立社区研究，与小米、Apple 和 [UniXNU 上游](https://github.com/UniXNU/UniXNU) 没有隶属关系。[MIT + NO ANTHROPIC License (MITNA-1.0)](LICENSE) 适用于本仓库原创代码和文档，属于源码可见许可，并非 OSI 认可的开源许可证。此前已依 [MIT 许可证](https://github.com/Iristar16/UniXNU-XRING/blob/4769345e444bfeb03f8bc48d5fd80f11e80c6868/LICENSE) 授予的权利不受影响。第三方项目与固件保留各自许可，按需下载到被忽略的 `local/` 目录。
