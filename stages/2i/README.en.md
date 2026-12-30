# 2I · Module dependencies and board configuration

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Both boards can share static resource checks. Each still needs its own board configuration and UEFI integration.** A 16 KiB candidate and a 4 KiB control for each of Q81A and Q18 give 4 offline plans. Neither board meets the inspected Apple device tree generator's direct memory input condition. We compiled no XNU, ran no boot sequence and accessed no hardware.

[Composition model](plan.py) · [Tests](test_plan.py) · [Source check](upstream.py) · [Version pins](upstream.json) · [Dependency graphs and results](plans.json) · [Verification record](checks.json)

## Responsibilities and reuse

The [UniXNU contribution rules](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/CONTRIBUTING.md#L5-L26) guide ownership. This research repository models logical boundaries only. `research.o3`, `board.yingtian`, `board.lhasa` and the check nodes are synthetic placeholders. We created no upstream-ready board package or SoC repository. The pinned [device list](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml#L7482-L7492) includes [O1 references](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml#L2663-L2673) that cannot substitute for O3 samples. No register settings or board policies were imported from another platform.

| Layer | Available interface or evidence | Implementation or verification still needed |
| --- | --- | --- |
| Generic ARM64 and OS | The [architecture profile](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/arch/arm64e/profile.toml#L1-L11) selects ArmDTPlatform, ArmCpu and XnuPrelink. The [OS profile](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L18) pins arm64e, macos-27.3-26C5035r and XNU 12377.121.6 | Check final sources, patches and ABI. Actual build status is unknown |
| XRING O3 | [2D data](../evidence/common.json) describes 4+4+2 CPUs, PSCI SMC, timer PPIs 13/14/11/10, GICv3, 3 RAM ranges and 44 reservation children | Develop shared descriptions, platform operations and resource conversion independently. Clocks, reset, timer frequency, interrupt routing and memory ownership lack measurements |
| Q81A · yingtian | [2C wiring](../evidence/differences.json) has UFS pin and USB redriver references | Match panel, touch, USB parameters and storage wiring independently |
| Q18 · lhasa | The independent phone package has an extra DSI reference and lacks the two references above | Configure separate display paths, touch and peripheral resources. Missing properties cannot establish missing hardware |
| UEFI | The [generic package](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/UniXNUPkg.dsc#L50-L58) and [board firmware configuration](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/firmware.py#L12-L21) have separate interfaces | Confirm firmware volume, entry, handoff data and return path per board. Firmware files and entry HOBs remain unknown on both |

The model binds the expected board, codename, root model, compatible string, [merged sample digest](../2d/profiles.py) and board resources. It rejects the tablet package's Q18 proxy, swapped boards and O1. Static identity cannot authenticate hardware.

## Versions and interfaces

The [component catalog](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/components.toml#L3-L77) revision and [submodule](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/.gitmodules#L1-L12) gitlink at parent commit `bd69c18` are independent sources. A gitlink records the component commit in the parent tree. The [tool catalog](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/components.toml#L358-L376) and [tool submodule](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/.gitmodules#L52-L54) also differ. The table abbreviates revisions. The version pins list full commits, file objects, declared recipes and outputs. We inspected interfaces at gitlink revisions and compared catalog declarations without assuming equivalent implementations.

| Component | Catalog / gitlink | Evidence and limitations |
| --- | --- | --- |
| ArmDTPlatform | `e8bd8d5d` / `8491e986` | [Platform checks](https://github.com/UniXNU/ArmDTPlatform/blob/8491e9868afb0571385a875a9c1a4cb3f0dadd18/ArmDTPlatform.cpp#L228-L249) require cpus, arm-io, defaults, options and an [NVRAM proxy under chosen](https://github.com/UniXNU/ArmDTPlatform/blob/8491e9868afb0571385a875a9c1a4cb3f0dadd18/ArmDTPlatform.cpp#L164-L175). The stock FDT still needs conversion |
| ArmCpu | `42c850d5` / `3c8744fc` | The [GIC interface](https://github.com/UniXNU/ArmCpu/blob/3c8744fc103254033712706f8c45d31d4e386a72/ArmCpu.cpp#L518-L548) checks arm-io/intc, ranges and stride. The [PSCI entry](https://github.com/UniXNU/ArmCpu/blob/3c8744fc103254033712706f8c45d31d4e386a72/ArmCpu.cpp#L848-L854) reads the method. The static span 0x280000 divided by the accepted stride 0x40000 gives 10 slots. Only the arithmetic agrees |
| XnuPrelink | `dde468a0` / `0ac4483f` | The [prelink tool](https://github.com/UniXNU/XnuPrelink/blob/0ac4483f0ae82dda136c6fb831e43ddeb7924c30/emit_prelink.py#L309-L324) accepts 4096 or 16384 bytes. We retained it as a host tool candidate without running it |
| DarwinBoot | `980cb3c6` / `e27fa7b0` | The [component description](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/README.md#L1-L8) mentions multi-bank handoff. It serves only as a firmware interface reference. The catalog makes no compatibility declaration for this OS |

[Source resolution](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L142-L203) prioritizes explicit local sources before device, SoC, base directories and Git sources. [Catalog fallback](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/components.py#L98-L126) and [populated submodules](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L209-L233) may yield different sources. Record actual provenance separately. Our model accepts only the inspected repository and gitlink pairs. Upstream can select other sources. Empty ABI lists mean unknown here. A future [SoC source](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/feeds.py#L275-L295) needs its own revision pin.

## Configuration and rejection rules

- [Profile resolution](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L62-L83) proceeds through architecture, SoC, OS, board and matching OS override, then removes named keys. [Dictionaries merge recursively and lists replace earlier lists](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/profiles.py#L9-L16). [Patch order](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/patches.py#L14-L33) is separate. Only the existing architecture and OS series are retained. No O3 patches are assumed.
- [Component resolution](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/components.py#L20-L49) visits providers first. All 4 entries above declare no component dependencies. The model adds review edges. `review_dependencies` maps each consumer to prerequisites and `review_order` shows one valid order. [Kernel archive planning](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L125-L177) covers standalone recipes only. Without markers, selection order applies. Explicit `component:` markers must cover required recipes. Only ArmDTPlatform and ArmCpu enter kernel archives. Embedded providers, aliases and arbitrary scripts are outside the model.
- The final boolean option from [2H](../2h/README.en.md) takes precedence over the architecture page size. [Prelink arguments](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/kernel.py#L409-L418) can override the automatic value. The model represents this argument as `page_bytes` and requires agreement with the kernel, rejecting mixtures of 4096 and 16384. This restriction is a research acceptance criterion.
- The [2D parser](../2d/o3.py) confirms one memory node with 3 ranges. The [ADT generator](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L324-L341) requires one node with only 1 range. We check only this necessary condition without running the generator, bridging gaps or choosing a memory window. [CPU and bus export](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L409-L445) also needs a timebase, boot CPU ordering and unique export names. The [RAM disk driver](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L327-L350) reads an entry argument HOB. The EFI configuration table and QEMU replays in [2A](../../docs/uefi.en.md) cannot establish that HOB's presence.

## Offline review

Windows x64 and the Python 3.11.9 standard library. Run from the repository root without a network, firmware or device.

```sh
python -B stages/2i/plan.py
python -B stages/2i/test_plan.py -v
python -B stages/2h/pages.py
python -B stages/2h/test_pages.py
python -B -m unittest
python -B stages/review.py
```

If a local UniXNU Git repository already contains the pinned commit, substitute its directory for `UNIXNU_SOURCE`. This read-only check verifies 18 parent tree paths, 4 gitlinks and 4 catalog records. It neither fetches nor executes upstream code and does not verify local submodule worktrees. Separately, we checked file objects for all 4 gitlink revisions through the public GitHub file interface.

```sh
python -B stages/2i/upstream.py UNIXNU_SOURCE
```

`/potato-reframe` separated profile composition, source provenance and execution prerequisites. `/potato-verify` checked pinned inputs against independent assertions. The first version accepted an empty object as an archive list and integer 1 as a boolean pin reference. We tightened type checks and added `test_strict_types`. All 20 new tests and 49 existing regressions passed. Every command exited 0. Negative cases cover missing dependencies, cycles, output collisions, list replacement, reversed patch order, mixed revisions, wrong boards and fabricated UEFI readiness. A synthetic single range passes only the shape check.

**Next offline check**　Use synthetic data without real addresses to examine constraints among disjoint memory ranges, exclusions and ADT consumers. Consider a fork only if the generic framework requires a change. Any read-only hardware investigation needs separate explicit permission.

[MITNA-1.0](../../LICENSE) covers original contributions here. The upstream [root license](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/LICENSE#L1-L6) is BSD-2-Clause-Patent. Its [contribution rules](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/CONTRIBUTING.md#L101-L103) preserve per-directory terms, including the [firmware package](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/LICENSE#L1-L6) and [RAM disk driver](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/LICENSE#L14-L23). This directory distributes no upstream implementations, firmware or device logs.
