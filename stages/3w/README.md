# 3W · 通用 AArch64 原子指令生成与特性差分

本阶段以 3V 的 acquire/release 条件为动机，使用独立 C11 普通整数原子操作（读、写、加法、交换、比较交换）做代码生成检查。三个编译设置、八个函数的实际指令助记符均已提取；未访问用户设备或硬件寄存器。

| 操作 | ARMv8-A 基线 | ARMv8.1-A + LSE |
|---|---|---|
| relaxed / acquire 读 | ldr / ldar | ldr / ldar |
| relaxed / release 写 | str / stlr | str / stlr |
| relaxed 原子加 | ldxr + stxr | ldadd |
| acquire-release 原子加 | ldaxr + stlxr | ldaddal |
| 顺序一致交换 | ldaxr + stlxr | swpal |
| acquire-release 比较交换 | ldaxr + stlxr | casal |

使用 GCC 14.2.0、AArch64 两种编译配置明确禁用 outline atomics，以观察本实验中的直接指令。x86_64 主机对照则观察到普通 mov、lock xadd、xchg 和 lock cmpxchg 等助记符。它们是本次固定编译配置的实际代码生成结果，非所有编译器或程序的一般结论。

## 实际用户态执行对照

- x86_64 本机、QEMU generic max 的两个 AArch64 版本，以及较低特性的通用 Cortex-A53 模型运行基线版本全部得出独立参考值。
- **LSE 版本在该低特性通用模拟模型上以信号 4（非法指令）终止。** 这是对未经验证就选用更高架构特性的具体反例；没有改变任何设备或系统设置，核心转储在测试子进程中关闭。
- 两次完整机器可读结果一致。有限用户态仿真只证明此二进制及模拟配置的观察结果，不说明实体 XRING 的 CPU 特性或物理内存排序。

[原创原子操作](atomic_ops.c) · [反汇编及运行探针](probe.py) · [机器可读记录](checks.json)。后续可用通用仿真 Linux 用户态的公开进程能力信息验证基线路径与可选加速路径的自动选择，避免不支持的指令。
