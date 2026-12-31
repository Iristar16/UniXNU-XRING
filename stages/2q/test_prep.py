"""Offline checks using original fixtures, local Git plumbing and pinned evidence."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from check_patch import PINS, REV, oid, patch_spec
from tree_check import STAMP, restore_stamp, tree_id, verify_tree


class Preparation(unittest.TestCase):
    def test_blob(self):
        for data in (b"", b"abc\n", bytes(range(256))):
            self.assertEqual(oid(data), subprocess.check_output(
                ["git", "hash-object", "--stdin"], input=data).decode().strip())

    def test_tree(self):
        # Git sorts directories with a trailing slash. The file shares a prefix.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "demo").mkdir()
            (root / "demo/a").write_bytes(b"abc\n")
            (root / "demo.txt").write_bytes(b"")
            (root / "z").symlink_to("demo/a")
            (root / "tool").write_bytes(b"xyz")
            (root / "tool").chmod(0o755)
            child = self.git_tree(["100644 blob " + oid(b"abc\n") + "\ta"])
            expected = self.git_tree(["100644 blob " + oid(b"") + "\tdemo.txt",
                                      "040000 tree " + child + "\tdemo",
                                      "100755 blob " + oid(b"xyz") + "\ttool",
                                      "120000 blob " + oid(b"demo/a") + "\tz"])
            self.assertEqual(tree_id(root), expected)
            (root / "tool").chmod(0o644)
            self.assertNotEqual(tree_id(root), expected)

    @staticmethod
    def git_tree(rows):
        data = b""
        for line in rows:
            meta, name = line.split("\t")
            mode, _, value = meta.split()
            data += mode.lstrip("0").encode() + b" " + name.encode() + b"\0" + bytes.fromhex(value)
        return subprocess.check_output(["git", "hash-object", "-t", "tree", "--stdin"],
                                       input=data).decode().strip()

    def test_wrong_tree(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "tree mismatch"):
            verify_tree(Path(tmp))

    def test_wrong_stamp(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / STAMP
            target.parent.mkdir(parents=True)
            target.write_text("node: " + REV + "\n")
            with self.assertRaisesRegex(ValueError, "metadata source"):
                restore_stamp(Path(tmp), b"not the pinned file")
            self.assertEqual(target.read_text(), "node: " + REV + "\n")

    def test_wrong_patch(self):
        with self.assertRaisesRegex(ValueError, "patch identity"):
            patch_spec(b"not the pinned patch")

    def test_seven_unique_inputs(self):
        self.assertEqual(len(set(PINS["llvm"]["files"].values())), 7)


if __name__ == "__main__":
    unittest.main()
