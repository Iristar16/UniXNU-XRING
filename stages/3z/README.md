# 3Z · 三目标普通函数调用约定静态验证

使用 3Y 同一公开 Clang 19.1.7，独立编译自创普通算术、窄整数及结构参数、变参调用；LLVM IR 与汇编提供实际编译器证据。重连时云端目录为空，按 3Y 公开清单恢复全部七个已认证包并重新验证 3Y 布局记录精确一致。无系统安装、无目标系统 SDK、无目标链接或执行。

| 观察 | x86_64 Linux | AArch64 Linux | arm64 Apple macOS 13 目标 |
|---|---|---|---|
| va_list 大小 / 对齐（字节） | 24 / 8 | 32 / 8 | 8 / 8 |
| 窄整数 LLVM IR 扩展属性 | signext / zeroext | 本样例无属性 | signext / zeroext |
| 3 个 float 的结构参数 | 向量与标量 | 3 元素数组，alignstack(8) | 3 元素数组 |
| 大结构返回 | sret | sret | sret |

同一普通变参调用的实际汇编显示 AArch64 Linux 样例直接调用，Apple arm64 样例则先将两个变参分别写入栈上的 0 与 8 字节位置。前八个整数参数用完寄存器后的两个字节参数，在 Linux 目标使用栈上 0、8 字节位置，在 Apple 目标使用 0、1 字节位置。三目标共九项 va_list 大小断言：三个正确值通过、六个错误假设被拒绝；两次完整结果一致。

官方资料对照：[Arm AAPCS64](https://github.com/ARM-software/abi-aa/blob/47ff1c95a125e34ada367b497684e5b3fd4670a9/aapcs64/aapcs64.rst) 的通用参数传递说明以及 [Apple ARM64 编译约定](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms) 中关于窄整数和变参的特定规则。实际编译结果是对所选普通样例的可重复佐证，不涵盖所有类型、所有优化级别或实际目标系统。

[原创纯 C 样例](calls.c) · [静态探针](probe.py) · [结果](checks.json)。不能将 Linux 的函数签名或栈参数布局无条件拿来替代 Apple ARM64 约定；仍未构建或启动目标系统，没有任何 XRING 实机证据。
