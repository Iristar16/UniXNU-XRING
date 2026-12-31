"""Archive-only controls. No SDK, linker or target execution."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def check(ok):
    if not ok:
        raise ValueError("archive evidence mismatch")


def probe(cc, build):
    stages = Path(__file__).resolve().parents[1]
    pins = json.loads((stages / "2x/checks.json").read_bytes())["sha256"]
    ar = build / "ar/ar"
    nm, lib, index = (build / "misc" / name for name in ("nm", "libtool", "ranlib"))
    for tool in (ar, nm, lib, index, cc):
        expected = pins[tool.name] if tool != cc else json.loads(
            (stages / "2u/checks.json").read_bytes())["probe"]["compiler_sha256"]
        with tool.open("rb") as data:
            check(hashlib.file_digest(data, "sha256").hexdigest() == expected)

    with tempfile.TemporaryDirectory() as tmp:
        def run(*args, source=b""):
            return subprocess.check_output(args, cwd=tmp, input=source, timeout=20)

        for name in ("first", "second"):
            run(cc, "-target", "arm64-apple-macos13.0", "-x", "c", "-ffreestanding",
                "-nostdinc", "-c", "-", "-o", name + ".o",
                source=f"int {name}(void) {{ return 7; }}".encode())
        for members in (["first.o", "second.o"], ["second.o", "first.o"], ["first.o"]):
            archive = "".join(members) + ".a"
            run(lib, "-static", "-o", archive, *members)
            run(index, archive)
            check(run(ar, "-t", archive).decode().splitlines() == ["__.SYMDEF SORTED", *members])
            symbols = run(nm, "-gj", archive).splitlines()
            check(symbols.count(b"_first") == 1)
            check(symbols.count(b"_second") == int("second.o" in members))
            for item in members:
                check(run(ar, "-p", archive, item) == (Path(tmp) / item).read_bytes())
            print(members, "verified")


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
