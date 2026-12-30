# 2J · Disjoint memory and the Apple device tree

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Preserve a complete interval inventory in the shared O3 layer and defer a fork.** Importing the multi-range FDTs directly requires an input adaptation. Relaxing the generator check alone cannot give the selected downstream interfaces full static RAM coverage. If the aim is to check a subset with proven ownership, current evidence does not require a generic kernel interface change.

[Arithmetic model](intervals.py) · [Comparison](review.py) · [Tests](test_memory.py) · [Source pins](sources.json) · [Results](results.json) · [Verification and failures](checks.json)

## Separate three quantities

`/potato-reframe` separates physical adjacency, the number of input ranges accepted by the generator and actual page ownership in the kernel window. Physical capacity sums disjoint interval lengths. The end-to-end span also includes gaps. Ownership needs runtime evidence. We measure coverage by interval union and trace consumers across interfaces. Neither method can establish allocation rights from static files.

We cross-checked the [2D snapshot](../evidence/common.json) against the [2I board bindings](../2i/plans.json). Q81A and Q18 come from independent OTAs. Their merged trees have different digests but identical geometry below. Ranges are half-open in GiB.

| Static range | Length | Gap to next range |
| --- | ---: | ---: |
| [0, 2.5) | 2.5 | 1.5 |
| [4, 8) | 4 | 56 |
| [64, 65.5) | 1.5 | None |

The lengths total 8 GiB, the span is 65.5 GiB and gaps total 57.5 GiB. Taking 8 GiB continuously from the lowest address incorrectly includes a 1.5 GiB gap and drops 1.5 GiB at the top. The errors cancel in the total. Each sample has 30 enabled fixed intervals totaling 792920064 bytes, 7 dynamic requests totaling 412745728 bytes, 1 empty placeholder and 6 disabled nodes. Request windows cannot establish actual placements. A reusable flag grants no current ownership. Both boards retain `usable_bytes` of `null`.

## From formats to implementations

