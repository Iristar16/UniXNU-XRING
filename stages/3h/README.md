# 3H · LLVM 文本桩解析

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

在 [2T](../2t/README.md) 的 Linux 构建目录复用 [LLVM TextAPI](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/include/llvm/TextAPI/TextAPIReader.h)，遵循 [Apache 2.0 及 LLVM 例外](https://github.com/llvm/llvm-project/blob/58c46bae21181fb4240cf964461bea738d96d50e/llvm/LICENSE.TXT)。从本目录运行 [探针](probe.py) `nice -n 15 python3 -B probe.py "$JOB"`。参数为含 source 和 build 的目录。需要 Python 3.12、Clang++ 18、zlib 和匹配[摘要](checks.json)的静态归档。仅编译运行临时宿主解析器。

首次链接退出 1，误加了不可用的 `-lzstd`。缓存显示未找到该库，实际 Ninja 链接清单不依赖它。采用实际依赖后探针退出 0，未重建 LLVM。按 potato-verify 区分解析器结果与样例检查。

- 合成 TBD v4 的 `libToySums` 为 arm64 和 x86_64 分别导出不同符号。正确输入返回 0，得到 `arm64 _toy_add`。损坏 YAML 被解析器拒绝，读程序返回 2。

- 其余输入解析成功。自定义验收条件分别拒绝错误库名（3）、仅有 arm64e 和 x86_64 而无精确 arm64（4）、符号缺失（5）及仅在另一架构导出（5）。退出码由探针定义。

[现有配置](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/configure.ac#L534-L550)缺 `tapi/tapi.h` 和已验证的 libtapi。[ld64](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/parsers/textstub_dylib_file.cpp#L103-L125)要求 LinkerInterfaceFile 和至少 1.6 版 API。LLVM 解析通过不能证明链接器兼容。[Apple 构建](https://github.com/apple-oss-distributions/tapi/blob/b824911e1ab708202a6bc1291b9e9941946db371/CMakeLists.txt#L1-L3)拒绝非 Apple 配置。[根许可](https://github.com/apple-oss-distributions/tapi/blob/b824911e1ab708202a6bc1291b9e9941946db371/LICENSE.TXT)为 Illinois/NCSA，各文件声明保留。

[Linux 移植](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/build.sh#L41-L62) 1600.0.11.8 需要独立的 clangBasic、vt_gen 和 libtapi 目标。[API 头](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/include/tapi/APIVersion.h)另标 LLVM 例外。浅取因 TLS 失败退出 128，未收到对象。改用一次官方归档并要求根树匹配。此记录仅验收独立解析，未证明移植库构建或链接器支持。未使用 SDK 或系统库桩。
