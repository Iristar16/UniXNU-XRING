# 2N · 公开板型与内存容量证据

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目主页](../../README.md)

**结果：** 厂商公开源码印证了 Q81A/yingtian 平板板族和 Q18/lhasa 手机板族标记。共享公开源码以及此前两份独立静态 OTA 样本均描述 3 个区域、合计 8 GiB。官方零售产品及参数入口已核验，但无法从当前可访问资料验证其 RAM SKU 选项。这些证据均不能确定某一具体设备的标称容量、板型身份或实际运行时内存映射。

[公开输入固定版本](sources.json) · [聚合检查](capacity.py) · [观测结果](results.json) · [离线测试](test_capacity.py) · [检查记录](checks.json)

## 官方板族证据

- 小米[固定版本公开分支列表](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/f5a2b56a8734c73bbf1b0992445f05997643a923/README.md#L269-L270) 将 Xiaomi 18 Fold 与 Xiaomi Pad 9 Pro Max 列在同一 O3 分支，另列 Xiaomi Pad 9 Pro。共同分支不等于监管型号或 SKU 映射表。
- 在 [固定 MiCode O3 版本](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3) 中，[overlay 布局](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/dtbo.layout#L12-L25) 分别列出手机与平板板族。

| 公开板型 | 厂商板型标记 | 触控板族代号 |
| --- | --- | --- |
| Q81A | [平板](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad.dtsi#L12-L13) | [yingtian](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad_overlay.dtso#L311-L313) |
| Q18 | [手机](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/phone/phone_q18/xring_o3_q18_phone.dtsi#L15-L16) | [lhasa](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/phone/phone_q18/xring_o3_q18_phone_overlay.dtso#L150-L152) |

不同板族角色、厂商名称和触控标记支持此前使用的公开板族关联，但不能认证某一具体设备，也不能确定监管型号与 RAM SKU 的对应表。

## 零售 RAM 规格：尚未解决

[小米官方零售商品页](https://www.mi.com/shop/buy?product_id=25324) 及该页直接链接的[官方参数页](https://www.mi.com/prod/xiaomi-pad-9-pro-max/specs) 均成功响应，确认商品为 Xiaomi Pad 9 Pro Max。可访问 HTML 是动态页面框架，没有 RAM 选项；其前端调用的公开商品详情请求返回 HTTP 406，普通交互网页渲染不可用，未尝试绕过。公开的多价格标志不能证明不同 RAM 容量，存储、外观或其他选项也可影响价格。因此官方不同 RAM SKU 是否存在及其具体值仍**未核验**，不代表不存在，也不从静态样本推断规格。

## 四种不同的容量证据

| 证据 | 能证明什么 | 本阶段状态 |
| --- | --- | --- |
| 物理零售 SKU 标称容量 | 厂商正式列出的 RAM 选项，须按发布单位理解 | 尚未核验 |
| Linux MemTotal | 运行中 Linux 内核扣除自身不可用部分后报告的可用 RAM 总量 | 不是标称容量或地址区域测量 |
| 静态设备树 | 某份源码或归档样本声明的区域 | 公开源码和此前两份样本均为 3 个区域、合计 8 GiB |
| 固件/启动时 RAM 描述 | 某次启动环境实际收到的区域及所有权 | 尚未观察物理 O3 真机 |

Linux [官方 proc 文档](https://github.com/torvalds/linux/blob/v6.18/Documentation/filesystems/proc.rst#L1101-L1103) 区分内核可用 RAM 与物理安装内存；[设备树使用指南](https://github.com/torvalds/linux/blob/v6.18/Documentation/devicetree/usage-model.rst#L183-L214) 描述固件传递运行时配置和内核启动时扫描内存；[Devicetree 规范](https://github.com/devicetree-org/devicetree-specification/blob/v0.4/source/chapter3-devicenodes.rst#L119-L157) 区分地址/大小对，[保留内存章节](https://github.com/devicetree-org/devicetree-specification/blob/v0.4/source/chapter3-devicenodes.rst#L264-L276) 区分固定分配与大小请求。零售标签中的 GB 不能在没有厂商单位说明的情况下直接当作 GiB。

在固定的[官方共享 DTS 内存声明](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_basic.dts#L77-L86) 中，脚本验证 cell 宽度，只聚合 3 组大小字段：8,589,934,592 字节（8 GiB），不转换、重构或输出地址字段。公开 [DDR info 节点](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_ddr_info.dtsi) 不是官方零售 SKU 清单。

[2J 两份独立静态 OTA 观测](../2j/results.json) 的两种公开板型也各自有 3 个区域，总计 8 GiB；[2D 共用描述](../evidence/common.json) 记录 44 个保留节点。这里只验证汇总量一致，实际可用容量与运行时所有权仍未知。保留节点数不能机械从容量中扣减，分配与所有权需要额外证据。

## 合成反例

以下仅为虚构的算术示例，不是小米参数、内核实测或内存映射：

- 一个抽象长度为 8 的区域，与长度分别为 2、3、3 的三个区域，汇总容量相同（8），区域数不同。
- 假设标称容量分别为 8 和 16 GiB，未计入部分分别为 2 和 10 GiB，二者都得到示意可见容量 6 GiB，也可配合同一假设的 8 GiB 静态描述。数字均不是这些产品的观测值。

因此汇总量或运行内核总量均无法唯一确定物理 SKU、区域数、物理地址或运行时所有权，不能由此生成目标内存映射。

## 复现与停止

脚本校验 8 份厂商公开输入文本的 Git blob 与 SHA-256，以及固定到 2M 提交的两份历史项目结果。按 `sources.json` 指定仓库路径、提交和文件名下载固定文本，置入独立输入目录。仅需要 Python 标准库，不下载其他内容，不访问设备。从研究仓库根目录执行：

```sh
python3 -B stages/2n/capacity.py --inputs /path/to/public-inputs \
  > /path/to/public-inputs/results-recheck.json
cmp stages/2n/results.json /path/to/public-inputs/results-recheck.json
python3 -B stages/2n/test_capacity.py -v
```

离线复现不重新请求实时官方商品页；复跑核验固定公开源码和历史样本结果，不验证当前 SKU 销售状态。聚合/合成实验复跑结果逐字节一致，13 项新增离线检查与此前 114 项检查全部通过。

若要解决零售规格问题，下一份有效证据应为可访问的官方渲染参数或其他可归属厂商/监管方的公开记录，将 RAM 选项与零售型号绑定，不能由价格推断。若要确认具体设备板型或研究目标运行时内存描述，需另外获准的已有只读材料，限于相关来源和聚合事实。本容量问题无需新增设备读取、物理地址、固件提取或尝试交接；目标运行时映射及可用 RAM 仍未知。

原创分析、程序与事实摘要沿用[项目许可证](../../LICENSE)。第三方公开输入和文档保留各自许可证，不复制到本仓。