We follow [2I provenance](../2i/upstream.json) for UniXNU `bd69c18`, DarwinBoot submodule `e27fa7b` and the [OS profile](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/profile.toml#L1-L18) using XNU 12377.121.6 `ac9718f`. The [patch series](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu/series#L33-L56) lists both in-window exclusions and outside-window adoption. Findings assume these branches take effect. We applied no complete patch set and ran no target programs.

| Layer | Verifiable condition | Limit |
| --- | --- | --- |
| Stock FDT | [Devicetree Specification chapter 3](https://devicetree-specification.readthedocs.io/en/latest/chapter3-devicenodes.html) allows multiple memory nodes or multiple reg entries in one node | [2D](../2d/o3.py) reads 3 ranges in one node. Adjacent intervals may coalesce mathematically while the original entry count still triggers a check |
| Apple device tree format | [Nodes and properties](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/pexpert/device_tree.h#L70-L87) have counts and variable-length values | The format itself imposes no 1-range RAM rule. Consumers still need to understand new properties |
| UniXNU generator | The [input check](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L334-L344) requires exactly one enabled memory node and one register range, emitting a single `dram-base` and `dram-size` pair | This is an implementation constraint. [XNU](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm/arm_init.c#L560-L570) reads the pair as DRAM bounds. Neither a sum nor a span across holes establishes contiguous RAM |
| ARM64 handoff | [Boot fields](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/pexpert/pexpert/arm64/boot.h#L54-L64) distinguish `physBase`, `memSize` and `memSizeActual`. [DarwinBoot](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1238-L1244) sets a window. [Exclusion accounting](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L726-L732) can subtract excluded bytes from the span | [XNU initialization](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/arm64/arm_vm_init.c#L1823-L1850) rounds the managed end down and falls back to the managed size when the actual size field is zero. These fields cannot replace the physical inventory |
| Main window | [Size validation](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/WindowSize.h#L4-L8) allows 256 MiB to 16 GiB in 2 MiB steps. [Automatic sizing](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L1163-L1207) also observes the cap. The [block parameter](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L25-L28) is 32 MiB | [Exclusion table presence](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/DarwinBoot.c#L359-L373) affects path selection. The [window head](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L168-L182) needs contiguous space. Net bytes alone are insufficient |
| In-window exclusions | The [generator](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L353-L362) allows 1 to 4096 slots. The [loader](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L227-L283) can combine exclusions when capacity runs out, sacrificing intervening space | The [kernel patch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-memory-excluded-ranges.patch#L241-L310) skips zero lengths, rounds outward to pages, sorts, merges and protects the head. Loader accounting can differ from final whole pages |
| Outside the window | The [generator](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/unixnu/devicetree.py#L368-L385) allows 1 to 64 entries. The [loader](https://github.com/UniXNU/DarwinBoot/blob/e27fa7b0708023282b7bc9850e2b913efe96b51c/DarwinBootPkg/Driver/MemoryWindow.h#L288-L308) can describe outside ranges | The [patch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L345-L418) subtracts reservations, rounds inward and considers only ranges within DRAM bounds below the main window. It discards the group if its aligned mapping aperture spans more than 4 GiB |

## Why changing the input check alone falls short

Take an optimistic bound under those rules. Ignore reservations, ownership, head and alignment losses and assume outside adoption is available. The 56 GiB gap exceeds the 16 GiB main window. If any bytes in the highest bank are covered, the main window cannot also touch either lower bank. At most 4 GiB can come from below, giving 1.5 + 4 = 5.5 GiB. Without the highest bank we can cover at most 2.5 + 4 = 6.5 GiB. Outside adoption operates below the window and cannot recover the highest bank from above.

**Raw address coverage is bounded by 6.5 GiB in this model.** This quantifies neither allocatable memory nor hardware loss and gives no guarantee of attainability. Recompute if the runtime layout, patches or consumers differ. The `/potato-delusional` challenge was to try to disprove the interval bound with independent set enumeration. We checked 8778 pairs of main starts and lower endpoints on 0.5 GiB cells, plus 2295 small-domain combinations and 256 page masks for bounds and rounding. No case exceeded the bound.

## Independent comparisons and negative results

- **Synthetic data**　Use byte offsets. A 256 MiB single range and a split range of the same span with a 32 MiB hole gave 256 and 224 MiB of simulated whole-page ownership respectively. The head adds `max(span/64, 32 MiB)` to synthetic occupied length and rounds up to 16 KiB. The model checks necessary conditions without choosing actual locations. Exclusions must cover exactly all unowned pages. Insufficient slots cause rejection. This lossless requirement is stricter than the loader.
- **Virtual machine**　We reread 63 descriptors from the [2F record](../evidence/2f.txt) in 4096-byte page units. Removing 2 MMIO entries leaves 61 entries continuously covering 512 MiB. Selecting only the 6 type 7 entries with attributes exactly 0x8 leaves 5 gaps. Whole pages at 4 and 16 KiB account for 494407680 and 494354432 bytes respectively, matching [2G](../evidence/geometry.json). The type filter serves only as a comparison and cannot establish final allocation rights.
- **Rejections**　The checks reject wrong boards, proxy samples, altered records, overlap, out-of-bounds ranges, MMIO conflicts, missing ownership evidence, incomplete dynamic requests, fragmented heads and incorrect gap filling. Arithmetic intervals permit 2 to the power of 64 as an exclusive endpoint. The synthetic window rejects that endpoint for an unsigned 64-bit field. The first test expected overlapping fixed reservations to trigger an ownership collision. The earlier overlap check fired and the test exited 1. We corrected only the assertion. Both the isolated retry and full suite passed.

## Reproduction and decision

Windows x64 and Python 3.11.9 standard library. Run offline from the repository root. The program reads committed summaries without retrieving source code over the network. `/potato-verify` recorded 14 new tests and 69 regressions. All final commands exited 0.

```sh
python -B stages/2j/review.py
python -B stages/2j/test_memory.py -v
python -B stages/2i/test_plan.py
python -B stages/2h/test_pages.py
python -B -m unittest
python -B stages/review.py
```

**Next step**　Trace all consumers of `gDramBase` and `gDramSize` read-only to check whether the physical inventory can remain separate from the kernel-managed subset. Direct multi-range support should start with an explicit multi-range generator interface while resource descriptions stay in the SoC layer. Full static coverage would also require evaluating the loader and the kernel's outside-window mapping contract together. Window selection requires a real firmware memory map, dynamic reservation placements, target page capabilities and ownership evidence. Read-only hardware checks require separate permission.

This stage generated no real ADT, boot arguments, page tables or payloads. It ran neither XNU nor QEMU and accessed no device. The [repository license](../../LICENSE) covers original work. Upstream materials retain their respective licenses.
