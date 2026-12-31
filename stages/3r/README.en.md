# 3R · Generic binary record encoding and robust parsing

**121,000 independent synthetic inputs, zero mismatches.** Earlier descriptor and alignment issues motivate this experiment using an invented ordinary application record format. It does not represent device-tree, firmware, system or real hardware formats.

- 6,000 pairs of equivalent logical records were encoded in little-endian and big-endian order; normalized comparison digests match.
- Cases exercise truncation, invalid byte order, reserved fields, count and declared-length limits, out-of-bounds record lengths, zero and duplicate identifiers, nonzero padding, trailing bytes, oversized inputs, random bit flips and arbitrary random bytes.
- 20,102 inputs satisfy format constraints; 100,898 are rejected. All outcomes agree with the separate Python struct oracle. Some random bit changes still form valid records: format validity and content integrity are distinct. The noncryptographic digest is only a comparison instrument, not a security-integrity guarantee.
- Original standalone C11 user-space code explicitly checks length, bounds and range. Optimized and undefined-behavior-sanitized host builds produce byte-identical outputs. No actual OS or device data was used.

[Original C11 parser](record.c) · [Separate oracle and experiment](probe.py) · [Machine-readable results](checks.json). The format is synthetic only. This is not evidence of other formats, real hardware, concurrency, ARM64 builds or target-system boot.
