# 3N · Official distribution provenance consistency

**20/20 offline metadata assertions passed.** AvailabilityVersions 157.2 and XNU 12377.121.6 from 3M are both pinned in Apple's public macOS 26.5 distribution manifest. This establishes shared release provenance, not technical compatibility, installation or build success.

## Public distribution manifests

- [macOS 26.5](https://github.com/apple-oss-distributions/distribution-macOS/tree/83390100289cedfe669c31a96c94326d31afa1ed): XNU ac9718f, AvailabilityVersions 149b177, Libc 4e34d05.
- [macOS 26.4](https://github.com/apple-oss-distributions/distribution-macOS/tree/9c3c91eadd7417bc51c2d6c7bdaf8ce7dd902101): XNU 5c306be, AvailabilityVersions 149b177, Libc 71bbe35.
- [macOS 26.3](https://github.com/apple-oss-distributions/distribution-macOS/tree/2bd8ce075077e903664f8e54ab9321c4a5157053): a different AvailabilityVersions revision, so not all 26.x releases are interchangeable.

Seven reviewed distribution commits from the official 26.x branch (including two for 26.0) pin five relevant projects via Git submodules. Two independent source release tags also resolve to the corresponding 26.5 manifest commits.

## Significance

3L used the 26.4 Libc revision; 3M used 26.5 XNU. The Libc commits differ, but the six exact 3L inputs (three platform configurations, original generator, internal wrapper and license) have identical Git blob SHA-1 values at the 26.5 revision. This specific input set matches; whole-Libc or target-header equivalence is not established.

## Preserved boundaries

The fixed public AvailabilityVersions repository root listing had no standalone LICENSE, and its GitHub repository license field was null. Public readability must not be equated with unrestricted permission to use and redistribute. This stage examined public metadata, source and documentation only; no AvailabilityVersions CLI execution, installation, copying into this project, or target header generation. Complete licensing and compatible target dependencies remain unverified. No SDK, system build success or physical boot is claimed.

[Evidence](evidence.json) · [Offline assertions](probe.py) · [Results](checks.json). The offline checks verify recorded metadata shape, same/different revision relationships and scope boundaries, not GitHub provenance itself or target compilation.
