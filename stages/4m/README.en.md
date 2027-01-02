# 4M · What survives disjoint DRAM conversion to ADT?

[简体中文](README.md) · [Index](../README.en.md) · [Check](check.py) · [15 results](results.json)

**Retain the source intervals separately.** After [UniXNU #460](https://github.com/UniXNU/UniXNU/pull/460), the generator conditionally accepts the [static geometry](../evidence/common.json) common to Q81A and Q18. The single-range finding in [2I](../2i/README.en.md) and [2J](../2j/README.en.md) remains valid for those pinned revisions.

The host check calls both upstream Python generators with a synthetic CPU and peripheral. It pins both modules and the input record by Git blob, substitutes the utility exception and blocks external tool calls. No full OTA, XNU build, VM or hardware was used.

| Input | Observation |
| --- | --- |
| 061e9f2 with three ranges in one node | Rejected |
| c2ed8a2 with 8 GiB declared and eight exclusion slots | Accepted with zero base, 8 GiB size and a zero-filled 128-byte reservation for the table |
| Separate nodes or reversed input | Same decoded tree after removing the random seed |
| Third bank moved from 64 GiB to 16 GiB | Distinct FDT, same decoded tree except for the seed |
| Declare the 65.5 GiB span | Accepted with different size. This is a counterexample only |

The sum is 8 GiB across a span of 65.5 GiB with 57.5 GiB of holes. Treating the first 8 GiB as RAM would include a 1.5 GiB hole and miss an equally large high bank. The tests also cover missing size or exclusions, undersized declarations, overlap, empty ranges, excessive or boolean slot counts and address overflow.

Check bank coverage and holes independently. The [generator](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/scripts/unixnu/devicetree.py#L397-L450) reserves space for loader data. Eight slots are a fixture choice. Keep usable_bytes unknown pending runtime ownership evidence. The [outside-memory consumer](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/window-outside-memory-adoption.patch#L375-L417) still applies bounds and span checks. The [2K](../2k/README.en.md) zero-base question remains open.

For offline reproduction, save the raw [old](https://github.com/UniXNU/UniXNU/blob/061e9f2b7545d7fbe5771ced7fb11b8daef902b6/scripts/unixnu/devicetree.py) and [new](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/scripts/unixnu/devicetree.py) modules from trusted sources. The check executes the pinned Python code. Run from the repository root with Python 3.11+.

```sh
python3 -IB stages/4m/check.py old.py new.py > result-4m.json
cmp result-4m.json stages/4m/results.json
```
