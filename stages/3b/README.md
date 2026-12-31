# 3B · IIG 为什么没有生成 Sum

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[3A](../3a/README.md) 的普通虚方法声明能被解析，但没有触发 RPC 代码生成。固定版本的公开移植先按[类元数据](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L1506-L1540)筛选[待生成的类](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L2420-L2431)，再按[方法条件](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L447-L460)选取 [RPC 方法](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L1811-L1822)并[输出包装代码](https://github.com/Nyktis/iig-port/blob/ea6d147d668ca15d490da638012243fcd705f30d/iig.cpp#L4355-L4410)。本例中只改方法注解就能区分这两层条件。

在本目录用原生成器运行 [探针](probe.py) `python3 -B probe.py "$IIG"`。核对[记录](checks.json)时确认 `same_binary True`，脚本仅报告哈希是否一致。有效输入均解析出返回值和两个整数参数，头文件均有声明。

- 无注解，退出 0。实现文件没有 `Sum`，复现原始观察。

- `localonly`，退出 0。头文件有 `Sum_Call`，实现文件仍无 `Sum`。

- `remote`，退出 0。头文件有 `Math_Sum_ID`，实现文件有 `Math_Sum_Msg`、`Math_Sum_Rpl` 和 `Sum_Invoke`。

- 无注解，将右参数改为 `AbsentType`，退出 1，诊断为未知类型。

只验证了接口包装的文本标记。没有生成加法业务逻辑的证据。输出仅存于临时目录，未编译、执行或调用服务，也未验证与 Apple 工具等价。
