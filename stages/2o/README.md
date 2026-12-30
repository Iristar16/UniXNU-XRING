# 阶段 2O：公开工具链与普通对象格式核验

本阶段仅核验公开工具链的安装前提、通用编译器接口和可重定位对象，不涉及实机、固件、SDK、内核、引导或签名处理。

## 实验结果

Ubuntu 24.04 的普通 Clang 18.1.3 能将同一个原创无依赖函数编译为 ARM64 Mach-O 可重定位对象（536 字节）和 AArch64 ELF 可重定位对象（1064 字节）。独立的 `file` 工具与 Python 对象头分类均一致。没有链接或运行任何对象；临时对象自动删除。`probe.py` 可重新运行，`test_probe.py` 使用合成头测试错误架构、截断及非可重定位文件。

在仓库根目录执行 `python3 -B stages/2o/probe.py` 和 `python3 -B -m unittest discover -s stages/2o -p test_probe.py -v` 可重现测试。

## 官方依赖与未通过的门槛

- 固定 UniXNU `bd69c18a676cbd106c6b0ec2ca0903cbbac884a1` 的 [requirements](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/guide/requirements.md) 和 [installer](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py) 要求特定补丁的 Clang，而非普通系统 Clang。
- LLVM 固定 `58c46bae21181fb4240cf964461bea738d96d50e`，其 [版本文件](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/cmake/Modules/LLVMVersion.cmake) 是 24.0.0git。该版本的 [许可](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/LICENSE.TXT) 为 Apache-2.0 with LLVM Exceptions。
- cctools-port `1030.6.3-ld64-956.6` 解析到 `627072c3720a03efd0ce061161c10b0ca09b8fc7`；[公开说明](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/README.md) 与 [APSL 2.0 许可文件](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/APPLE_LICENSE) 已核查，但不代表所有文件同一许可证。UniXNU 根许可为 BSD-2-Clause-Patent，第三方许可保持独立。
- 现场查询发现系统 `ld64.lld-18` 可用，但缺少 `llvm-config`、`mig`、`iig`、`lipo` 等，不是完整专用工具链。可重定位格式支持不证明项目专用编译器功能或链接行为。
- 查询 UniXNU 官方 Releases 返回空列表，可见九个 CI artifacts 仅为网页和日志；本轮未发现可核验的预构建专用工具链。LLVM 正式 23.1.8 的 Linux X64 发布压缩包约 1.2–2.0 GB、源码约 179 MB，只作为量级对照，并非所需版本，也未下载。

## 安装成本与决策

上游脚本支持自定义 prefix、`UNIXNU_TOOLCHAIN`、`TMPDIR`、`--check`、`--package-manager none` 和并行数，但正常安装仍写系统级 shim，不是纯用户级隔离安装；说明亦提示 LLVM 构建树需数 GB。脚本仅构建 AArch64 Clang 与资源头，实际完整构建峰值尚未验证。其他固定卷的容量不能自动算入现有 WSL 虚拟磁盘的实际可增长空间。应先选择具备明确容量预算和合法隔离权限的工作环境，再做可核验依赖前置检查。当前不安装、不改全局环境，也不宣称专用工具链或目标编译已经就绪。
