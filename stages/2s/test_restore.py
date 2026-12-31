"""Reject wrong inputs, wrong outputs and links before editing even one file."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from restore import normalize


def blob(data):
    return subprocess.check_output(["git", "hash-object", "--stdin"], input=data).decode().strip()


class TestRestore(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.raw = b"one\r\ntwo\r\n"
        self.file = self.root / "example"
        self.file.write_bytes(self.raw)
        self.pair = [blob(self.raw), blob(b"one\ntwo\n")]
        self.pins = {"example": self.pair}

    def test_only_listed(self):
        other = self.root / "other"
        other.write_bytes(self.raw)
        normalize(self.root, self.pins)
        self.assertEqual(self.file.read_bytes(), b"one\ntwo\n")
        self.assertEqual(other.read_bytes(), self.raw)

    def test_changed_bytes(self):
        self.file.write_bytes(self.raw + b"!")
        with self.assertRaises(ValueError):
            normalize(self.root, self.pins)
        self.assertEqual(self.file.read_bytes(), self.raw + b"!")

    def test_bad_target_stops_batch(self):
        (self.root / "second").write_bytes(self.raw)
        self.pins["second"] = [self.pair[0], blob(b"wrong\n")]
        with self.assertRaises(ValueError):
            normalize(self.root, self.pins)
        self.assertEqual(self.file.read_bytes(), self.raw)

    def test_link(self):
        (self.root / "link").symlink_to("example")
        with self.assertRaises(ValueError):
            normalize(self.root, {"link": self.pair})
        self.assertEqual(self.file.read_bytes(), self.raw)


if __name__ == "__main__":
    unittest.main()
