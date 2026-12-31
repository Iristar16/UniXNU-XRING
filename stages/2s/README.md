# 2S · LLVM 归档换行与 Git 根树

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[2R](../2r/README.md) 解包后已还原归档元数据，仍未通过 [LLVM 固定提交](https://github.com/llvm/llvm-project/commit/58c46bae21181fb4240cf964461bea738d96d50e) 的根树检查。沿用 [2Q 校验器](../2q/tree_check.py)，按 `/potato-no-patch` 和 `systematic-debugging` 追到首处字节差异。

- [小型对照](fixture.py)的 4 个状态均与 Git 2.43.0 的 `git write-tree` 一致，覆盖前缀排序、执行位、链接目标和文件内容。
- [单次遍历](trace_tree.py)记录了 16836 个目录。根树为 `3d4d4c2`。[官方根清单](https://api.github.com/repos/llvm/llvm-project/git/trees/90f22889f593fcc84ad57017d2bd2ea80b64441b)的 41 个条目中，仅 `lld` 和 `llvm` 不同。沿差异路径核对 13 份子树清单，发现 [6 个文件](blobs.json)的模式均为 `100644`，内容标识不同。数组顺序为归档、Git。途中一次 `git hash-object` 辅助调用收到 `SIGSEGV`，原因未知。随后直接用清单重建 Git 树对象，逐级与父目录标识比对，无须再次遍历本地源码。
- 在临时 Git 元数据目录下以解包目录为工作树，`git check-attr` 对 6 个路径均报告 `eol=crlf`。仅转换 39 个 CRLF 为 LF 即得到全部预期标识。工作树行尾与仓库存储的字节可不同。此结论只覆盖固定样本。

## 离线复现

在 Linux 普通用户的独立目录准备 Python 3.12、Git 和 GNU tar。将 `S` 设为本阶段脚本目录。使用已有 [2R 输入](../2r/probe.json)、[2Q 元数据原件](../2q/README.md)、还原过元数据的原失败目录 `source` 和官方非递归根清单 `root.json`。请使用全新输出路径。逐条运行，第三条应退出 1。

```sh
python3 -B "$S/fixture.py"
python3 -B "$S/test_restore.py" -v
python3 -B "$S/trace_tree.py" source root.json dirs.json
python3 -B "$S/restore.py" llvm.tar.gz archival.source canonical
```

[修正脚本](restore.py)只在新目录解包指定摘要的归档，复用原有元数据还原步骤。6 份输入和输出标识须全部吻合后才写入换行修正，并按原标准检查完整根树。[4 项测试](test_restore.py)在空实现时全部失败，修正后全部通过，覆盖名单外文件、输入变动、错误目标和链接。回滚只需弃用新目录，原件不变。

**验收通过**　[结果](checks.json)记录新根树 `90f2288`，与固定提交完全一致。仅核实源码身份。下一步在独立副本上复核补丁并准备 CMake 配置，避免直接重用会重新解包的 `prepare.py` 入口。本轮未应用补丁、配置、编译或操作设备。原创内容沿用[项目许可](../../LICENSE)，上游许可不变。
