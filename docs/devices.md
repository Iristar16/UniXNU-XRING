# 设备证据与硬件验证

**简体中文** · [English](devices.en.md) · [项目首页](../README.md)

## 本项目已验证的硬件行为

**真机样本 0 台，已验证行为 0 项。** 尚未接入平板。对 yingtian 的 Bootloader 状态、临时启动、CPU 异常级别、PAC、内存、定时器、UFS、显示、触摸、USB、GPU、网络和电源均没有现场结论。未验证与测试失败分别记录。

第二阶段 A 的 [5 份串口记录](../research/uefi-serial.txt) 来自 QEMU virt。EL1、62.5 MHz 和虚拟显示输出仅属于模拟器。Q81A、O81A、O80 是回放输入，均未接入实物。

## 按设备核对

| 项目 | yingtian · Q81A | violin · O81A | jinghu · O80 |
| --- | --- | --- | --- |
| 来源 | 小米 OTA 和 MiCode 的 Q81A 文件 | [UniXNU-violin DTS](https://github.com/liang1228/UniXNU-violin/blob/a098e1f93b9424e20e7449a4d91c9d0248af3c5b/dts/violin.dts) | [UniXNU-jinghu DTS](https://github.com/yanghoalin/UniXNU-jinghu/blob/9ad85e91d70cf313d1ff80b072868c838b166bec/dts/jinghu.dts) |
| 本地验证 | E02–E06，原厂树合并、回编 | E05–E06，DTS 编译、入口对照 | E05，DTS 编译 |
| 静态内存描述 | 三段，合计 8 GiB | 11.75 GiB 暴露窗口 | 3.5 GiB 主机分析窗口 |
| GICD | `0xDDC00000` | `0xEBC00000` | `0xEBC00000` |
| GPU 中断描述 | IRQAW | JOB、MMU、GPU | JOB、MMU、GPU |
| 上游报告 | 未找到对应原生 macOS 真机记录 | [作者报告](https://github.com/liang1228/UniXNU-violin/blob/a098e1f93b9424e20e7449a4d91c9d0248af3c5b/README.md#L25-L56) iPadOS 启动、显示和触摸，macOS 尚待真机验证 | [上游记录](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/devices/jinghu.md#L1-L9) 仅主机验证 |

两款 O1 设备使用相同的 SoC 描述。它们的共同数值并非两次独立的硬件测量。原厂树和移植树的内存用途也不同，不能拿这些数字比较整机容量。[原始对照数据](../research/comparison.json) 保留了各自的节点和地址。

## 知识图谱

[graph.json](../research/graph.json) 使用 UTF-8 JSON。节点 `id` 在文件内唯一，`kind` 区分设备、芯片、样本、框架、观察、报告、假设和目标。边按 `[起点 ID, 关系, 终点 ID, 证据类型]` 排列。类型含义如下。

| 值 | 证据含义 |
| --- | --- |
| `firmware_static` | 本地检查固定固件内容 |
| `source_static` | 固定提交中的代码或说明 |
| `host_build` | 本项目在主机执行的编译或数值对照 |
| `qemu` | QEMU 在模拟 ARM64 环境中的运行结果，含显式标记的样本回放 |
| `upstream_report` | 上游作者报告，本项目未独立复测 |
| `plan` | 目标或待验证条件，不能作成功证明 |

`observation` 节点用相对文件名和 JSON Pointer 指向数据，`value` 供回归测试逐项核对。`source` 是 [sources.json](../research/sources.json) 的键。假设 H1–H6 与[可行性报告](feasibility.md) 一致。可以直接查询被否定的假设。

```python
import json
from pathlib import Path

graph = json.loads(Path("research/graph.json").read_bytes())
for evidence, relation, hypothesis, level in graph["edges"]:
    if relation == "contradicts":
        print(hypothesis, evidence, level)
```

## 证据提交模板

每次实验一份记录。用随机样本编号区分设备，避免使用序列号、IMEI、账号、MAC 地址和本机目录。仅提供最小脱敏片段。硬件结果应带上实测机型、系统版本、操作前后状态、可重复步骤和可核查的观察，不能用另一机型的结果代填。

```json
{
  "experiment_id": "TEMPLATE",
  "date": null,
  "device": "yingtian",
  "sample_id": null,
  "ram_gib": null,
  "stock_build": null,
  "source_revision": null,
  "bootloader_state": "unknown",
  "hypothesis": null,
  "method": [],
  "expected": null,
  "observed": null,
  "redacted_evidence": [],
  "repeat_count": 0,
  "result": "not_run",
  "return_to_stock": "unknown",
  "limitations": []
}
```
