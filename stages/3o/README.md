# 3O · 发行版配对的 DriverKit 依赖复核

**10/10 元数据检查通过，目标声明仍不完整。** 3N 识别出 Apple 官方 [macOS 26.5 清单](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed)，本阶段用固定清单而非未配对的源码版本核查 3G/3K 缺项。

- 正确的 [IOKitUser 26.5 源码](https://github.com/apple-oss-distributions/IOKitUser/tree/23a611d9d194b63465f6df2abfdda63d71c87e97) 与 [26.4 源码](https://github.com/apple-oss-distributions/IOKitUser/tree/323ead896d04424f87184d8f6ff0cce811aab106) 都含 334 个 blob，树均未截断，路径集合相同；332 个 blob 不变，另两个变化均为电源管理文件，无预期 DriverKit、OSMetaClass、IORPC 或 iig 文件名。APSL 2.0 许可证 blob 不变。
- 同一 26.5 清单包含 171 个固定子模块，没有名称含 DriverKit 的单独子模块。只证明这份公开清单没有该名称；未证明所有可能来源不存在。
- 固定 [XNU DriverKit Makefile](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/Makefile) 引用目标 SDK 与生成头安装规则。[OSObject.iig](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/OSObject.iig) 在非内核、非 IIG 处理分支需要 DriverKit/OSMetaClass.h。[IORPC.h](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/iokit/DriverKit/IORPC.h) 提供候选声明；[libkern 对应头](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/libkern/libkern/c%2B%2B/OSMetaClass.h) 属于不同上下文，不能凭同名替代。

[证据](evidence.json) · [离线脚本](probe.py) · [检查结果](checks.json)。脚本对公开 GitHub 树元数据独立复核，重复结果字节一致。未编译、拼装 SDK、执行目标代码、访问真实设备或分发上游源代码。

## 当前研究边界

3L–3O 将公开特性生成、POSIX 宏和发行版配对不确定性缩小；剩余阻塞包括合法且兼容的完整目标头集合、真实系统库、AvailabilityVersions 的适用许可及独立工具验证。3G 的生成代码编译失败仍未解决。本阶段不能证明 macOS 已构建或任何板卡启动成功。等待可核验的新输入，而不是重复同一公开树的搜索。
