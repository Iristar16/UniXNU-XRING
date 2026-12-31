# 3L · Libc 构建期特性头验证

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

3K 找不到的 `libc-features.h` 并非普通静态源码头。固定 [Libc 源码树](https://github.com/apple-oss-distributions/Libc/tree/71bbe350ab79eef58113991d817ccc6165061a64) 的 [生成脚本](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/xcodescripts/generate_features.pl) 按平台和架构生成此文件。[Libc 内部 cdefs.h](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/include/sys/cdefs.h) 明确不应安装到系统公共头目录，并通过 include_next 查找实际系统头。因此，生成成功不等于目标用户态头闭包已解决。

在独立云端 Linux x86-64 环境使用原样 Perl 脚本、三份公开平台配置，全部六份输入（含许可、内部头和脚本）按 Git blob SHA-1 核验。ARM64 架构专用配置文件查询返回 404，使用上游脚本自身的平台回退。Perl 5.40.1、GCC 14.2.0。

| 配置 | 生成字节数 | 独立重复生成 | 宏检查 |
|---|---:|---|---|
| macosx | 833 | 一致 | 1 正例 + 4 负例 |
| iphoneos | 848 | 一致 | 1 正例 + 4 负例 |
| driverkit | 854 | 一致 | 1 正例 + 4 负例 |

15 组宿主预处理器宏对照符合预期：正确宏通过，错误架构和三项 Darwin 特性不匹配分别被拒绝。另一个不存在平台的生成试验退出 2，未生成头。三份输出字节数和摘要不同，不能混用。初次本地 SHA-1 检查代码的 blob 分隔符写错，修正后六份输入均与官方对象匹配。

**复验：** 按 [固定源树](https://github.com/apple-oss-distributions/Libc/tree/71bbe350ab79eef58113991d817ccc6165061a64) 获取合法复制（保留 [APSL 2.0](https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/APPLE_LICENSE)），运行 `python3 -B probe.py <Libc 源码目录>`，与 [checks.json](checks.json) 比较。脚本仅在独立临时目录运行原生成器；不联网、不安装软件、不执行目标产物。上游脚本及生成头未再分发。

**边界：** 这些是公开源程序的构建期输出，不是 macOS SDK，也不证明 ARM64 目标编译、IIG 实现、libSystem 或 XRING 硬件运行。宏对照来自宿主 GCC 的明确合成输入，而非真实目标编译器 ABI。目标侧真正的 sys/cdefs.h、TargetConditionals.h、兼容的公开头闭包、系统库与 DriverKit 声明仍待核实。未接触真机、未生成设备启动或内核产物。
