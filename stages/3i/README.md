# 3I · libtapi 与现有 ld64

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

[3H](../3h/README.md) 的移植版 1600.0.11.8 归档通过 gzip，Git 索引根树匹配固定提交，已跟踪源码无差异。Ninja 完成 781/781，生成 `libtapi.so.17` 和符号链接。原任务退出 1，原因是后验编译未找到 `tapi/Version.inc`。见[摘要与退出码](checks.json)。

按 potato-no-patch 对照 [CMake](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/CMakeLists.txt#L62-L65) 和 Ninja 生成规则，把探针包含目录由 `build/tools/tapi/include` 改为 `build/tools/clang/tools/tapi/include`。原 API 样例退出 0。库报告 1600.0.11，API 2.3.0。未复制头、重编库或安装工具。

在隔离 Linux 环境从本目录运行[探针](probe.py) `nice -n 15 python3 -B probe.py "$JOB" "$CC" "$LD"`。传入含 source/apple-libtapi-提交号和 build 的归档任务目录、[2U](../2u/README.md) 的专用 Clang、[2X](../2x/README.md) 的原 ld64。需要 Python 3.12 和宿主 Clang++ 18。摘要绑定当前构建。

按 potato-verify 复用算术 TBD，调用[库接口](https://github.com/tpoechtrager/apple-libtapi/blob/2a5705470a92691520fa2ff589482ea6c4039740/src/tapi/include/tapi/LinkerInterfaceFile.h#L143-L145)并严格匹配 CPU 子类型。正常样例退出 0。库拒绝损坏 YAML 和缺少 arm64 的样例，读程序均退出 2。探针对错误库名返回 3，对符号缺失及仅其他架构导出均返回 4。

[ld64 接口路径](https://github.com/tpoechtrager/cctools-port/blob/627072c3720a03efd0ce061161c10b0ca09b8fc7/cctools/ld64/src/ld/parsers/textstub_dylib_file.cpp#L103-L136)要求 API 至少 1.6。现有 956.6 配置记录为 `cctools_cv_tapi_support=no`。同一有效桩被当作不支持的格式忽略，`_toy_add` 未解析，链接退出 1。总探针退出 0 表示负例吻合。未执行目标代码，未证明动态链接成功。下一项可独立验证的是启用 TAPI 的隔离链接器副本是否识别该桩。合法 libSystem 输入仍缺失。
