# 2Z · MIG 接口生成

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

按 [UniXNU 构建清单](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L283-L306)使用 [Apple 公开源码](https://github.com/apple-oss-distributions/bootstrap_cmds/tree/c71d2d72f48995baaea76148f61002e5299841de)。Git 标签查询因 TLS 握手中断，改用 GitHub 官方 API 解析 `bootstrap_cmds-138`。完整源码树匹配[固定记录](checks.json)。宿主生成器版本查询返回同一标签。

在独立的 Ubuntu 24.04 x86-64 用户目录，将固定提交解包至 `apple`，将 [2W](../2w/README.md) 的原始 cctools 源目录作为 `tools`。使用 Clang 18.1.3、flex 2.6.4、Bison 3.8.2 和 Python 3.12。变量指向本阶段目录。按顺序运行[构建](build.sh)与[合成检查](probe.py)。

```sh
nice -n 15 ionice -c3 bash "$S/build.sh"
python3 -B "$S/probe.py" host
```

按 `/potato-verify` 核对退出码和文本。首次 Clang 默认 Linux 目标拒绝 `-arch`，驱动退出 1。给原驱动显式传入 `-target arm64-apple-macos13.0` 后，合成加法接口退出 0。检查头文件的名称与参数、用户端和服务端文本中的函数名及消息号 81000。将一个输入类型改为 `missing_t` 后退出 1，诊断包含该名称。

仅生成文本，未编译或执行生成代码，未访问系统服务或验证运行时通信。没有安装全局工具。上游保留 [APSL 2.0](https://github.com/apple-oss-distributions/bootstrap_cmds/blob/c71d2d72f48995baaea76148f61002e5299841de/APPLE_LICENSE) 及各文件的 CMU 等声明。仓库仅发布原创脚本和摘要，沿用[项目许可](../../LICENSE)。
