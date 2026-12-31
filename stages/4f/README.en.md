# 4F · Ordinary C++ multiple inheritance, virtual calls and runtime dependencies

An independent original arithmetic class hierarchy (not DriverKit, not a system class) is compiled statically under three public Clang 19.1.7 freestanding C++17 targets with -nostdinc, -fno-rtti and -fno-exceptions. No proprietary SDK is used.

| Observation (bytes) | x86_64 Linux | AArch64 Linux | Apple arm64 compiler target |
|---|---:|---:|---:|
| Left size / alignment | 48 / 16 | 48 / 16 | 24 / 8 |
| Right size / alignment | 16 / 8 | 16 / 8 | 16 / 8 |
| Derived size / alignment | 64 / 16 | 64 / 16 | 40 / 8 |
| Absolute this adjustment for Right virtual call | 40 | 40 | 24 |

The actual LLVM IR for the ordinary Derived virtual table includes the corresponding negative offset, and static object symbols contain _ZThn40… versus __ZThn24… for the Apple target. Thus the 3Y basic type differences propagate into ordinary C++ class layout, multiple inheritance adjustment and virtual calls. This synthetic hierarchy cannot substitute any actual DriverKit type or ABI.

All three targets reject ordinary dynamic_cast with RTTI disabled and ordinary throw with exceptions disabled. Separate static objects with the associated feature enabled contain actual undefined __dynamic_cast or __cxa_throw runtime symbols (observed statically only; these controls are never linked or executed). Six rejections and six static dependency observations meet expectations.

The original no-RTTI/no-exceptions ordinary arithmetic class object runs 10,004 synthetic inputs each under native x86_64 and AArch64 Linux QEMU user static/dynamic builds (30,012 executions total). All match the independent modulo-2³² reference; repeated records match. An initial independent C driver indentation warning was fixed with explicit loop braces without disabling the compiler check. Apple remains static only; no SDK, target linking/execution, physical hardware or boot evidence.

[Original hierarchy](classes.cpp) · [Ordinary input driver](driver.c) · [Static and Linux execution probe](probe.py) · [Results](checks.json).
