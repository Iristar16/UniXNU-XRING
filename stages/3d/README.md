# 3D · Linux 宿主包装器

**简体中文** · [English](README.en.md) · [阶段索引](../README.md)

固定 UniXNU [模板](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L52-L121)在宿主 Clang 前端强制包含前缀头，将[兼容头文件](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L274-L281)排在系统头之后。仅独立的 `-c` 阻止追加链接库。[生成函数](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/linux/setup-toolchain.py#L320-L330)的 ARM 分支未测。

在 x86_64 Linux 使用 [2X](../2x/README.md) 的 cctools 输入。参数依次为上游 setup-toolchain.py、cctools/include 和包含两份归档子目录的构建根目录。运行 [探针](probe.py) `python3 -B probe.py "$RECIPE" "$HEADERS" "$BUILD"`。核对[摘要](checks.json)后只提取常量和 `host_cc` 函数，使用 llvm-config 对应的 Clang 和临时目录，不安装。语言诊断依赖当前头文件和英文环境。

按 potato-verify 核验参数、链接跟踪与 ELF 头。GNU11 含 `copyfile.h` 和 C++17 不含该头的算术样例均编译、链接退出 0。带空格文件名及宏传递正常。驱动选择系统 ld，链接跟踪包含 libmacho、libstuff、uuid 和 bsd。未证明归档成员被使用，未运行产物。

首次严格 C11 编译在 BSD 头中找不到 `mode_t`。随后 C++17 加入 `copyfile.h` 时，前缀头和 errno.h 对 `program_invocation_short_name` 的语言链接声明冲突。保留这两项失败，另测缺失宏和非法选项，均退出 1。未改包装器。最终探针退出 0。

宿主 ELF 结果不覆盖 C++ 标准库、完整工具链整合或 Darwin 动态链接。[2Y](../2y/README.md) 的合法 libSystem 输入缺口和未配置 TAPI 状态仍未解决。
