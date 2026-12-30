# 2N · Public board and memory-capacity evidence

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Result:** Manufacturer sources corroborate the public Q81A/yingtian pad-family and Q18/lhasa phone-family markers. The shared public source and both earlier independent static OTA samples each describe three regions totaling 8 GiB. The official retail product has a confirmed specification entry, but its RAM SKU options could not be verified from accessible data. None of these observations establishes the nominal capacity, board identity, or actual runtime memory map of a particular unit.

[Public input pins](sources.json) · [Aggregate inspection](capacity.py) · [Observations](results.json) · [Offline tests](test_capacity.py) · [Checks](checks.json)

## Official board-family evidence

- Xiaomi's [fixed public branch list](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/f5a2b56a8734c73bbf1b0992445f05997643a923/README.md#L269-L270) groups Xiaomi 18 Fold and Xiaomi Pad 9 Pro Max on the O3 branch; it lists Xiaomi Pad 9 Pro separately. A grouped branch entry is not a regulatory model or SKU mapping.
- At [the fixed MiCode O3 revision](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3), the [overlay layout](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/dtbo.layout#L12-L25) assigns the phone and pad overlay families separately.

| Public board | Manufacturer board label | Touch-family marker |
| --- | --- | --- |
| Q81A | [Pad](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad.dtsi#L12-L13) | [yingtian](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/pad/pad_q81a/xring_o3_q81a_pad_overlay.dtso#L311-L313) |
| Q18 | [Phone](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/phone/phone_q18/xring_o3_q18_phone.dtsi#L15-L16) | [lhasa](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/overlay/product/phone/phone_q18/xring_o3_q18_phone_overlay.dtso#L150-L152) |

The different board roles, manufacturer names and touch markers support the public board-family association used in earlier stages. They do not authenticate a particular unit or establish a regulatory-model-to-RAM-SKU table.

## Retail RAM specifications: unresolved

The [official Xiaomi retail listing](https://www.mi.com/shop/buy?product_id=25324) and its direct [official specification page](https://www.mi.com/prod/xiaomi-pad-9-pro-max/specs) both responded successfully and identified the product as Xiaomi Pad 9 Pro Max. The accessible HTML was a dynamic page shell without the RAM options. The public product-view request used by the frontend returned HTTP 406; ordinary interactive rendering was unavailable, and no attempt was made to bypass that restriction. A public multi-price flag is not a RAM-capacity declaration: storage, appearance and other options may also affect price. Consequently, the existence and values of different official RAM SKUs remain **unverified**, not disproved. No SKU numbers are inferred from the static sample.

## Four different kinds of capacity evidence

| Evidence | What it can establish | Status here |
| --- | --- | --- |
| Nominal physical retail SKU | A manufacturer's stated RAM option; units must be read as published | Not verified |
| Linux MemTotal | RAM the running Linux kernel considers usable after its own exclusions | Not a measurement of nominal SKU or address ranges |
| Static device tree | Ranges declared in a particular source or archived sample | Three regions, aggregate 8 GiB in the public source and both prior snapshots |
| Firmware/boot-time RAM description | Actual ranges and ownership presented to a specific boot environment | Not observed for physical O3 hardware |

Linux's [official proc documentation](https://github.com/torvalds/linux/blob/v6.18/Documentation/filesystems/proc.rst#L1101-L1103) distinguishes total usable RAM from installed physical memory. Its [device-tree usage guide](https://github.com/torvalds/linux/blob/v6.18/Documentation/devicetree/usage-model.rst#L183-L214) describes how firmware supplies runtime configuration and the kernel scans memory at boot. The [Devicetree specification](https://github.com/devicetree-org/devicetree-specification/blob/v0.4/source/chapter3-devicenodes.rst#L119-L157) distinguishes address/size pairs, and its [reserved-memory section](https://github.com/devicetree-org/devicetree-specification/blob/v0.4/source/chapter3-devicenodes.rst#L264-L276) distinguishes fixed allocations from size requests. A GB label on a retail page is not assumed to mean GiB without a source convention.

At the fixed public [common DTS memory declaration](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_basic.dts#L77-L86), the script validates the cell widths and sums only the three size tuples: 8,589,934,592 bytes (8 GiB). It does not convert, reconstruct or export the address cells. The [public DDR info node](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/b0fd01e5735d1c276e360a7b68480d9f4309d43c/xring-dts/xring_o3/soc/xring_o3_ddr_info.dtsi) is not an official retail SKU list.

The [2J independent static OTA observations](../2j/results.json) also contain three regions totaling 8 GiB on each public board, and the [2D common description](../evidence/common.json) records 44 reserved nodes. These agree in aggregate only; their actual usable capacity and runtime ownership are unknown. Reservation counts are not subtracted mechanically, as allocation and ownership require further evidence.

## Synthetic counterexamples

These are invented arithmetic examples, not Xiaomi specifications, kernel measurements or maps:

- An abstract single region of length 8 and three regions of lengths 2, 3 and 3 have the same aggregate capacity (8) but different region counts.
- Hypothetical nominal capacities 8 and 16 GiB with respective not-counted amounts 2 and 10 GiB both produce an illustrative visible capacity of 6 GiB. Both can be paired with the same hypothetical 8-GiB static description. Those values are not observations of these products.

Therefore neither an aggregate size nor a running-kernel total uniquely determines a physical SKU, region count, physical addresses, or runtime ownership. Do not generate a target memory map from any of them.

## Reproduce and stop

The script verifies the Git blobs and SHA-256 values of eight manufacturer public input texts, plus two earlier project results pinned to the 2M commit. Download the exact eight files using their repository paths and revisions in `sources.json`, placing them under the named filenames in a separate input directory. The script needs only Python's standard library and does not fetch anything or access devices. From the research repository root:

```sh
python3 -B stages/2n/capacity.py --inputs /path/to/public-inputs \
  > /path/to/public-inputs/results-recheck.json
cmp stages/2n/results.json /path/to/public-inputs/results-recheck.json
python3 -B stages/2n/test_capacity.py -v
```

The recorded official shop-page observation is not fetched during offline reproduction; the replay validates the fixed public source and previous sample results, not live SKU availability. The aggregate/synthetic experiment was rerun with identical result bytes, and 13 new offline checks passed, along with the prior 114 checks.

To resolve the retail question, obtain an accessible official rendered specification or other attributable public manufacturer/regulatory record linking RAM options to the retail model; do not infer from price. To bind a particular unit to a board or investigate a target runtime memory description, use separately authorized existing read-only evidence, limited to relevant provenance and aggregate facts. No new device collection, physical addresses, firmware extraction or handoff attempt is needed for this capacity question. Actual target runtime map and usable RAM remain unknown.

Original analysis, code and factual summaries retain the [project license](../../LICENSE). Third-party public inputs and documentation retain their respective licenses and are not copied into the repository.
