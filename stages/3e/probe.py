"""Strict local snapshot check. Only synthetic data in temporary directories."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

stages = Path(__file__).resolve().parents[1]


def read(stage):
    return json.loads((stages / stage / "checks.json").read_bytes())


def require(ok, label):
    if not ok:
        raise SystemExit("FAIL " + label)


def probe(cc, build, mig, iig, codec, recipe, headers, tmp):
    def run(*args, data=b""):
        result = subprocess.run(args, cwd=tmp, input=data, capture_output=True, timeout=40)
        if result.returncode:
            raise SystemExit(f"FAIL {Path(args[0]).name} exit {result.returncode}")
        return result.stdout

    def pin(path, expected):
        require(path.is_file(), "missing " + path.name)
        with path.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == expected, "digest " + path.name)

    here = read("3e")
    prior = read("2u")["probe"]
    tools = read("2x")
    pins = here["pins"]
    pin(codec, read("3c")["binary_sha256"])
    pin(recipe, read("3d")["recipe_sha256"])
    pin(mig / "bin/mig", pins["mig"])
    pin(mig / "libexec/migcom", read("2z")["migcom_sha256"])
    pin(iig, read("3a")["binary_sha256"])
    ar = build / "ar/ar"
    nm, lib, index = (build / "misc" / n for n in ("nm", "libtool", "ranlib"))
    for tool in (ar, nm, lib, index):
        pin(tool, tools["sha256"][tool.name])
    for name in ("libmacho", "libstuff"):
        pin(build / name / ".libs" / (name + ".a"), pins[name])
    require((headers / "mach-o/arch.h").is_file(), "missing headers")
    host = Path(run("llvm-config", "--bindir").decode().strip()) / "clang"
    pin(host, pins["host"])
    pin(cc, prior["compiler_sha256"])
    for tool, version in ((cc, prior["version"]), (host, here["host_version"]),
                          (iig, read("3a")["version_banner"])):
        require(version.encode() in run(tool, "--version"), "version " + tool.name)
    banner = subprocess.run([lib, "-V"], cwd=tmp, capture_output=True, timeout=10)
    require(banner.returncode == 0 and ("cctools-" + tools["cctools"]).encode()
            in banner.stdout + banner.stderr, "libtool version")
    print("13 digests matched", flush=True)

    run(cc, "-target", "arm64-apple-macos13.0", "-ffreestanding", "-x", "c", "-c",
        "-", "-o", "sample.o", data=b"int sample_twice(int v){return v+v;}\n")
    obj = (tmp / "sample.o").read_bytes()
    require(obj[:8] == bytes.fromhex("cffaedfe0c000001") and
            int.from_bytes(obj[12:16], "little") == 1, "Mach-O object")
    run(lib, "-static", "-o", "toy.a", "sample.o")
    run(index, "toy.a")
    run(codec, "-encode", "-i", "toy.a", "-o", "packed")
    run(codec, "-decode", "-i", "packed", "-o", "back.a")
    archive = (tmp / "toy.a").read_bytes()
    require(archive.startswith(b"!<arch>\n") and (tmp / "back.a").read_bytes() == archive,
            "archive round trip")
    require(run(ar, "-t", "back.a").splitlines() == [b"__.SYMDEF SORTED", b"sample.o"], "index")
    require(run(ar, "-p", "back.a", "sample.o") == obj, "member")
    require(run(nm, "-gj", "back.a").splitlines() ==
            [b"", b"back.a(sample.o):", b"_sample_twice"], "member title and symbol")
    print("object archive packed", len(obj), len(archive), (tmp / "packed").stat().st_size, flush=True)
    for stage, args in (("2z", [mig]), ("3b", [iig]), ("3d", [recipe, headers, build])):
        print(stage, flush=True)
        print(run(sys.executable, "-B", stages / stage / "probe.py", *args).decode().strip())
    print("PASS synthetic pipeline only")


if __name__ == "__main__":
    require(len(sys.argv) == 8 and os.getuid() != 0, "need seven paths and non-root user")
    with tempfile.TemporaryDirectory() as folder:
        probe(*(Path(p).absolute() for p in sys.argv[1:]), Path(folder))
