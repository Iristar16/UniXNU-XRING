# 2H · ARM64 内核页配置

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**保留 16 KiB 作为优先验证候选，保留 4 KiB 对照。** [2G](../evidence/geometry.json) 中 Q81A 和 Q18 的固定保留区边界同时满足两档对齐。两板均缺实际构建和运行证据。本轮只核对开源配置与预处理分支，未构建内核、启动 macOS 或接触真机。

[选择器](pages.py) · [测试](test_pages.py) · [预处理核对](probe.py) · [版本与摘要](sources.json) · [矩阵](matrix.json) · [验收记录](checks.json)

## 先确定所问的页

`/potato-reframe` 将问题拆成三个可观察量。构建选择看 C 与汇编的 `ARM_PGSHIFT`，内核 VM 看 `PAGE_SHIFT` 和 `PAGE_SHIFT_CONST`，设备能力看目标执行环境对转换粒度的支持。此次可复现的问题是，固定版本和补丁条件后，哪些硬件粒度与内核报告页相符？沿用 2G 的独立保护条件，借用构建系统的选项追踪和 ABI 审查中的消费者对照。UEFI 每页计数 4096 字节，GPU 的 4 KiB SMMU 页和用户映射对齐均不能替代 CPU 页选择。

## 四种组合

单位为 KiB。每行假设固定的内核硬件粒度，要求一个 VM 页可独立保护。真表示满足该列的局部规则，假表示与规则矛盾，未知表示缺证，JSON 分别用 `true`、`false`、`null`。表头的内存指启动参数 `memSize`。基线列只代入 Apple 的报告规则，不假设原版 Apple 内核包含 BCM2837 目标。原生列假定所选 UniXNU 补丁在非 Apple 分支生效。

| 硬件 / VM | 每 VM 页单元数 | 基线 1 GiB | 基线 1 GiB + 1 字节 | 基线内存未知 | 原生 | O3 可用性 |
| --- | ---: | --- | --- | --- | --- | --- |
| 4 / 4 | 1 | 真 | 假 | 未知 | 真 | 未知 |
| 4 / 16 | 4 | 假 | 真 | 未知 | 假 | 未知 |
| 16 / 4 | 无 | 假 | 假 | 假 | 假 | 假 |
| 16 / 16 | 1 | 真 | 真 | 真 | 真 | 未知 |

4 / 16 在几何上可行，原生 4 KiB 补丁改变了基线的报告规则。16 / 4 的否定只限单一内核粒度的独立保护，不能外推到使用独立页表的进程。两个板的 O3 列相同。即使为真也不担保链接、启动、用户空间兼容或内存所有权。

## 从配置到消费者

