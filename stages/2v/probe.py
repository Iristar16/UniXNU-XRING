"""Extract a synthetic Mach-O archive member into an unexecuted user library."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile


def require(ok, label):
    if not ok:
        raise ValueError(label)


def probe(cc):
    with cc.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    prior = Path(__file__).resolve().parents[1] / "2u/checks.json"
    require(digest == json.loads(prior.read_bytes())["probe"]["compiler_sha256"], "compiler identity")
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args, code="", status=0):
            p = subprocess.run(args, cwd=tmp, input=code, capture_output=True, text=True, timeout=30)
            require(p.returncode == status, "unexpected exit")
            return p.stderr if status else p.stdout

        versions = {}
        for tool in ("llvm-ar", "llvm-ranlib", "llvm-nm", "llvm-readobj", "llvm-objdump",
                     "llvm-lipo", "llvm-otool", "llvm-libtool-darwin", "ld64.lld"):
            name = tool + "-18"
            match = re.search(r"\b18\.\d+\.\d+\b", run(name, "--version"))
            require(match, name)
            versions[tool] = match[0]
        missing = [name for name in ("ld64", "libtool", "otool", "lipo", "mig", "migcom",
                                     "iig", "xcrun", "xnu-host-cc", "lzfse") if not shutil.which(name)]
        for name, source in {
            "use": "extern int twice(int); int demo(void){return twice(3);}",
            "provider": "int twice(int n){return n+n;}",
            "unused": "int unused(void){return 8;}",
        }.items():
            run(cc, "-target", "arm64-apple-macos13.0", "-nostdinc", "-ffreestanding",
                "-x", "c", "-c", "-", "-o", name + ".o", code=source)
        run("llvm-ar-18", "--format=darwin", "rcsD", "libpair.a", "unused.o", "provider.o")
        run("llvm-ranlib-18", "-D", "libpair.a")
        members = run("llvm-ar-18", "t", "libpair.a").splitlines()
        require(members == ["unused.o", "provider.o"], "members")
        nm = "llvm-nm-18"
        require("_twice" in run(nm, "-u", "use.o"), "input reference")
        require("_twice" in run(nm, "--defined-only", "libpair.a"), "archive definition")
        link = ["ld64.lld-18", "-arch", "arm64", "-platform_version", "macos", "13.0", "13.0",
                "-dylib", "use.o"]
        err = run(*link, "-o", "bad.dylib", status=1)
        require("undefined symbol" in err and "_twice" in err, "missing provider diagnostic")
        run(*link, "libpair.a", "-o", "demo.dylib")
        names = set(run(nm, "--defined-only", "-j", "demo.dylib").splitlines())
        require({"_twice", "_demo"} <= names and "_unused" not in names, "member selection")
        require(not run(nm, "-u", "demo.dylib").strip(), "unresolved")
        raw = (Path(tmp) / "demo.dylib").read_bytes()
        magic, cpu, _, kind = struct.unpack_from("<4I", raw)
        require((magic, cpu, kind) == (0xfeedfacf, 0x100000c, 6), "Mach-O dylib")
        return dict(versions=versions, absent_on_path=missing, members=members, link_exits=[1, 0],
                    format="arm64 MH_DYLIB", defined=["_demo", "_twice"], unused_extracted=False,
                    unresolved=0, executed=False)


if __name__ == "__main__":
    print(json.dumps(probe(Path(sys.argv[1]).resolve()), indent=2))
