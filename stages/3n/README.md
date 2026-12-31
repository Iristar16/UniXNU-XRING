# 3N · 官方发行版来源一致性核验

**20/20 离线元数据检查通过。** 3M 找到的 AvailabilityVersions 157.2 与公共 XNU 12377.121.6 确实共同出现在 Apple macOS 26.5 的公开发行版清单中。这是同一发行版的源码来源证据，不是兼容性、安装或实际构建证据。

## 公开发行版清单

- [macOS 26.5](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed)：XNU ac9718f、AvailabilityVersions 149b177、Libc 4e34d05。
- [macOS 26.4](https://github.com/apple-oss-distributions/distribution-macOS/tree/9c3c91eadd7417bc51c2d6c7bdaf8ce7dd902101)：XNU 5c306be、AvailabilityVersions 149b177、Libc 71bbe35。
- [macOS 26.3](https://github.com/apple-oss-distributions/distribution-macOS/tree/2bd8ce075077e903664f8e54ab9321c4a5157053)：使用不同的 AvailabilityVersions 提交，因此不能把全部 26.x 当作同一版本。

在官方 26.x 分支查阅的七条发行提交（26.0 有两条），每条均记录了五个相关项目的 Git 子模块固定提交。两个独立的源码发布标签也都解引用到 26.5 清单的相应提交。

## 为什么需要这项检查

3L 的 Libc 实验基于 26.4 源码，而 3M 使用 26.5 的 XNU。两份 Libc 提交不同；进一步核查 26.5 的三个平台配置、原始生成器、内部包装头与许可证六个输入，它们的 Git blob SHA-1 全部与 3L 一致。因此，3L 特定六输入实验与 26.5 的相应输入一致；不能由此泛化整个 Libc 或目标头文件集。

## 保留边界

AvailabilityVersions 的固定公开仓库根列表没有发现独立 LICENSE 文件，GitHub 仓库许可证字段为空。公开可读不应被推断为无限制的使用与再分发许可。本阶段只读取源代码的公开元数据及文档，没有运行其 CLI、安装、复制进本项目或生成任何目标头。完整许可证及匹配目标依赖尚待证明，不宣称 SDK 完整、系统构建成功或实机启动。

[原始证据](evidence.json) · [离线校验脚本](probe.py) · [检查结果](checks.json)。离线校验仅核对已获取记录的格式、同/异版本关系和证据边界，不替代 GitHub 来源或目标编译验收。
