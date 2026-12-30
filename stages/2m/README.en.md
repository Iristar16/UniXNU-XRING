# 2M · Actual config-text generation

[简体中文](README.md) · **English** · [Stage index](../README.en.md) · [Project home](../../README.en.md)

**Result:** The original pinned XNU `doconf` generated the public BCM2837 ARM64/iPhoneOS DEVELOPMENT configuration on a Linux host. The four selected options match the [2L prediction](../2l/README.en.md), but this is **not** an XRING O3 target configuration, an actual compiler macro list, or a final linked file list.

[Input pins](sources.json) · [Experiment](probe.py) · [Observations](results.json) · [Offline tests](test_probe.py) · [Checks](checks.json)

## Question and evidence

2L evaluated the file conditions from text. Here we use a configuration-only entry rather than constructing an invented output or running a kernel build.

- The [pinned UniXNU baseline script](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L857-L861) selects ARM64, BCM2837 and DEVELOPMENT; [its Linux branch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/scripts/build-xnu-4k-baseline.sh#L71-L75) sets iPhoneOS. Apple XNU's [configuration rules](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/Makefile#L10-L26) call `doconf`.
- The experiment invokes the original [doconf script](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/SETUP/config/doconf) without `-c`, so its subsequent config executable is not run. In a fresh temporary directory we apply only the hunk adding the generic MASTER from [the pinned machine patch](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/patches/xnu-12377/bcm2837-machine-config.patch); no other patch or kernel file is changed.
- The input SHA-256 and Git blob identities are verified before execution. The genuine output includes two absolute path directives; we exclude those two lines from a whitespace-normalized digest and retain only counts, a digest, four option booleans, and the four local file-condition projections. We do not retain raw generated configuration in the repository.
- A small official Ubuntu C shell package is extracted in a temporary directory after SHA-256 verification; no system C shell installation or privileged execution is required.

| Case | Distinct options | Normalized directives | Result |
| --- | ---: | ---: | --- |
| Public DEVELOPMENT | 166 | 186 | Generator exit 0 |
| Repeat DEVELOPMENT | 166 | 186 | Normalized summary identical |
| Public RELEASE (comparison) | 138 | 150 | Different digest, same four tracked options |
| Synthetic platform-specific MASTER | 167 | 187 | Higher-priority file really selected; exactly one inert marker added |
| Minimal fixture missing both machine and fallback | — | — | Exit 1, no config generated |

The four emitted options are `CONFIG_PMAP_PPL=true`, `NOS_ARM_ASM=true`, `NOS_ARM_PMAP=true` and `CONFIG_SPTM=false` in the DEVELOPMENT baseline. The optional positive conditions in the [pinned files.arm64](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/osfmk/conf/files.arm64) project the regular init and pmap files as selected and the two SPTM files as excluded. This is a scoped projection from genuine generated options, not an output from XNU's complete config executable or a final compiler database. The marker fixture tests selection precedence only; it changes no security setting and is never compiled. The missing-input case describes this minimal fixture, which intentionally omits the generic fallback, not the full upstream repository.

## Reproduce

Host verified: Ubuntu 24.04.5 LTS, WSL2 x86-64, Python 3.12.3, Git 2.43.0, GNU sed 4.9, GNU awk 5.2.1, unifdef and dpkg-deb. The original C shell package is Ubuntu noble/universe `csh=20230828-1` (244,082 bytes). The experiment downloads no firmware, SDK, operating-system image or bootable payload. The four public source files can be retrieved using the paths and revisions in `sources.json`; if direct GitHub Raw access is unavailable in Linux, retrieve those exact files on a working host and make their directory available read-only to the experiment. Do not relax the pinned hashes.

From the repository root, after obtaining the four pinned files named `doconf`, `MASTER`, `machine.patch`, and `files.arm64` in a separate input directory:

```sh
cd /path/to/your/independent/input-directory
apt-get download csh=20230828-1
cd /path/to/UniXNU-XRING
python3 -B stages/2m/probe.py --inputs /path/to/your/independent/input-directory \
  --csh-package /path/to/your/independent/input-directory/csh_20230828-1_amd64.deb \
  > /path/to/your/independent/input-directory/results-recheck.json
cmp stages/2m/results.json /path/to/your/independent/input-directory/results-recheck.json
python3 -B stages/2m/test_probe.py -v
```

If the exact C shell package is unavailable from the signed Ubuntu package index, stop this reproduction rather than substitute an unverified binary. The script creates and removes its own temporary work directory. The complete experiment reran with identical result bytes and all 14 offline tests passed.

## Stopping point

The genuine template result narrows a static ambiguity; it does not demonstrate actual O3 build selection or runtime execution. For Q81A or Q18, the next admissible input is an existing, authorized, read-only target-build record: public board designation, pinned source revisions and actual defconfig/profile identity, effective architecture/platform/machine settings, a generated file list or compiler database, and relevant option/macro booleans with provenance. The generic template or the synthetic fixture must not substitute for a target artifact. The [upstream Linux requirements](https://github.com/UniXNU/UniXNU/blob/bd69c18a676cbd106c6b0ec2ca0903cbbac884a1/docs/guide/requirements.md#linux) require a special patched Clang/Mach-O toolchain beyond ordinary Ubuntu packages; it was not installed or invoked here. No target executable, boot file or real device interaction was produced. Runtime reachability remains unknown; only existing separately authorized read-only records should be considered.

Original analysis, code and factual summaries retain the [project license](../../LICENSE). Third-party inputs are not copied into this repository and retain their upstream licenses.
