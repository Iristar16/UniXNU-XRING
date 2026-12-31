"""Build a fresh canonical Git-content copy of the exact 2R archive. No compilation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from trace_tree import tc


def normalize(root, pins):
    changes = []
    for name, (before, after) in pins.items():
        path = root / name
        if (not path.is_relative_to(root) or path.resolve() != path or not path.is_file()
                or path.stat().st_nlink != 1 or path.stat().st_mode & 0o111):
            raise ValueError("unexpected path or mode")
        raw = path.read_bytes()
        clean = raw.replace(b"\r\n", b"\n")
        if tc.oid(raw) != before or tc.oid(clean) != after or clean.replace(b"\n", b"\r\n") != raw:
            raise ValueError("unexpected blob")
        changes.append((path, clean))
    for path, clean in changes:
        path.write_bytes(clean)


def restore(archive, stamp, dest):
    here = Path(__file__).resolve().parent
    record = json.loads((here.parent / "2r/probe.json").read_bytes())
    pins = json.loads((here / "blobs.json").read_bytes())
    if os.getuid() == 0 or len(pins) != 6 or record["revision"] != tc.REV:
        raise ValueError("user or revision")
    with archive.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != record["archive"]["sha256"]:
            raise ValueError("archive identity")
    dest.mkdir(mode=0o700, exist_ok=False)
    subprocess.run(["tar", "--no-same-owner", "-xzf", archive, "--strip-components=1",
                    "-C", dest, "llvm-project-" + tc.REV], check=True)
    tc.restore_stamp(dest, stamp.read_bytes())
    normalize(dest.resolve(), pins)
    print("verified", tc.verify_tree(dest))


if __name__ == "__main__":
    restore(*map(Path, sys.argv[1:]))
