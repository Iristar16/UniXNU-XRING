"""Verify a complete extracted LLVM tree before any patch or configuration step."""
import argparse
import hashlib
import os
from pathlib import Path
import stat

from check_patch import PINS, REV, oid, require

STAMP = Path("clang/bindings/python/.git_archival.txt")


def tree_id(root):
    """Reconstruct ordinary Git tree identities including executable bits and symlink targets."""
    parts = []
    for item in root.iterdir():
        name = os.fsencode(item.name)
        mode = item.lstat().st_mode
        if stat.S_ISDIR(mode):
            kind, value = b"40000", tree_id(item)
        elif stat.S_ISREG(mode):
            kind = b"100755" if mode & stat.S_IXUSR else b"100644"
            value = oid(item.read_bytes())
        elif stat.S_ISLNK(mode):
            kind, value = b"120000", oid(os.readlink(os.fsencode(item)))
        else:
            raise ValueError("unexpected filesystem entry")
        key = name + (b"/" if kind == b"40000" else b"")
        parts.append((key, kind + b" " + name + b"\0" + bytes.fromhex(value)))
    data = b"".join(record for _, record in sorted(parts))
    return hashlib.sha1(b"tree %d\0" % len(data) + data).hexdigest()


def restore_stamp(root, original):
    """Only for a fresh disposable extraction. Undo Git's export-subst on one pinned file."""
    require(oid(original) == PINS["llvm"]["archive_metadata_blob"], "metadata source")
    target = root / STAMP
    require(target.resolve() == root.resolve() / STAMP and target.is_file(), "metadata path")
    previous = target.read_bytes()
    if previous != original:
        require(previous.startswith(("node: " + REV + "\n").encode()), "archive revision")
        target.write_bytes(original)


def verify_tree(root):
    result = tree_id(root)
    require(result == PINS["llvm"]["tree"], "source tree mismatch")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--restore-stamp-from", type=Path)
    args = parser.parse_args()
    if args.restore_stamp_from:
        restore_stamp(args.root, args.restore_stamp_from.read_bytes())
    print(verify_tree(args.root))
