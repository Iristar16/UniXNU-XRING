# 第一阶段 · 复现设备树实验

**简体中文** · [English](reproduce.en.md) · [项目首页](../README.md)

第二阶段 A 的 EFI 交叉编译和 QEMU 模拟启动另见 [UEFI 实验](uefi.md)。

## 两种检查

**快速检查**只需 Python 3.11 标准库。无需网络、平板、密钥、管理员权限或 Apple 软件。它验证源码中的解析逻辑和已提交的数据，不能代替重新下载固件。

```sh
python -m unittest -v
```

**完整构建**从固定的公开输入生成三款平板的设备树和 JSON 报告。前两条命令访问网络，之后可以离线重跑。请在自己的项目副本根目录执行。构建会覆盖本地生成的同名报告。

```sh
python fetch.py --fetch
python ota.py --fetch
python build.py
python -m unittest -v
git diff --exit-code -- research
```

最后一步用于检查与提交的快照有无差异。若使用不同版本的 dtc，请比较具体字段，工具版本、字符串格式和序列化后的二进制摘要可能改变。

## 已验证环境

| 组件 | 取值 |
| --- | --- |
| 主机 | Windows x86_64，系统版本 10.0.26200 |
| Python | CPython 3.11.9，未安装额外 Python 依赖 |
| 下载与解包 | curl 8.23.0、bsdtar 3.8.9，支持 zstd |
| 设备树 | MSYS2 mingw64 dtc 1.8.1-1、libfdt、libyaml 0.2.5-2 |
| 网络 | raw.githubusercontent.com、repo.msys2.org、cdnorg.d.miui.com 或 bn.d.miui.com |
| 资源 | 小于 100 MB 的有效下载量，建议预留 1 GiB 工作空间和 1 GiB 可用内存。重试会增加流量 |

Windows 工具来自 [MSYS2 软件包目录](https://repo.msys2.org/mingw/mingw64/)，文件名和 SHA-256 固定在 [fetch.py](../fetch.py) 中。脚本仅解出 dtc 与两个依赖库到项目缓存。在其他平台可自备同版本的 `dtc` 和 `fdtoverlay`，并确保 `curl` 可用。该分支尚未在 Linux 或 macOS 上复测。

## 数据来源与完整性

1. [sources.json](../research/sources.json) 记录 GitHub 仓库、提交和各文件 SHA-256。下载器只读取清单中的文本。两款 O1 对照设备都引用同一版本的 `xring-o1.dtsi`。
2. [固件索引](https://xiaomirom.com/en/download/xiaomi-pad-9-pro-max-yingtian-stable-OS4.0.100.3.XBMCNXM/) 给出小米下载地址。[ota.json](../research/ota.json) 保存样本 URL、元数据摘要和分区清单。只对指定版本生效，不支持任意 OTA。脚本按 [AOSP update_metadata.proto](https://android.googlesource.com/platform/system/update_engine/+/refs/heads/main/update_metadata.proto) 读取本样本需要的字段和 REPLACE、REPLACE_BZ、REPLACE_XZ 操作。
3. 只取 ZIP 开头 4 MiB、157 字节属性段和选定分区的压缩区间。检查元数据固定摘要、属性段摘要、184 个操作及六个新分区的 SHA-256。其余 36 个分区仅记录清单。此检查证明所取内容与固定清单相符，未验证完整 ZIP、整个 payload 或厂商签名。
4. `board.py` 从 vendor_boot v4 头定位 DTB，读取 DTBO 表并检查型号及 yingtian 触摸标记。Windows 用 libfdt 内存接口合并，随后用 dtc 反编译。检查 ESP 内的文件路径和 PE 头，不执行其内容。`uefi` 分区只校验镜像摘要。
5. `build.py` 重新校验输入、解包并构建，比较 Q81A 重新编译前后的选定字段，再编译两款 O1 的 DTS。字段提取依赖指定版本 dtc 的标准输出格式，不是通用 DTS 解析器。

## 验收值

| 产物 | 判定值 |
| --- | --- |
| `local/firmware/q81a.dtb` | SHA-256 为 `f5894fa7ebdbe5e6974165e42caa1ebfa0460e43ce169094a1fa0fb0fbe6f562` |
| `local/firmware/q81a-rebuilt.dtb` | 比较 CPU、内存、保留区、GIC、UFS、USB、显示、GPU 和触摸等选定字段 |
| `local/firmware/violin.dtb` 和 `jinghu.dtb` | 均可编译，保留两种不同内存窗口 |
| `research/comparison.json` | `overlap_on_static_q81a` 仅含 `rsv_mem_memdump_reserve`，真机列表为空 |
| 回归测试 | 10 项通过 |

若下载站拒绝范围请求或文件校验失败，应停止使用相应缓存，保留错误信息。请使用新的工作目录重试，避免覆盖个人数据。不要改用别的机型、跳过校验或用任意数据填补空缺。第一阶段产物仅作主机分析。
