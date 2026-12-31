"""Capture directory IDs from one read-only traversal of an extracted LLVM archive."""
import json
import os
from pathlib import Path
import stat
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2q"))
import tree_check as tc


def entries(root, ids, parent="."):
    result = {}
    for item in (root / parent).iterdir():
        mode = item.lstat().st_mode
        if stat.S_ISDIR(mode):
            pair = "040000", ids[item.relative_to(root).as_posix()]
        elif stat.S_ISLNK(mode):
            pair = "120000", tc.oid(os.readlink(os.fsencode(item)))
        elif stat.S_ISREG(mode):
            pair = ("100755" if mode & stat.S_IXUSR else "100644"), tc.oid(item.read_bytes())
        else:
            raise ValueError("unexpected entry")
        result[item.name] = pair
    return result


def scan(root, listing, output):
    if listing["truncated"] or listing["sha"] != tc.PINS["llvm"]["tree"]:
        raise ValueError("reference")
    ids = {}
    original = tc.tree_id

    def record(path):
        value = original(path)
        ids[path.relative_to(root).as_posix()] = value
        return value

    with patch.object(tc, "tree_id", record):
        actual = record(root)
    with output.open("x") as f:
        json.dump(ids, f, sort_keys=True)
    expected = {e["path"]: (e["mode"], e["sha"]) for e in listing["tree"]}
    local = entries(root, ids)
    print("root", actual, "expected", listing["sha"], "directories", len(ids))
    for name in sorted(expected.keys() | local.keys()):
        if expected.get(name) != local.get(name):
            print(name, expected.get(name), local.get(name))
    if actual != listing["sha"] or expected != local:
        raise SystemExit(1)


if __name__ == "__main__":
    src, reference, dest = map(Path, sys.argv[1:])
    scan(src, json.loads(reference.read_bytes()), dest)