1. [macOS 配置](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L18) 选择 `macos-27.3-26C5035r`、arm64e、Darwin 25.5.0 和 XNU 12377.121.6。此处追踪该开源组合，不推断零售内核。[版本传递](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L57-L70) 把版本与目标送到脚本。[构建参数](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L857-L865) 组合了 ARM64、DEVELOPMENT、BCM2837、默认 iphoneos SDK 与 [macosx 目标宏](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L22-L25)。BCM2837 在此充当通用构建目标。
2. [示例包装器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/scripts/package.sh#L155-L165) 默认 16 KiB。[显式请求 4 KiB](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/scripts/package.sh#L213-L235) 在需替换配置时可能因缺文件而中止。[示例板](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/board.toml#L118-L126) 中的 macOS 选择仍是注释。[架构层](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/profile.toml#L1-L10) 初值 4096，[示例板层](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/board.toml#L12-L15) 为 16384。[合并顺序](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L62-L84) 是架构、SoC、OS、板、匹配的覆盖项。[数组整体替换](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L9-L16)，要核对最终补丁列表。
3. [配置生成](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/cli.py#L118-L141) 先拼片段再附 defconfig。[解析器](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/config.py#L91-L143) 对同名项取最后一次，`CONFIG_XNU_ARM64_16K_PAGES` 的 [y](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/configs/example_defconfig#L3-L5) 与 [n](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/examples/device/configs/example_4k_defconfig#L1-L3) 分别选 16384 和 4096。显式取消等同 n。缺项才看合并后的 `arch.page_size`，再缺则用 4096。[缺整个 .config](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/config.py#L231-L236) 会中止构建。模型只接收规范布尔项和整数页值，主动拒绝数字开关和带引号的字符串。上游解析器接受更多类型，例如字符串 `"0"` 在 Python 条件中为真，传给 shell 却可成为 0。
4. [环境转换](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L17-L29) 把布尔项转为 `XNU_ARM64_16K_PAGES` 的 1 或 0，[构建入口](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L268-L299) 更新环境并跟踪模式变化。[脚本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L271-L304) 只接受 0 或 1，后者追加 `-DXNU_ARM64_16K_PAGES=1`。假设没有额外注入或旧对象。[CFLAGS_EXTRA](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/makedefs/MakeInc.def#L819-L828) 进入 C 选项，[汇编选项](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/makedefs/MakeInc.def#L854-L885) 依赖[补丁的精确过滤](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/arm64-bcm2837-16k-option.patch#L19-L46)。
5. [补丁解析](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/patches.py#L16-L32) 依赖最终列表。[架构序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/patches/xnu/series#L1-L77) 的第 1、54、77 行选择通用板、原生 ABI 和可选 16 KiB 补丁。[机器标记](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch#L143-L156) 经[新增板头入口](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch#L224-L240) 引入配置，[原始入口](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/pexpert/arm64/board_config.h#L304-L319) 未含该板。开启时定义 `__ARM_16K_PG__` 和 `ARM_PARAMETERIZED_PMAP`，另有[入口与 pmap 配套修改](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/arm64-bcm2837-16k-option.patch#L48-L110)。仅定义一个宏不足以复现整个构建。
6. [硬件移位](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/proc_reg.h#L1845-L1851) 按宏是否存在选 14 或 12，[TG0](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/proc_reg.h#L944-L956) 和 [TG1](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/proc_reg.h#L981-L993) 则测宏的值。故 `__ARM_16K_PG__=0` 会选移位 14 和两个 4 KiB 粒度。关闭路径应缺省该内部宏。此处只检查常量，未读写寄存器。
7. [内核 VM](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/mach/arm/vm_param.h#L55-L106) 在 `KERNEL_PRIVATE` 且 16 KiB 时直接用硬件移位，否则依赖报告变量。[Apple 初始赋值](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L424-L444) 仅在严格大于 1 GiB 时选最大移位 14，否则取硬件移位。[原生 ABI 补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/native-4k-user-abi.patch#L9-L82) 在未定义 `APPLE_ARM64_ARCH_FAMILY` 且 16 KiB 宏为假时，固定报告硬件移位，同时修改进程映射和 commpage。不能代入 QEMU 容量或静态 DTB 总量。
8. [混合页检查](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/proc_reg.h#L379-L415) 中 `__ARM_MIXED_PAGE_SIZE__` 需要参数化 pmap，并与 `__ARM_KERNEL_PROTECT__` 互斥。参数化仅允许按映射描述页表，也不会自动开启混合页。通过这两个条件仍缺其他内核层和用户 ABI 证据。[OS 补丁序列](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu/series#L29-L29) 中的[对齐反例](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/macos-droidvm-k27-parity.patch#L215-L250) 在部分非固定 mmap 路径给 4 KiB 内核使用 `0x3fff` 掩码。16 KiB 对齐的地址不能证明页大小。

## 复现与失败边界

Windows x64、CPython 3.11.9。在仓库根目录离线执行。前两条只用标准库，后两条是既有回归。

```sh
python -B stages/2h/pages.py
python -B stages/2h/test_pages.py -v
python -B -m unittest
python -B stages/review.py
```

可选的独立预处理需要 Zig 0.14.1 和 [清单](sources.json) 两个提交中列出的文本，按仓库相对路径放入各自目录。无需下载固件或运行上游构建脚本。将下方参数换成本地可信工具和两个源码目录。预处理器只处理已校验片段，临时文本和缓存留在本地。

```sh
python -B stages/2h/probe.py ZIG_EXECUTABLE UNIXNU_SOURCE XNU_SOURCE
```

`/potato-verify` 对照 [2G](../evidence/geometry.json)、独立预期值和实际预处理结果。12 项新增和 37 项原有测试通过。按 LF 校验 24 份输入，抽取两个示例配置和精确的编译标记。用 `zig cc -E -P` 模拟 C 与汇编宏环境，仅读选定条件片段，没有运行 Make、应用完整补丁集或编译目标代码。8 次预处理中 6 次退出 0，2 次因上述混合页条件分别退出 1。定义零的反例被预处理器接受，但一致性检查拒绝该组合。

首次用标准输入做工具探测时退出 1，改用临时文件成功，根因未定。初版解析器遗漏有缩进的赋值行，退出 1。检查原输出后去掉行首空白，并核对所有赋值。未公开原始输出或上游文件。

**下一项离线工作**　核对具体板级配置合并后的补丁次序、完整 C 和汇编参数及各消费者的页假设，优先查找遗漏的 16 KiB 常量。尚缺 O3 每类核心的 [TGran16 等粒度能力](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/arm64e.md#L29-L33)、目标异常级可见的特性、真实内存图、保留区落点与归属。任何真机只读核实均需所有者另行明确授权。
