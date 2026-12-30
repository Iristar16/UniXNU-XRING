# Stage 2A · ARM64 UEFI entry and device tree validation

[简体中文](uefi.md) · **English** · [Project home](../README.en.md)

**2026-12-30 · Verified on the host and in QEMU · Unverified on O3 hardware**

Can the same board checks run under ARM64 UEFI, recognize a Q81A sample, reject mismatches and return control to firmware? All five QEMU scenarios behaved as expected. We used the bundled EDK II firmware and a virtual Cortex-A72. QEMU did not emulate XRING O3 on-chip peripherals.

[EFI entry](../uefi/main.zig) · [Board checks](../uefi/platform.zig) · [Test-only entry](../uefi/replay.zig) · [Structured results](../research/uefi.json) · [Serial logs](../research/uefi-serial.txt)

## Implementation boundaries

- `yingtian-probe.efi` is an AArch64 PE32+ EFI application, machine 0xAA64, subsystem 10. It requires existing UEFI firmware to supply the system table, Boot Services and output console. We produced no board firmware volume, Android boot image or macOS payload.
- The program reports the current exception level, architected timer frequency, visibility of file system and block device protocols, GOP mode and memory descriptor count. It queries protocols without disk I/O, display mode changes or direct peripheral register access.
- The normal entry looks up the DTB through the EFI configuration table and checks pointer alignment and descriptor bounds. It accepts only the specified version 17 layout within 4 MiB. The header and body must fit in the same readable data descriptor. The memory map buffer is 128 KiB. Missing tables, out-of-range data and model mismatches yield diagnostics without guessing the board.
- Replay parses a local sample embedded at compile time and explicitly prints `source=embedded-test-only`. This path leaves open whether Xiaomi firmware publishes a DTB and captures no runtime changes.
- Q81A checks cover the root model and compatible strings, both GIC bases, memory ranges, fixed reservations and ramdisk fields under `/chosen`. Counts conservatively include disabled reservations with reg and cannot establish allocatable memory. The program never dereferences physical addresses from samples, calls ExitBootServices or loads a next-stage image. Every normal diagnostic path returns to firmware.

## Implications for UniXNU integration

The pinned [UniXNURamDiskDxe.c](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L227-L253) checks a mailbox at the fixed address `0xA70FF000` before trying `/chosen/linux,initrd-start` and `linux,initrd-end`. The driver obtains its device tree from an [entry argument HOB](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L327-L352). That HOB and the EFI configuration table used by this diagnostic are distinct sources.

| Observation | Constraint on future work |
| --- | --- |
| `o1_entry=reserved` | The recorded O1 PC falls in a Q81A sample reservation. It cannot determine the O3 load address |
| `mailbox=outside` | The fixed 24-byte mailbox lies outside the sample's three declared RAM ranges. Readability on O3 cannot be assumed. Actual mappings are unknown |
| `initrd=missing` | Both fields are absent from the static tree. Runtime population is unknown. A visible file system protocol alone cannot establish UniXNU payload availability |

Establish the boot entry, device tree source and payload ownership before choosing a firmware handoff mechanism. The upstream RAM disk DXE remains unported here. DarwinBoot and XNU remain unverified.

## Five scenarios

| Scenario | Source | Observation | EDK II returned to menu |
| --- | --- | --- | --- |
| acpi | Normal entry, QEMU defaults | NoTable, no target board reported | Yes |
| virt-dt | Normal entry, ACPI off, virtual GPU added | OtherBoard, GOP 1280×800, format 3 | Yes |
| q81a | Replay of merged stock DTB | 3 memory ranges, 31 fixed reservations, matching GIC bases | Yes |
| violin | Pad 7S Pro port tree replay | OtherBoard | Yes |
| jinghu | Pad 7 Ultra port tree replay | OtherBoard | Yes |

EL1, 62.5 MHz and GOP resolution all describe the VM. Format 3 means BLT only. Linear framebuffer availability remains unverified. The serial records retain pre-application EDK II diagnostics about random numbers, firmware volume write workspace, TPM and some driver startup errors. These services were outside this experiment. Acceptance requires firmware to launch BootManagerMenuApp **after** the application's exit marker. An exit message alone is insufficient. Control characters and menu animation were removed.

## Minimal reproduction

First check the committed serial text, JSON, knowledge graph and two negative cases independently without a toolchain or network.

```sh
python -m unittest -v test_efi_lab test_research.Evidence.test_graph
```

The experiment used Windows x86_64, Python 3.11.9, [Zig 0.14.1](https://ziglang.org/download/0.14.1/zig-x86_64-windows-0.14.1.zip), QEMU 11.2.0 and edk2-stable202608 from [QEMU Windows 20261218](https://qemu.weilnetz.de/w64/qemu-w64-setup-20261218.exe). Check package digests in the [Zig index](https://ziglang.org/download/index.json) and [QEMU SHA-512](https://qemu.weilnetz.de/w64/qemu-w64-setup-20261218.sha512). The firmware SHA-256 is in `research/uefi.json`. Serial output and protocol enumeration can vary with other versions.

Set `ZIG`, `QEMU` and `QEMU_EFI` to the local paths of zig, qemu-system-aarch64 and edk2-aarch64-code.fd respectively. Choose one command below. The full experiment requires the [first-stage build](reproduce.en.md). Existing local samples need no new download.

```sh
# Build only the normal entry and run basic unit tests
python efi_lab.py

# Normal entry with two virtual firmware configurations and no Xiaomi samples
python efi_lab.py --qemu

# Full experiment with five Zig unit tests and five QEMU scenarios
python efi_lab.py --samples --qemu
```

The script checks PE headers and source formatting. QEMU uses TCG, 512 MiB RAM and a single read-only FAT directory with networking and host device passthrough disabled. Each scenario waits up to 45 seconds and ends the VM after observing return. Outputs go to `local/stage2/out/`. Replay binaries contain third-party DTBs. Keep them local for verification and never upload them. Build timestamps can change PE digests. Compare input digests and observable behavior across environments.

## Hardware prerequisites and rollback

This stage ended at virtual verification. No device was connected, unlocked, flashed or erased. Read-only hardware investigation requires explicit owner authorization and confirmation of the actual model, RAM configuration and full OS build number. Minimum observations are the system-visible bootloader lock state, runtime root model, memory and reserved ranges and presence of initrd fields under chosen. Keep only redacted summaries. Exclude accounts, serial numbers and full boot arguments. Leave unavailable fields unknown. Read-only information cannot establish permission for temporary boot. Any boot experiment requires separate assessment and authorization.

This stage has a dedicated commit. Revert it on a new branch to roll back. The first-stage baseline is [a5a2c1e](https://github.com/Iristar16/UniXNU-yingtian/commit/a5a2c1e0c62d240b62b61c448e23ac95f25348b3). The original firmware cache and upstream repositories are unaffected.

References include the [UEFI system table](https://uefi.org/specs/UEFI/2.10/04_EFI_System_Table.html), [device tree format](https://devicetree-specification.readthedocs.io/en/latest/chapter5-flattened-format.html) and [QEMU Arm system emulation](https://www.qemu.org/docs/master/system/target-arm.html).
