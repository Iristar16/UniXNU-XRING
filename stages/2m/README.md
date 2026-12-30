# 2M · 使用原始配置生成器实测

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目主页](../../README.md)

**结果：** 在 Linux 主机上，固定版本的原始 XNU `doconf` 实际生成了公开通用 BCM2837 ARM64/iPhoneOS DEVELOPMENT 文本配置。四个选项符合 [2L 的预测](../2l/README.md)，但这**不是** XRING O3 目标构建配置、真实编译器宏列表或最终链接文件清单。

[输入固定版本](sources.json) · [实验脚本](probe.py) · [观测结果](results.json) · [离线测试](test_probe.py) · [检查记录](checks.json)

## 问题与证据

2L 根据公开文本推导了文件选择条件。本阶段调用真实的配置文本入口，不构造虚假输出、不执行内核构建。

- [固定的 UniXNU 基线脚本](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L857-L861) 选择 ARM64、BCM2837 与 DEVELOPMENT；[其 Linux 分支](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L71-L75) 使用 iPhoneOS。Apple XNU 的[配置规则](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/Makefile#L10-L26) 调用 `doconf`。
- 实验调用[原始 doconf 脚本](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/SETUP/config/doconf)，明确省略 `-c`，因此不会执行后续 config 程序。在新临时目录仅应用[固定机器补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch) 中新增通用 MASTER 的一个文件，不修改任何其他补丁和内核文件。
- 执行前逐项验证输入 SHA-256 与 Git blob 身份。真实生成配置含两条绝对路径指令，规范化摘要剔除这两行并统一空白，只保留计数、摘要、四个选项布尔值和四条局部文件条件投影。不将原始生成配置提交到仓库。
- Ubuntu 官方 C shell 小包经 SHA-256 验证后仅解包到临时目录，不安装系统 C shell、不使用特权执行。

| 用例 | 不同选项数 | 规范化指令数 | 结果 |
| --- | ---: | ---: | --- |
| 公开 DEVELOPMENT | 166 | 186 | 生成器退出 0 |
| 重复 DEVELOPMENT | 166 | 186 | 规范化摘要完全一致 |
| 公开 RELEASE（对比） | 138 | 150 | 摘要不同，四个跟踪选项相同 |
| 合成平台专用 MASTER | 167 | 187 | 确实选中更高优先级文件，恰增加一个无害标记 |
| 缺机器文件和回退文件的最小夹具 | — | — | 退出 1，未生成配置 |

DEVELOPMENT 基线实际发出四个选项：`CONFIG_PMAP_PPL=true`、`NOS_ARM_ASM=true`、`NOS_ARM_PMAP=true`、`CONFIG_SPTM=false`。根据[固定 files.arm64](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/files.arm64) 中对应的可选正条件，普通 init 和 pmap 文件投影为选中，两个 SPTM 文件投影为排除。这是基于真实生成选项的有限投影，不是 XNU 完整 config 程序或最终编译数据库的输出。合成标记夹具仅证明选择优先级，不修改任何安全设置，也不进行编译。缺输入用例仅针对刻意省略通用回退文件的最小夹具，不代表整个上游仓库。

## 复现

实测主机：Ubuntu 24.04.5 LTS、WSL2 x86-64、Python 3.12.3、Git 2.43.0、GNU sed 4.9、GNU awk 5.2.1、unifdef 与 dpkg-deb。原始 C shell 包为 Ubuntu noble/universe 的 `csh=20230828-1`（244,082 字节）。不下载固件、SDK、操作系统镜像或可启动载荷。根据 `sources.json` 的固定路径和版本取得四个公开源文件；Linux 无法直接访问 GitHub Raw 时，可在网络可用的主机下载相同文件，将只读目录交给实验，不放宽固定哈希校验。

从仓库根目录开始，将名为 `doconf`、`MASTER`、`machine.patch`、`files.arm64` 的四份固定输入放进独立输入目录后：

```sh
cd /path/to/your/independent/input-directory
apt-get download csh=20230828-1
cd /path/to/UniXNU-XRING
python3 -B stages/2m/probe.py --inputs /path/to/your/independent/input-directory \
  --csh-package /path/to/your/independent/input-directory/csh_20230828-1_amd64.deb \
  > /path/to/your/independent/input-directory/results-recheck.json
cmp stages/2m/results.json /path/to/your/independent/input-directory/results-recheck.json
python3 -B stages/2m/test_probe.py -v
```

签名 Ubuntu 包索引已无法提供这个精确版本的 C shell 包时，停止该复现，不用未经验证的二进制替代。脚本自行创建并清理临时实验目录。完整实验再次运行，结果文件逐字节一致，14 项离线测试全部通过。

## 停止条件

真实通用配置结果消除了一项静态推导不确定性，但不能证明 O3 的实际构建选择或运行时执行。对于 Q81A 或 Q18，下一份有效材料必须来自已存在且获准只读访问的目标构建记录：公开板型、固定源码版本及实际 defconfig/profile 标识、有效 architecture/platform/machine 设置、生成的文件清单或编译数据库、相关选项/宏布尔值及来源。不得用通用模板或合成夹具代替目标构建产物。[上游 Linux 要求](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/guide/requirements.md#linux) 需要普通 Ubuntu 基础包之外的特殊 patched Clang/Mach-O 工具链；本阶段没有安装或调用。没有生成目标可执行文件、引导文件，没有进行任何真机操作。运行时能否到达检查点仍未知，仅可考虑已有且另行获准的只读记录。

原创分析、代码和事实摘要沿用[项目许可证](../../LICENSE)。第三方输入未复制到仓库，保留各自上游许可证。
