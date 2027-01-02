# 4M · 多段内存经过 ADT 生成器后还保留了什么

[English](README.en.md) · [阶段索引](../README.md) · [程序](check.py) · [15 项结果](results.json)

**保留板级区间表。** [UniXNU #460](https://github.com/UniXNU/UniXNU/pull/460) 之后，新的生成器可有条件接受 [2D 静态布局](../evidence/common.json)。原始分段位置无法从本实验生成的 ADT 还原。[2I](../2i/README.md) 和 [2J](../2j/README.md) 的单段限制属于原固定版本。此处只更新生成器这一步。

## 对照

主机运行两个版本的原始 Python `generate()`。一个合成 CPU、一个合成外设，内存几何取自 Q81A 和 Q18 共用的静态记录。程序用临时文件生成 FDT，按 Git blob 校验两个来源和输入记录。替代 util.Error 并禁用外部命令。没有解析整份 OTA、编译 XNU、运行 QEMU 或连接设备。

| 输入 | 实际观察 |
| --- | --- |
| 旧版 061e9f2，单节点三段 | 拒绝，要求单段 |
| 新版 c2ed8a2，声明 8 GiB 并预留 8 个排除槽 | 接受，dram-base 为零，dram-size 为 8 GiB，排除表 128 字节全零 |
| 同一布局改成三个节点或倒序 | 解码后移除随机种子，各属性、子节点和值一致 |
| 只把第三段起点从 64 GiB 移至 16 GiB | FDT 不同，解码后的 ADT 除随机种子外仍相同 |
| 把声明值改为 65.5 GiB | 生成器也接受，输出大小随声明改变。仅用于反例，不能当作连续物理 RAM |

三段合计 8 GiB，跨度 65.5 GiB，空洞总计 57.5 GiB。若只按 [0, 8 GiB) 解释，会多计 1.5 GiB 空洞并漏计 1.5 GiB 高段。**总量相符仍可能映射错误。** 测试还覆盖缺容量、缺排除表、容量不足、重叠、零长度、槽数过大、布尔值和地址溢出。

## 下一步的验收条件

1. 在 ADT 之外保留有来源的原始区间和保留区。分别比较每段的覆盖与空洞，不能只比总字节数。
2. [生成器](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/scripts/unixnu/devicetree.py#L397-L450) 预留表项，实际内容要由加载器提供。8 槽只是测试值。没有有效表项和运行时归属证据时，usable_bytes 保持 null。
3. [XNU 的窗口外接纳补丁](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L375-L417) 仍对边界和跨度有限制。[2K](../2k/README.md) 的零基址风险仍须单独验证。本实验没有得出可启动的布局或硬件可用容量。

## 离线复现

分别从可信上游的[旧版](https://github.com/UniXNU/UniXNU/blob/061e9f2b7545d7fbe5771ced7fb11b8daef902b6/scripts/unixnu/devicetree.py)和[新版](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/scripts/unixnu/devicetree.py)保存原始字节到 old.py 和 new.py。校验器会执行匹配版本的 Python 源码。使用 Python 3.11+，在仓库根目录运行下列命令。

```sh
python3 -IB stages/4m/check.py old.py new.py > result-4m.json
cmp result-4m.json stages/4m/results.json
```
