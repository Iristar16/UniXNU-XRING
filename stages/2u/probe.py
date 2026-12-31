"""Verify an existing compiler using synthetic stdin only. No linking or execution."""
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile


def check(ok, label):
    if not ok:
        raise ValueError(label)


def header(data):
    if len(data) < 32:
        return False
    magic, cpu, subtype, kind, count, size = struct.unpack_from("<6I", data)
    return (magic == 0xfeedfacf and cpu == 0x100000c and subtype & 0xffffff == 2
            and kind == 1 and 0 < count * 8 <= size <= len(data) - 32)


def probe(exe):
    with exe.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    version = subprocess.check_output([exe, "--version"], text=True, timeout=15)
    match = re.search(r"clang version ([0-9.]+(?:git)?)\b", version)
    check(match, "version")
    target = "arm64e-apple-macos26.0"
    with tempfile.TemporaryDirectory() as temp:
        exits = []

        def run(source, flags, expected=0):
            p = subprocess.run([exe, "-target", target, "-x", "c", "-std=c11", "-ffreestanding",
                                "-nostdinc", "-Werror", *flags, "-"], input=source.encode(),
                               cwd=temp, capture_output=True, timeout=30)
            exits.append(p.returncode)
            check(p.returncode == expected, "unexpected compiler exit")
            return p

        queries = """__has_attribute(xnu_usage_semantics)
__has_builtin(__builtin_xnu_type_signature)
__has_builtin(__builtin_xnu_type_summary)
__has_builtin(__builtin_xnu_types_compatible)
"""
        check(run(queries, ["-E", "-P"]).stdout.split() == [b"1"] * 4, "features")
        declaration = 'typedef unsigned int Word __attribute__((xnu_usage_semantics("data")));\n'
        source = declaration + """
struct Pair { Word left, right; };
_Static_assert(__builtin_xnu_types_compatible(Word, Word), "equal");
const char *describe(void) { return __builtin_xnu_type_signature(struct Pair); }
unsigned long classify(void) { return __builtin_xnu_type_summary(struct Pair); }
"""
        run(source, ["-c", "-o", "pair.o"])
        raw = (Path(temp) / "pair.o").read_bytes()
        check(header(raw), "Mach-O")
        bad = run(declaration.replace('"data"', '"bogus"'), ["-fsyntax-only"], 1)
        check(b"invalid type signature semantic kind" in bad.stderr, "wrong diagnostic")
        check(not header(raw[:31]), "truncation")
        for offset, value in [(4, 0x1000007), (8, 0), (12, 2), (20, len(raw))]:
            changed = bytearray(raw)
            struct.pack_into("<I", changed, offset, value)
            check(not header(changed), "mutated header")
        return dict(version=match[1], compiler_sha256=digest, target=target, exits=exits,
                    features=4, object_bytes=len(raw), object_sha256=hashlib.sha256(raw).hexdigest(),
                    format="Mach-O arm64e MH_OBJECT", rejected_headers=5)


if __name__ == "__main__":
    print(json.dumps(probe(Path(sys.argv[1]).resolve()), indent=2))
