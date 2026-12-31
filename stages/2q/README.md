# 2Q · Clang 源码与补丁往返验证

**简体中文** · [English](README.en.md) · [阶段索引](../README.md) · [项目首页](../../README.md)

**已验证**　Clang 源码子树与官方提交一致。UniXNU 补丁在 7 份原始文件的独立副本上成功应用，新增 2 份文件。逆向恢复后的文件集合和每个字节都与初始副本一致。本检查点不证明完整 LLVM 已配置或新编译器可用。

[固定来源](sources.json) · [子树检查](check_clang.py) · [树标识计算](tree_check.py) · [补丁实验](check_patch.py) · [结果](patch-result.json) · [反例](test_prep.py) · [验收](checks.json)

**本次停止位置**　只尝试下载了 1 次完整 LLVM 归档。下载达到本次设置的 1200 秒上限，收到 255290861 字节后 curl 退出 28。等待任务退出 21，未自动重试。保留的部分文件足以复核上述 Clang 子树，无法据此认证 LLVM 根树。用于正式配置的源码、构建和安装目录均未创建。继续需要与固定提交一致的完整归档，再核对根树和宿主资源。

## 为什么需要两项检查

[2P](../2p/README.md) 发现普通 Clang 缺少专用特性。用 `/potato-sharpen` 把构建前的问题分成两项。编译前端目录是否与指定提交完全一致？补丁能否应用、拒绝重复并恢复原文？先验证这两项，才有理由为完整构建分配资源。

- [LLVM 提交](https://github.com/llvm/llvm-project/commit/58c46bae21181fb4240cf964461bea738d96d50e) `58c46ba` 的根树为 `90f2288`，其中 Clang 子树为 `8c582c8`。两者是不同的核对目标。[归档规则](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/.gitattributes#L1)会展开[一份元数据文件](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/clang/bindings/python/.git_archival.txt)。只在临时副本中还原已核验的原文件，再按 Git 规则计算目录、文件模式、符号链接目标和内容的树标识。Clang 子树实测完整匹配。
- UniXNU `bd69c18` 的[官方补丁](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/llvm-xnu-builtin-type.patch)按 SHA-256 和 Git 对象标识双重核验。7 份输入用独立读取的完整 Git 标识核验。9 份输出均匹配补丁给出的短标识，另记录实测的完整标识供复核。完整输出标识来自本次实验。

| 检查项 | 实测 |
| --- | --- |
| 检查、应用、重复检查、逆向检查、逆向恢复 | Git 依次退出 0、0、1、0、0。重复检查被拒绝符合预期 |
| 故意截断的补丁输入 | 退出 1，在创建源码和构建目录前拒绝 |
| 普通 Clang 18.1.3 | 专用前端特性检查退出 1，未继续编译 |
| 离线测试 | 6 项通过，包括与 Git 自身的对象计算交叉验证 |

## 复现已验证部分

Ubuntu 24.04 LTS，Python 3.12.3，Git 2.43.0，普通用户。将本目录脚本和 JSON 放入独立的 Linux 临时工作区。准备[固定源码包](https://codeload.github.com/llvm/llvm-project/tar.gz/58c46bae21181fb4240cf964461bea738d96d50e) `llvm.tar.gz`、上述未展开的元数据原文 `archival.source` 与补丁原文 `builtin.patch`，保持上游原始字节。将 `CLANG_18` 替换为普通编译器路径。最后一条是预期失败的对照。

```sh
python3 -B check_clang.py llvm.tar.gz archival.source
python3 -B check_patch.py llvm.tar.gz builtin.patch --check
python3 -B test_prep.py -v
python3 -B features.py CLANG_18
```

`/potato-verify` 按实际退出码和文件内容验收。实测时前两条命令只读正在下载的归档中已经完整到达的条目，复现可用完整归档。它们不检查后续归档内容。畸形输入对照在另一个空白用户目录只放入内容为 `incomplete input` 的补丁，用 `python3 -B prepare.py` 调用[配置脚本](prepare.py)，脚本及其依赖保存在工作目录之外。

## 后续门槛

配置脚本只接受用户目录中的新工作区，完整解包并核对根树后才在隔离副本应用补丁，核对结果并检查 CMake 缓存与 Ninja 空跑。参数来自[固定构建函数](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L211-L228)。仅选 AArch64、Clang 和资源头，采用 Release、断言开启和单链接任务。完整配置、构建和[正向特性验证](features.py)在本检查点均未被计入通过。不得用宿主工具可用或子树一致代替这些证据。

拿到完整归档后，以下命令用于复核下一道门槛。在用户主目录内新建独立目录，放入上述输入、脚本和 JSON。准备阶段需要至少 24 GiB 文件系统可用空间，还应独立检查宿主物理磁盘。环境使用 Clang 和 LLVM 18.1.3、CMake 3.28.3、Ninja 1.11.1。只在独立的低优先级用户任务中执行。配置和编译的内存上限分别为 800 MiB 和 2304 MiB。每一步只在前一步成功且宿主资源充足时继续，失败即停。

```sh
python3 -B prepare.py
ninja -C build -j2 install-clang install-clang-resource-headers
python3 -B features.py prefix/bin/clang
```

验收要求 4 项特性查询全部为真，合成 C 样例生成 ARM64 Mach-O 可重定位对象，非法属性因预期诊断被拒绝。对象仅在临时目录检查，既不链接也不运行。

没有执行完整安装器、内核或设备操作。仓库只保留原创脚本、来源引用与非个人摘要。[项目许可](../../LICENSE)适用于原创内容，上游源码和补丁保留各自许可。
