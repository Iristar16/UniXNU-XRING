# 复核路径

**简体中文** · [English](reproduce.en.md) · [项目首页](../README.md)

## 只读公开证据

在仓库根目录用 Python 3.11 运行下列命令。只读本仓库文件，不请求联网。

```sh
python -B stages/review.py
```

[校验清单](records.py)固定七份派生文本的 SHA-256。两个串口摘录只保留实验诊断行和返回菜单标志。2F 数字列依次为原序号、EFI 类型、物理起点、虚拟起点、4 KiB 页数和属性掩码。地址与掩码用十六进制，其余用十进制。2G 从公开的 2F 字段重算统计，另用逐页算法复核。

公开版按照 JSON 数组交接 2F 结果。2F、2G 的来源反例在此模式比较公开摘要，未重新验证原厂输入。2B 到 2E 的原始测试记录只留通过项、关键反例与退出状态。未公开原始主机日志、命令历史、固件构建标识和完整设备树。不要将复核摘要等同于重新获取或执行输入。

## 可选的独立重建

使用新的 Windows x64 副本。以下命令沿用研究时的 Python 3.11、DTC 1.8.1、libfdt、Zig 0.14.1、QEMU 11.2.0 和配套 EDK II。完整重建需要额外磁盘空间。只有标记 `--fetch` 的命令会下载公开材料。请先核对第三方条款。各步只在上一步成功后执行。

1. 按[第一阶段步骤](../docs/reproduce.md)准备平板样本和 O1 对照。将自备的 [Zig](https://ziglang.org/download/) 和 [QEMU](https://www.qemu.org/download/) 放在以下相对位置，保留各自配套库及固件。无需重跑 2A。

```text
local/stage2/zig-x86_64-windows-0.14.1/zig.exe
local/stage2/qemu/qemu-system-aarch64.exe
local/stage2/qemu/share/edk2-aarch64-code.fd
```

2. [准备脚本](prepare.py)只向被忽略的空目录复制指定源码。已存在实验目录时停止。请运行下列 local 副本，避免将派生数据放在源码区。2B 使用平板包中的叠加层作对照。2C 从小米公开 lhasa OTA 另取四段数据，首 1 MiB、157 字节校验属性、dtbo 和 vendor_boot。版本和路径在 [extract.py](2c/extract.py) 中固定。已有相同输入时可去掉 `--fetch`。

```sh
python stages/prepare.py
python local/xring-matrix/check.py
python local/lhasa/extract.py --fetch
python local/lhasa/compare.py
python local/lhasa/wiring.py
python local/o3-2d/verify.py
python -B stages/review.py --inputs
```

最后一条直接读平板、独立手机和替代样本三个合并 DTB，按 SHA-256 检查来源，再比对本地重建的板级差异和公共字段。2D 输出按 LF 固定，二进制摘要不做换行转换。下载分区校验不等于整包签名认证。

3. 可选重建 2E。第一条只生成 virt 参考树，第四条才启动通用虚拟机。虚拟机使用 TCG、2 个 Cortex-A72、512 MiB、GICv3、关闭 ACPI、只读 FAT，未启用网络或设备直通。程序先验证虚拟固件表，然后读取两份嵌入样本。镜像含第三方输入，仅保留在本地。

```sh
python local/o3-2e/layout.py
python local/o3-2e/lab.py
python local/o3-2e/build_efi.py
python local/o3-2e/guest.py
python local/o3-2e/verify.py
```

4. 可选重建 2F。该采集器单独启动通用虚拟机，只记录内存图并返回。固件 SHA-256 固定在 [capture.py](2f/capture.py)。如版本不同需独立评估，不应把另一版本的输出视作相同基线。

```sh
python local/o3-2f/capture.py
```

将命令输出的新目录作为 `python -B stages/review.py --capture` 的路径参数。该选项对新采集做内部一致性检查，包括本地镜像、固件、源码、串口和退出状态。它不替换历史基线，不验证新材料的第三方真实性。内存分配和二进制摘要可能随构建环境变化。请勿提交整个 local 目录。
