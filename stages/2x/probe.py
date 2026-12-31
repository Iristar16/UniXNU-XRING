"""Exercise local cctools binaries and ld64, never load the synthetic output."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def probe(cc, build):
    prior = Path(__file__).resolve().parents[1] / "2u/checks.json"
    with cc.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() ==
              json.loads(prior.read_bytes())["probe"]["compiler_sha256"], "compiler")
    ar, ld, misc = build / "ar/ar", build / "ld64/src/ld/ld", build / "misc"
    tools = [ar, ld] + [misc / name for name in ("libtool", "nm", "lipo", "ranlib")]
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args, source="", status=0):
            p = subprocess.run(args, cwd=tmp, input=source, text=True, capture_output=True,
                               env=dict(os.environ, LC_ALL="C"), timeout=30)
            check(p.returncode == status, Path(args[0]).name + " exit " + str(p.returncode))
            return p.stdout + p.stderr

        check("cctools-1030.6.3" in run(misc / "libtool", "-V"), "cctools")
        check("956.6" in run(ld, "-v"), "ld version")
        for name, code in {"use": "extern int twice(int); int demo(void){return twice(3);}",
                           "extra": "int extra(void){return 17;}",
                           "impl": "int twice(int x){return x+x;}"}.items():
            run(cc, "-target", "arm64-apple-macos13.0", "-ffreestanding", "-nostdinc",
                "-x", "c", "-c", "-", "-o", name + ".o", source=code)
        run(misc / "libtool", "-static", "-o", "pair.a", "extra.o", "impl.o")
        run(misc / "ranlib", "pair.a")
        names = run(ar, "-t", "pair.a").splitlines()
        check("extra.o" in names and "impl.o" in names, "members")
        check("arm64" in run(misc / "lipo", "-info", "pair.a"), "archive architecture")
        symbols = set(run(misc / "nm", "-gj", "pair.a").splitlines())
        check({"_twice", "_extra"} <= symbols, "archive symbols")
        check("_twice" in run(misc / "nm", "-u", "use.o"), "reference")
        link = [ld, "-arch", "arm64", "-platform_version", "macos", "13.0", "13.0",
                "-dylib", "use.o"]
        err = run(*link, "-o", "bad.dylib", status=1)
        check("_twice" in err and "undefined" in err.lower(), "wrong diagnostic")
        # Reproduce the observed dependency failure in the SDK-free environment.
        err = run(*link, "pair.a", "-o", "demo.dylib", status=1)
        check("must link with libSystem.dylib" in err and "_twice" not in err, "dependency diagnostic")
        print("archive verified, dylib blocked by missing libSystem")
        return {item.name: hashlib.sha256(item.read_bytes()).hexdigest() for item in tools}


if __name__ == "__main__":
    print(json.dumps(probe(*[Path(arg).resolve() for arg in sys.argv[1:]]), indent=2))
