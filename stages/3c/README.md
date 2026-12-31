# 3C · LZFSE 往返与错误处理

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

取 [UniXNU 固定提交](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L32) 指定的 [LZFSE 源码与许可](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/LICENSE)（BSD-3-Clause）。在独立 Linux 用户目录检出[记录](checks.json)中的 source，执行 `git fsck --full` 并将 `git rev-parse HEAD HEAD^{tree}` 与记录比对。使用 GCC 13.3.0 运行 `nice -n 15 make -j2 CC=cc build/bin/lzfse`。未安装或修改上游代码。

从源码根目录将 PROBE 指向[探针](probe.py)，运行 `nice -n 15 python3 -B "$PROBE" build/bin/lzfse`。按 potato-verify 比对原始字节与退出状态。合成文本 65536 → 212、伪随机数据 65536 → 66309 和 1024 → 1036 字节，解压后全部逐字节相等。

初次探针退出 1，错误假设大样本使用原样块，实测为 `bvx2`。根据[小输入回退条件](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/src/lzfse_encode.c#L38-L55)保留大样本并另加 `bvx-` 对照。翻转原样块首个数据位后解码退出 0，结果随之改变。成功退出不能证明内容完整。

文本压缩流去掉末尾 4 字节后，在 64 MiB 地址空间上限下退出 1，报告 `malloc` 且没有输出数据。[缓冲区扩容逻辑](https://github.com/lzfse/lzfse/blob/e634ca58b4821d9f3d560cdc6df5dec02ffc93fd/src/lzfse_main.c#L259-L278)解释了分配失败，未证明明确识别截断。最终探针退出 0。仅限合成数据，宿主包装器、工具链整合及动态链接仍未验收。
