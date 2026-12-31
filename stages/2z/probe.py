"""Generate temporary text from a synthetic interface. Do not compile generated C."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

spec = """subsystem Toy 81000;
type mach_port_t = MACH_MSG_TYPE_COPY_SEND;
type word_t = MACH_MSG_TYPE_INTEGER_32;
routine Sum(requestport channel: mach_port_t; in left: word_t; in right: word_t; out total: word_t);
"""


def check(ok, label):
    if not ok:
        raise ValueError(label)


def probe(host):
    cc = Path(subprocess.check_output(["llvm-config", "--bindir"], text=True).strip()) / "clang"
    generator = host / "libexec/migcom"
    version = subprocess.check_output([generator, "-version"], text=True).strip()
    check(version == "bootstrap_cmds-138", "version")
    for text, status in [(spec, 0), (spec.replace("right: word_t", "right: missing_t"), 1)]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Toy.defs").write_text(text)
            env = dict(PATH=os.defpath, LC_ALL="C", TMPDIR=tmp, MIGCC=str(cc), MIGCOM=str(generator))
            result = subprocess.run(["bash", host / "bin/mig", "-arch", "arm64",
                                     "-target", "arm64-apple-macos13.0", "Toy.defs"],
                                    cwd=root, env=env, capture_output=True, text=True, timeout=15)
            check(result.returncode == status, "exit " + str(result.returncode))
            if status:
                check("missing_t" in result.stderr, "missing type diagnostic")
            else:
                header, user, server = [(root / name).read_text()
                                        for name in ("Toy.h", "ToyUser.c", "ToyServer.c")]
                check(all(value in header for value in ("Sum", "left", "right", "total")), "parameters")
                check(all("81000" in s and "Sum" in s for s in (user, server)), "message")
            print(version, "expected exit", status)


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve())
