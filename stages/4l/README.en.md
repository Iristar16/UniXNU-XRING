# 4L · Archive cache interruption recovery

This experiment examines the build cache after upstream [PR #460](https://github.com/UniXNU/UniXNU/pull/460). The [public source](https://github.com/UniXNU/UniXNU/blob/1d7dcc7b23c58ea0f9d7c0cff2c211b3d9e99767/scripts/linux/prepare-xnu.py#L105-L140) is pinned to Git blob `8d9243f80e6f0e08639126d0be2492a29ec85fa2`.

Temporary files and synthetic A/B markers replace real archives. Only the relevant function is loaded from the pinned source; external commands and fetches are entirely mocked. No target compilation or artifacts are generated or run.

- Original: six controls pass. Injecting an I/O exception during stamp writing causes a subsequent request for A to falsely accept B content without rebuilding.
- Single-writer candidate: invalidate the old stamp before publishing new content. All seven checks pass, including recovery of A after the same interruption.
- Two JSON results are byte-identical, and an incorrect source input is rejected.

To reproduce, save the complete pinned public source as a separate local file and run `python3 check.py <source-file>`. Only original tests and results are distributed here; no third-party source is bundled.

This is a single-writer simulated filesystem-error regression, not a concurrency or power-loss durability guarantee or an upstream fix. It does not establish a target SDK, libraries, real XRING operation, or macOS boot.
