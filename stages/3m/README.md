# 3M · 公开头文件的生成规则与来源核验

## 结论

3L 找到的 Libc 内部包装头不能替代公共头。3M 在固定公开 XNU 源码中确认两个未直接提交的头其实是构建时生成文件。独立 POSIX 生成器实验 **33/33** 通过；未验证完整目标头集合或 SDK。

| 输入 | 固定来源 |
|---|---|
| 公共 cdefs、生成规则与两个生成器 | [XNU ac9718f](https://github.com/apple-oss-distributions/xnu/tree/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/bsd/sys) |
| 指针属性头 | [XNU ptrcheck.h](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/EXTERNAL_HEADERS/ptrcheck.h) |
| availability 工具与版本描述 | [AvailabilityVersions 149b177](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/149b1777f3e8c2133042d8e188f72e3adf6a7110) |
| 同名平台条件头反例 | [CF dc54c6b](https://github.com/apple-oss-distributions/CF/blob/dc54c6bb1c1e5e0b9486c1d26dd5bef110b20bf3/TargetConditionals.h) |

## 证据

- XNU 公共 cdefs 的两个无条件传递头由 Makefile 声明生成，而非普通源码文件；另一个 ptrcheck.h 是条件性依赖，缺失且启用边界安全时会报错。固定公开 EXTERNAL_HEADERS 中存在该头，但没有验证目标编译器兼容性。
- 原始 POSIX 生成脚本（APSL 2.0）在隔离目录运行两次，得到字节一致的 2905 字节文件。七个阈值各测试低于、等于、Darwin 模式和未设置，共 28 个独立宏条件，另有生成、重复、直接包含拒绝、参数缺失拒绝、符号生成缺失依赖拒绝，共 33 项。
- 符号别名生成器有额外真实依赖。缺少它的空目录反例返回非零且没有输出。公开 AvailabilityVersions CMake 构建定义确实提供同名工具的生成/安装规则；没有执行安装，也没有证明其版本与该 XNU 兼容。
- CF 的同名公开 TargetConditionals.h 明确仅用于其 Linux 构建。文件名相同不证明它适用于 Darwin；不能替代真实目标头。

[独立探针](probe.py) · [机器可读结果](checks.json)。9 个输入的 Git blob SHA-1 全部核验；两次运行结果逐字节一致。只用宿主 GCC 的明确宏测试，没有组装 SDK、安装生成头、执行目标代码或产生系统构建产物。完整兼容目标头、真实系统库、设备及启动能力仍未验证；未重新分发上游源码和生成文件。
