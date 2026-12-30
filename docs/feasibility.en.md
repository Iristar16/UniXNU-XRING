# Feasibility of porting UniXNU to XRING O3

[简体中文](feasibility.md) · **English** · [Project home](../README.en.md)

2026-12-30 · First stage · Xiaomi Pad 9 Pro Max (yingtian / Q81A)

## Decision

Continue investigating **a recoverable entry path and memory handoff**. Defer flashable images. The first useful hardware result would show a controlled entry, capture hardware handoff information and return normally to the stock OS. XNU boot, macOS user space and graphics acceleration each need independent evidence.

The pinned [UniXNU device list](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/devices.toml) includes two XRING O1 devices. We found no yingtian or XRING O3 entry. The separate [O3-XNU-Build](https://github.com/nolove3000/O3-XNU-Build/blob/dce15319b2a7ec22b5c68d19d5850d23242e5283/README.md) project covers console and kernel linking checks in an AVF virtual environment. Its results cannot establish boot behavior on hardware.

## Sources of evidence

- Recovered [six partitions](../research/ota.json) from a Xiaomi OTA. The `vendor_boot` command line contains `yingtian` and the public version string. Boot configuration includes `xring_o3_asic`. See `post-build` in the manifest for the internal build identifier.
- The base DTB is 275,590 bytes. Only DTBO index 8 contains both `XiaoMi Xring_o3 Q81A PAD` and `xiaomi-touch-yingtian`. Its ID is `0x19040000`. The root model matched after merging with libfdt. Firmware may still modify the tree at boot.
- Xiaomi's [bsp-lhasa-x-oss branch](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3) contains the [Q81A board configuration](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad_overlay.dtso#L309-L348) and [yingtian module list](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xiaomi-modules/xring-configs/6.18/o3_yingtian/modules_list.bzl#L22-L23). We use values from the firmware sample and cross-check them against the public branch. Whether that branch exactly matches the OTA source remains unverified.

## Scope for reuse

The table compares the stock static O3 tree with the [O1 reference configuration](https://github.com/liang1228/UniXNU-xring-o1-common/blob/42939304126d8d211d0a5f234c2f0ec7cd6487be/dts/xring-o1.dtsi). Addresses are hexadecimal. The O1 DTS covers only a subset of resources for the port and disables some nodes. See the [three-device comparison](../research/comparison.json) for detailed values.

| Item | yingtian / O3 | violin / O1 | Engineering assessment |
| --- | --- | --- | --- |
| CPU | 10 nodes, 4+4+2, reg from 0 to 0x900 | 10 nodes, same reg sequence | Study ArmCpu enumeration. Recheck scheduling groups and per-core capabilities |
| PSCI and timer | SMC, PPI 13/14/11/10 | SMC, same PPIs | Compare interfaces. Interrupt flag cells differ. CNTFRQ remains unmeasured |
| GICv3 distributor / redistributor | DDC00000 / DDC80000 | EBC00000 / EBC80000 | Both use stride 40000. Declare mapping bases separately |
| UFS / DWC3 | CC340000 / CC500000 | E1A40000 / E1AC0000 | Driver structure may be informative. Check clocks, PHY, reset and DMA separately |
| GPU | D2000000, single IRQAW | E9F80000, separate JOB, MMU and GPU interrupts | Reject the O1 interrupt model. Confirm GPU revision, firmware and address translation |
| DPU | D0000000, dual DSI, DSC | [Firmware code](https://github.com/liang1228/uefi-violin/blob/3d3c271134112473363ab51a3f62996f451a2383/Platforms/Xiaomi/ViolinPkg/Library/ViolinPlatformLib/ViolinMem.c#L74-L85) uses E7000000 | Check whether an existing framebuffer can be inherited. Panel dimensions cannot establish the active row stride |
| Touch and wireless | SPI15, NVT36536E, indications of an MT6653 module | Upstream reports SPI9, NVT-36536, MT6639 | Recheck buses and firmware protocols for both. Module names alone cannot establish hardware operation |

### Why the O1 BootShim layout cannot be adopted directly

The [violin BootShim comments and constants](https://github.com/liang1228/uefi-violin/blob/3d3c271134112473363ab51a3f62996f451a2383/BootShim/BootShim.S#L6-L35) record the entry PC, FDT and log area. The O3 [memdump reservation](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_reserved_memory.dtsi#L20-L26) covers the half-open interval `[0x10000, 0x810000)` and carries `no-map`. The PC observed on O1, `0x200000`, falls inside it. This rules out assuming the same layout. **It does not predict where O3 will actually load the image.**

The three static Q81A memory ranges total 8 GiB. The range beginning at 4 GiB spans only 4 GiB. The continuous 11.75 GiB O1 window does not apply. Of 44 O3 reservation children, 31 have fixed ranges, 12 describe dynamic allocation ranges and 1 is empty. These counts include disabled entries. The static total cannot establish the user's device capacity. The remaining space cannot be assumed writable. We need a runtime tree and actual memory map for the matching SKU.

### Boot and macOS requirements

`android_esp` is FAT12 and contains a 1,585,152-byte ARM64 EFI application with GBL strings. The stock Android header is v4. The Linux kernel has ARM64 Image and PE/COFF headers. The O1 reference BootShim header contains zero at offset 0x3c and lacks the equivalent PE entry. First determine the entry type, arguments and exception level accepted by the target firmware. See the [AOSP GBL overview](https://source.android.com/docs/core/architecture/bootloader/generic-bootloader). These static findings establish neither permission for a custom boot nor firmware support for UniXNU, DarwinBoot or GOP.

The [macOS configuration](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/macos.md#L1-L44) requires [arm64e support](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/porting/arm64e.md#L24-L35). All enabled cores need pointer authentication. EL1 must have access to the required registers. Instruction behavior at EL0/EL1 needs direct testing. The default 16 KiB CPU page requires TGran16. A 4 KiB build option also exists. Neither the Android kernel's 4k suffix nor a 16K name in the vendor ramdisk determines the XNU page table design. Boot arguments mention pKVM, SMMU and display modules. They leave EL2 state and peripheral access during custom boot unresolved.

## Hypotheses and verification criteria

| ID | Hypothesis | First-stage result | Next decisive evidence |
| --- | --- | --- | --- |
| H1 | ARM CPU, PSCI and timer interfaces allow partial reuse | Static support | Stable single-core clock and increasing timer interrupt count, followed by multicore checks |
| H2 | The O1 memory layout works unchanged | Contradicted by sample | A new layout needs a runtime memory map and proof of non-overlap for every range |
| H3 | The O1 GPU interrupt configuration works directly | Contradicted by sample | Actual GPU model, firmware ABI and interrupt routing |
| H4 | Retail hardware supports recoverable, nonpersistent custom boot | Unverified | Matching firmware, authorization state, supported boot method and documented return to stock |
| H5 | The target environment allows full PAC operation | Unverified | Capabilities for each core type and controlled EL1/EL0 observations |
| H6 | The current framebuffer can be inherited | Unverified | Measured GOP or scanout, dimensions, row stride, format and protected-region boundaries |

## Next steps in order

1. Collect the device's OS version, SKU, authorization state and readable runtime device tree. Leave unknowns open where read-only data is insufficient. Limit work to the host if supported boot and recovery paths are unavailable.
2. Confirm entry type, EL, FDT and actual memory map. Design an independent O3 firmware layer. The first experiment needs only observable entry and safe return. Avoid storage writes.
3. Verify single-core operation, PAC, timer and GIC before entering XNU. Record XNU logs, read-only root volume, user space, display and input separately. Leave GPU, wireless, audio and power management until last.

At this stage no image has been confirmed bootable. Evidence is insufficient to estimate time to a working desktop.
