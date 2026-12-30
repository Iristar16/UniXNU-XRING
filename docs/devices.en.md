# Device evidence and hardware verification

[简体中文](devices.md) · **English** · [Project home](../README.en.md)

## Hardware behavior verified by this project

**Physical devices tested: 0. Behaviors verified: 0.** No tablet has been connected. For yingtian we have no direct findings on bootloader state, temporary boot, CPU exception levels, PAC, memory, timers, UFS, display, touch, USB, GPU, networking or power. We record untested cases separately from failed tests.

The [5 serial logs](../research/uefi-serial.txt) from Stage 2A came from QEMU virt. EL1, 62.5 MHz and virtual display output describe the emulator alone. Q81A, O81A and O80 were replay inputs. No physical unit took part.

## Device comparison

| Item | yingtian · Q81A | violin · O81A | jinghu · O80 |
| --- | --- | --- | --- |
| Source | Xiaomi OTA and MiCode Q81A files | [UniXNU-violin DTS](https://github.com/liang1228/UniXNU-violin/blob/a098e1f93b9424e20e7449a4d91c9d0248af3c5b/dts/violin.dts) | [UniXNU-jinghu DTS](https://github.com/yanghoalin/UniXNU-jinghu/blob/9ad85e91d70cf313d1ff80b072868c838b166bec/dts/jinghu.dts) |
| Local checks | E02–E06, merged and recompiled the stock tree | E05–E06, compiled DTS and compared entry points | E05, compiled DTS |
| Static memory description | Three ranges totaling 8 GiB | 11.75 GiB exposed window | 3.5 GiB host analysis window |
| GICD | `0xDDC00000` | `0xEBC00000` | `0xEBC00000` |
| GPU interrupt description | IRQAW | JOB, MMU, GPU | JOB, MMU, GPU |
| Upstream report | No matching native macOS hardware report found | [Author reports](https://github.com/liang1228/UniXNU-violin/blob/a098e1f93b9424e20e7449a4d91c9d0248af3c5b/README.md#L25-L56) iPadOS boot, display and touch. macOS awaits hardware testing | [Upstream record](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/devices/jinghu.md#L1-L9) covers host checks only |

Both O1 devices use the same SoC description. Matching values therefore do not count as independent hardware measurements. Stock and port-specific trees describe memory for different purposes. Their figures cannot establish relative device capacities. The [original comparison](../research/comparison.json) preserves each tree's nodes and addresses.

## Knowledge graph

[graph.json](../research/graph.json) uses UTF-8 JSON. Each node has a unique `id` within the file. Its `kind` identifies a device, chip, sample, framework, observation, report, hypothesis or goal. Edges use the order `[source ID, relation, target ID, evidence type]`.

| Value | Meaning |
| --- | --- |
| `firmware_static` | Local inspection of pinned firmware contents |
| `source_static` | Code or documentation at a pinned commit |
| `host_build` | Compilation or numerical comparison run here on the host |
| `qemu` | Execution in an emulated ARM64 environment, including explicitly labeled sample replays |
| `upstream_report` | Upstream author's report without independent retesting here |
| `plan` | Goal or unverified prerequisite, insufficient as evidence of success |

Each `observation` points to data with a relative filename and JSON Pointer. Regression tests compare each `value`. The `source` field is a key in [sources.json](../research/sources.json). Hypotheses H1–H6 match the [feasibility report](feasibility.en.md). To query contradicted hypotheses, run the following snippet.

```python
import json
from pathlib import Path

graph = json.loads(Path("research/graph.json").read_bytes())
for evidence, relation, hypothesis, level in graph["edges"]:
    if relation == "contradicts":
        print(hypothesis, evidence, level)
```

## Evidence submission template

Use one record per experiment. Distinguish devices with random sample IDs. Omit serial numbers, IMEI, accounts, MAC addresses and local paths. Supply only the minimum redacted excerpts. Hardware results need the actual model, OS version, state before and after the experiment, repeatable steps and verifiable observations. Never substitute results from another model.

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
