"""Post-build, header-free frontend checks. Never link or execute the resulting object."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

from check_patch import require


def verify(compiler):
    front = [str(compiler.resolve()), "-target", "arm64e-apple-macos26.0", "-x", "c", "-std=c11",
             "-ffreestanding", "-nostdinc", "-Werror"]
    traits = ["__builtin_xnu_type_summary", "__builtin_xnu_type_signature", "__builtin_xnu_types_compatible"]
    queries = ["__has_builtin(" + s + ")" for s in traits] + ["__has_attribute(xnu_usage_semantics)"]
    with tempfile.TemporaryDirectory() as root:
        def run(code, *args):
            return subprocess.run([*front, *args, "-"], input=code.encode(), cwd=root, capture_output=True,
                                  timeout=45)

        probe = run("\n".join(queries) + "\n", "-E", "-P")
        require(probe.returncode == 0 and probe.stdout.split() == [b"1"] * 4, "feature gate")
        source = """
typedef unsigned long Count __attribute__((xnu_usage_semantics("data")));
struct Example { Count value; };
_Static_assert(__builtin_xnu_types_compatible(Count, Count), "same");
_Static_assert(!__builtin_xnu_types_compatible(void, Count), "different");
const char *shape(void) { return __builtin_xnu_type_signature(struct Example); }
unsigned long summary(void) { return __builtin_xnu_type_summary(struct Example); }
"""
        result = run(source, "-c", "-o", "sample.o")
        require(result.returncode == 0, "ordinary object compilation")
        raw = (Path(root) / "sample.o").read_bytes()
        require(len(raw) >= 32 and struct.unpack_from("<II", raw) == (0xfeedfacf, 0x100000c)
                and struct.unpack_from("<I", raw, 12)[0] == 1, "Mach-O type")
        bad = run('typedef int Bad __attribute__((xnu_usage_semantics("invalid")));\n', "-fsyntax-only")
        require(bad.returncode == 1 and b"invalid type signature semantic kind" in bad.stderr,
                "attribute counterexample")
        print("four features present, relocatable object accepted, invalid attribute rejected")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("compiler", type=Path)
    verify(cli.parse_args().compiler)
