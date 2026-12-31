"""One syntax pass per synthetic user unit. Exit nonzero for incomplete inputs."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

stages = Path(__file__).resolve().parents[1]


def record(stage):
    return json.loads((stages / stage / "checks.json").read_bytes())


def pin(path, expected):
    with path.open("rb") as data:
        if hashlib.file_digest(data, "sha256").hexdigest() != expected:
            raise ValueError(path.name)


def probe(cc, mig, iig, headers, root):
    env = dict(PATH=os.defpath, LC_ALL="C", TMPDIR=str(root))

    def run(*args, required=True):
        return subprocess.run(args, cwd=root, env=env, text=True, capture_output=True,
                              timeout=20, check=required)

    host = Path(run("llvm-config", "--bindir").stdout.strip()) / "clang"
    pins = record("3e")["pins"]
    pin(host, pins["host"])
    pin(cc, record("2u")["probe"]["compiler_sha256"])
    pin(mig / "bin/mig", pins["mig"])
    pin(mig / "libexec/migcom", record("2z")["migcom_sha256"])
    pin(iig, record("3a")["binary_sha256"])
    env.update(MIGCC=str(host), MIGCOM=str(mig / "libexec/migcom"))
    target = record("2z")["explicit_target"]
    (root / "Toy.defs").write_text(runpy.run_path(str(stages / "2z/probe.py"))["spec"])
    run("bash", mig / "bin/mig", "-arch", "arm64", "-target", target, "Toy.defs")
    (root / "Math.iig").write_text("""#if !defined(__APPLE__) || !defined(__aarch64__)
#error unexpected target
#endif
class Math {
public:
 virtual int Sum(int left, int right) __attribute__((annotate("remote")));
};
""")
    run(iig, "--def", "Math.iig", "--header", "Math.h", "--impl", "Math.cpp",
        "--log", "info", "--", "-x", "c++", "-std=c++17")
    builtin = Path(run(cc, "-print-resource-dir").stdout.strip()) / "include"
    roots = [root, headers, headers / "foreign", builtin]
    if not all(p.is_dir() for p in roots):
        raise ValueError("missing include root")
    blocked = False
    for unit, header, marker, std in (("ToyUser.c", "Toy.h", "Sum", "c11"),
                                      ("Math.cpp", "Math.h", "Sum_Invoke", "c++17")):
        source = (root / unit).read_text()
        if marker not in source:
            raise ValueError(unit)
        text = source + "\n" + (root / header).read_text()
        names = set(re.findall(r'^\s*#\s*include\s*[<"]([^>"]+)', text, re.M))
        absent = sorted(n for n in names if not any((p / n).is_file() for p in roots))
        result = run(cc, "-target", target, "-std=" + std, "-nostdinc", "-I", headers,
                     "-I", headers / "foreign", "-isystem", builtin, "-Werror",
                     "-fsyntax-only", "-H", unit, required=False)
        blocked |= result.returncode != 0
        print(unit, "exit", result.returncode, "literal", sorted(names), "absent", absent)
        for line in result.stderr.splitlines():
            if "error:" in line:
                print(line.split("error:", 1)[1].strip())
    return int(blocked)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sys.exit(probe(*(Path(arg).resolve() for arg in sys.argv[1:]), Path(tmp)))
