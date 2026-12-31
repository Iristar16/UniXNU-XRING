# 2R · LLVM archive range check

[简体中文](README.md) · **English** · [Stage index](../README.en.md)

[2Q](../2q/README.en.md) retained 255290861 bytes. After checking the gzip signature and the top directory against the pinned revision, we used curl 8.5.0 to request `Range: bytes=255290861-255290861` from [the same official archive](https://codeload.github.com/llvm/llvm-project/tar.gz/58c46bae21181fb4240cf964461bea738d96d50e), targeting the next byte. The client limit was 1 byte. The response was HTTP 200 without `Content-Range`. curl hit the size limit after 1 byte and exited 63. The original file was untouched.

Only a successful HTTP 206 response with matching bounds, a consistent total length and the expected byte count would qualify for further archive identity checks. This response failed that test. The observation applies only to this request. We started 1 full transfer into a separate file with HTTP 200, a 3600-second limit and 0 retries.

The new archive contained 280629267 bytes. curl and `gzip -t llvm.tar.gz` both exited 0. The old file had the same SHA-256 before and after transfer. The recorded digest identifies this download. Source identity requires restoring archive metadata and comparing the computed Git root tree with the pinned commit using the [2Q configuration script](../2q/prepare.py).

**Stop point**　In the isolated workspace, `python3 -B prepare.py` computed a tree that differed from the expected root `90f2288`. It reported `source tree mismatch` and exited 1. All 41 top-level entry names matched the official listing. The checker prints the full tree ID only on success, so the observed value was not recorded. The cause is unknown. This result alone cannot establish download corruption. No patch, CMake, Ninja or compilation step ran. The retained copy allows a read-only comparison of top-level Git IDs and modes to locate the first difference.

Run `python3 -B check_range.py -v` here to replay the [sanitized record](probe.json) and [decision logic](check_range.py) following `/potato-verify`. The 2 tests passed with exit 0, covering the measured response, 1 synthetic positive and 7 synthetic negatives. Replay is offline, never joins files and does not validate a compiler.
