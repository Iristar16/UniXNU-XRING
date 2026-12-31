# 4H · Public research evidence gate and acceptance matrix

Pinned snapshot `d696cfc1de5ecf101279e70bf29d01909508e5fb`. The snapshot index lists 55 stages. Thirty critical evidence files (index, stage checks and authenticated-package manifests) are verified by exact Git blob SHA-1 and checked for key fields, evidence class and conservation. Original records remain unchanged. Ordinary and optimized Python interpreter modes yield identical outputs.

## Supported and rejected claims

| Level | Current result | Key evidence |
|---|---|---|
| Public source and release provenance | Recorded | 3K–3O |
| Host generator and mathematical experiments | Recorded experiments | 3L–3M, 3P–3S |
| Generic AArch64 Linux user-mode emulation | Recorded execution (not hardware) | 3T–3X, 4B–4G |
| Apple arm64 compiler static observations | Recorded static evidence (not target execution) | 3Y, 3Z, 4A, 4D–4G |
| Complete, lawfully usable compatible target headers/SDK | Not established | 3K, 3O |
| Generated target code actually compiles | Not established; original 3G failure unresolved | 3G |
| Compatible authorized real target libraries | Not established | 3G–3O |
| Target-system build and link | Not established | No supporting record |
| Physical XRING functionality | Not established | No physical-device validation in index |
| macOS boot or handoff | Not established | Explicitly false in index |

The gate does not sum potentially repeated cases across stages. Eighteen rejection controls cover altered digest, missing evidence, wrong snapshot, duplicate/unsafe paths, type confusion, wrong execution origin, broken count conservation, overstated hardware/boot, mismatched differential results and unsupported claims. An actual CLI request for “macos_boot_or_handoff” exits nonzero; generic Linux emulation is accepted.

## Reproduction

[Pinned file manifest](pins.json) · [Read-only verifier](probe.py) · [Machine-readable records](checks.json). Run inside an authorized local Git checkout containing the pinned historical commit:

```
python3 stages/4h/probe.py --pins stages/4h/pins.json --repo .
```

The actual test used copies retrieved from the exact pinned commit via `--snapshot-dir`; repo mode reads the same files using local read-only git show without network operations. Verify the manifest and verifier against the public pinned revision as well; this is not cryptographic authentication against an adversary able to rewrite both verifier and all evidence.

**Minimum next evidence:** applicable permission and compatible actual target headers/libraries; independent accurate compilation of the generated 3G interfaces; actual target build/link validation in a lawful controlled target environment; valid authorized evidence for target hardware. Existing generic emulation and static ABI observations cannot substitute for any of these. This gate checks recorded evidence only; it does not rerun every experiment, build a system or access a device.
