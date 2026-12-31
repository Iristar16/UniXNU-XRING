"""Compare two host linkers without executing any target output."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

stages = Path(__file__).resolve().parents[1]


def record(stage):
    return json.loads((stages / stage / "checks.json").read_bytes())


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def probe(cc, old, new, root):
    def run(*args, data=None):
        return subprocess.run(args, input=data, text=True, cwd=root, capture_output=True,
                              timeout=20, env=dict(PATH=os.defpath, LC_ALL="C", TMPDIR=str(root)))

    check(digest(cc) == record("2u")["probe"]["compiler_sha256"], "compiler")
    check(digest(old) == record("2x")["sha256"]["ld"], "original")
    print("new digest", digest(new))
    deps = run("ldd", new)
    libs = [line.split()[2] for line in deps.stdout.splitlines() if "libtapi.so.17 =>" in line]
    check(deps.returncode == 0 and len(libs) == 1 and digest(Path(libs[0])) ==
          record("3i")["lib_sha256"], "runtime TAPI")
    for ld in (old, new):
        v = run(ld, "-v")
        check(v.returncode == 0 and "956.6" in v.stdout + v.stderr, "ld64")
    r = run(cc, "-target", "arm64-apple-macos13.0", "-ffreestanding", "-nostdinc",
            "-x", "c", "-c", "-", "-o", "toy.o",
            data="extern int toy_add(int,int); int demo(void){return toy_add(1,2);}")
    check(r.returncode == 0, "compile")
    stub = runpy.run_path(str(stages / "3h/probe.py"))["stub"]
    cases = [
        ("original", old, stub),
        ("valid", new, stub),
        ("arch", new, stub.replace("arm64-macos", "x86_64-macos").replace(
            "x86_64-macos, x86_64-macos", "x86_64-macos")),
        ("absent", new, stub.replace("_toy_add", "_toy_mul")),
        ("slice", new, stub.replace("_toy_add", "_toy_mul").replace("_toy_sub", "_toy_add")),
    ]
    for label, ld, text in cases:
        (root / "Toy.tbd").write_text(text)
        r = run(ld, "-arch", "arm64", "-platform_version", "macos", "13.0", "13.0",
                "-dylib", "toy.o", "Toy.tbd", "-o", label + ".dylib")
        err = r.stderr
        print(label, r.returncode)
        check(r.returncode == (0 if label == "valid" else 1), label)
        if label == "valid":
            deps = run("llvm-objdump-18", "--macho", "--dylibs-used", "valid.dylib")
            symbols = run("llvm-nm-18", "-m", "valid.dylib")
            check("ignoring file" not in err and deps.returncode == symbols.returncode == 0 and
                  "@rpath/libToySums.dylib" in deps.stdout and
                  any("_toy_add" in line and "from libToySums" in line
                      for line in symbols.stdout.splitlines()), label)
        else:
            check("Undefined symbols" in err and "_toy_add" in err, label)
            check(("unsupported file format" in err) == (label == "original"), label)
            check(("ignoring file" in err) == (label in ("original", "arch")), label)
            check(("missing required architecture arm64" in err) == (label == "arch"), label)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        probe(*(Path(p).resolve() for p in sys.argv[1:]), Path(folder))
