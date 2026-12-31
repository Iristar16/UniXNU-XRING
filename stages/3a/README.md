# 3A · IIG 宿主生成器

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

依据 [UniXNU 清单](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L308-L317)构建 [Nyktis 移植版](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/README)。在独立用户目录核实完整 Git 树和补丁摘要，复制后应用补丁。实测版本字符串 `DriverKit-440`，链接依赖 `libclang-18.so.18`。版本字符串不能证明与 Apple 原版等价。

按 `/potato-verify` 检查[合成接口](probe.py)。默认解析目标满足 Apple 与 AArch64 宏检查。正常输入退出 0，头文件包含 `Sum`，解析日志记录整数返回类型和 2 个整数参数。实现文件已生成，但没有 `Sum`。不能据此认定方法实现已生成。将第二个参数类型改为 `AbsentType` 后退出 1，诊断指向未知类型。

在 Ubuntu 24.04 普通用户目录使用 Clang、LLVM 和 libclang 18.1.3、GNU patch 2.7.6、Python 3.12。将[记录](checks.json)中的固定源码解包为 `source`，将固定 UniXNU 版本的 `scripts/linux/iig-port-darwin-target.patch` 保存为 `upstream.patch`。变量指向本阶段目录。运行[构建脚本](build.sh)和检查。

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" work/iig
```

没有编译或运行生成代码，没有连接设备或系统服务。完整工具链仍未验收。上游保留 [MIT 许可](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/LICENSE)和[第三方声明](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/NOTICE)，仅发布[项目许可](../../LICENSE)下的原创脚本及摘要。
