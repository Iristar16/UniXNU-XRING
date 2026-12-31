#!/usr/bin/env python3
"""Verify the pinned public Libc feature generator alone; not an SDK or target test."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import tempfile

PIN = "71bbe350ab79eef58113991d817ccc6165061a64"
INPUTS = {
    "Platforms/macosx/Makefile.inc": "32dd4bba0fdc520f243ac3acb54425b97600f85f",
    "Platforms/driverkit/Makefile.inc": "8f827c3815f055c7c83c250e476c923ce4af7cc9",
    "Platforms/iphoneos/Makefile.inc": "16cfa88d81058159a66b6f41035306ee94611407",
    "include/sys/cdefs.h": "b6c7681d1b34b7428be6b4d310d2aebc383e402f",
    "xcodescripts/generate_features.pl": "855f5774b74fcb6962e43317cd19e89147392dac",
    "APPLE_LICENSE": "fe81a60cae982c042a69f97623b427666c455093"
}
PLATFORMS = ("macosx", "iphoneos", "driverkit")
MACROS = ("__DARWIN_ONLY_VERS_1050", "__DARWIN_ONLY_UNIX_CONFORMANCE", "__DARWIN_ONLY_64_BIT_INO_T")

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + bytes([0]) + data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path, help="local copy of pinned Apple Libc source")
    source = parser.parse_args().source.resolve(strict=True)
    for name, expected in INPUTS.items():
        if blob_sha((source / name).read_bytes()) != expected:
            raise SystemExit("source mismatch: " + name)
    for platform in PLATFORMS:
        if (source / "Platforms" / platform / "Makefile.arm64.inc").exists():
            raise SystemExit("unexpected architecture override: " + platform)
    def generate(platform, dest):
        env = {"PATH": "/usr/bin:/bin", "ARCHS": "arm64", "VARIANT_PLATFORM_NAME": platform,
               "SRCROOT": str(source), "DERIVED_FILES_DIR": str(dest)}
        p = subprocess.run(["perl", str(source / "xcodescripts/generate_features.pl")],
                           env=env, capture_output=True, timeout=15)
        return p.returncode, dest / "arm64/libc-features.h"
    out = {"scope": "official generator with explicit platform and arm64 configuration; host GCC macro fixtures only, no target SDK or target compilation", "platforms": []}
    with tempfile.TemporaryDirectory() as work:
        work = pathlib.Path(work)
        for platform in PLATFORMS:
            rc, h = generate(platform, work / platform)
            rc2, h2 = generate(platform, work / (platform + "-repeat"))
            assert rc == rc2 == 0 and h.read_bytes() == h2.read_bytes()
            fixtures = {}
            def check(name, arch, values):
                argv = ["gcc", "-E", "-P", "-x", "c", "-undef", "-D" + arch]
                argv += [f"-D{k}={v}" for k, v in zip(MACROS, values)]
                result = subprocess.run(argv + [str(h)], capture_output=True, text=True, timeout=15)
                fixtures[name] = {"exit": result.returncode, "diagnostic": next(
                    (line.split("error:", 1)[-1].strip() for line in result.stderr.splitlines() if "error:" in line), "")}
            check("matching_macro_fixture", "__arm64__", [1, 1, 1])
            check("wrong_architecture_fixture", "__x86_64__", [1, 1, 1])
            for i, macro in enumerate(MACROS):
                values = [1, 1, 1]; values[i] = 0
                check("mismatch_" + macro, "__arm64__", values)
            assert fixtures["matching_macro_fixture"]["exit"] == 0
            assert all(value["exit"] != 0 for key, value in fixtures.items() if key != "matching_macro_fixture")
            data = h.read_bytes()
            out["platforms"].append({"platform": platform, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                                     "repeat_equal": True, "defines": [line.split()[1] for line in h.read_text().splitlines()
                                                                     if line.startswith("#define ")],
                                     "preprocessor_fixtures": fixtures})
        rc, h = generate("nonexistent-platform", work / "missing")
        assert rc != 0 and not h.exists()
        out.update(missing_platform_exit=rc, missing_platform_output_exists=h.exists())
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
