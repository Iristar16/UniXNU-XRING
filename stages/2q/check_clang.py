"""Verify the complete clang subtree independently from other LLVM projects."""
import argparse
from pathlib import Path
import tarfile
import tempfile

from check_patch import REV, require
from tree_check import restore_stamp, tree_id

CLANG_TREE = "8c582c81cf8cd555b58abaf5f59fec852acbbe6a"


def check(archive, metadata):
    prefix = "llvm-project-" + REV
    subtree = prefix + "/clang/"
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / prefix
        seen = False
        with tarfile.open(archive, mode="r|gz") as src:
            for entry in src:
                if entry.name.startswith(subtree):
                    seen = True
                    src.extract(entry, temp, filter="data")
                elif seen:
                    break
        require(seen, "subtree missing")
        restore_stamp(root, metadata.read_bytes())
        actual = tree_id(root / "clang")
        require(actual == CLANG_TREE, "clang subtree mismatch")
        return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("metadata", type=Path)
    args = parser.parse_args()
    print(check(args.archive, args.metadata))
