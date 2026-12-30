"""Independent expectations for the 2H selectors and four-row matrix."""
import itertools
import json
import tempfile
import unittest
from pathlib import Path

import pages as p


class Configuration(unittest.TestCase):
    def test_precedence(self):
        self.assertEqual(p.select(["n", "y"], 4096), 16384)
        self.assertEqual(p.select(["y", "n"], 16384), 4096)
        self.assertEqual(p.select(["y", "unset"], 16384), 4096)

    def test_absence(self):
        self.assertEqual(p.select([]), 4096)
        self.assertEqual(p.select([], 16384), 16384)
        self.assertRaises(ValueError, p.select, None, 16384)

    def test_outside_model(self):
        for value in (0, 1, "0", "1", '"0"', "Y", False, None):
            self.assertRaises(ValueError, p.select, [value])
        for value in (16, 65536, 4096.0, "16384", True):
            self.assertRaises(ValueError, p.select, [], value)

    def test_flag_consistency(self):
        self.assertTrue(p.consistent(4096, 12, 12, 4096, 4096))
        self.assertTrue(p.consistent(16384, 14, 14, 16384, 16384))
        self.assertFalse(p.consistent(16384, 14, 12, 16384, 16384))
        self.assertFalse(p.consistent(16384, 14, 14, 4096, 4096))
        self.assertFalse(p.consistent(4096, 12, 12, 4096, 16384))

    def test_mixed_guard_truth_table(self):
        accepted = [bits for bits in itertools.product([False, True], repeat=3)
                    if p.mixed_guards(*bits)]
        self.assertEqual(len(accepted), 5)
        self.assertEqual([bits for bits in accepted if bits[0]], [(True, True, False)])
        self.assertRaises(ValueError, p.mixed_guards, True, None, False)

    def test_base_boundary(self):
        for memory, expected in ((1073741823, 4096), (1073741824, 4096), (1073741825, 16384)):
            self.assertEqual(p.advertised(4096, False, memory), expected)
            self.assertEqual(p.advertised(16384, False, memory), 16384)
        self.assertIsNone(p.advertised(4096, False))

    def test_native_abi(self):
        for memory in (None, 1 << 30, 1 << 33):
            self.assertEqual(p.advertised(4096, True, memory), 4096)
            self.assertEqual(p.advertised(16384, True, memory), 16384)

    def test_units_and_bounds(self):
        for value in (-1, 1 << 64, "8 GiB", True, 1.5):
            self.assertRaises(ValueError, p.advertised, 4096, True, value)
        self.assertRaises(ValueError, p.verdict, 4096, 14, "base")
        self.assertRaises(ValueError, p.verdict, 65536, 4096, "O3")

    def test_placement_cannot_identify_granule(self):
        address = 0x24000
        self.assertEqual(address & 0x3fff, 0)
        self.assertEqual([g for g in p.SIZES if address % g == 0], [4096, 16384])

    def test_no_runtime_inference(self):
        for evidence in ("virt", "Q18-proxy", "DTB", "UEFI"):
            self.assertRaises(ValueError, p.verdict, 4096, 4096, evidence)
        self.assertRaises(ValueError, p.verdict, 4096, 4096, "O3", 512 << 20)
        self.assertRaises(ValueError, p.verdict, 16384, 16384, "O3", 8 << 30)

    def test_four_pairs(self):
        data = p.matrix()
        self.assertEqual(data, json.loads((p.HERE / "matrix.json").read_bytes()))
        self.assertEqual(set(data["boards"]), {"Q18", "Q81A"})
        self.assertEqual(len(set(data["boards"].values())), 2)
        self.assertFalse(data["handoff_allowed"])
        self.assertEqual(data["hardware_tested"], [])
        rows = data["rows"]
        self.assertEqual([(r["hw"], r["vm"]) for r in rows],
                         [(4096, 4096), (4096, 16384), (16384, 4096), (16384, 16384)])
        for key, expected in {
            "units": [1, 4, None, 1],
            "base_at_1GiB": [True, False, False, True],
            "base_above_1GiB": [False, True, False, True],
            "base_unknown_memory": [None, None, False, True],
            "native": [True, False, False, True],
            "O3": [None, None, False, None],
        }.items():
            for row, want in zip(rows, expected, strict=True):
                self.assertIs(type(row[key]), type(want))
                self.assertEqual(row[key], want)

    def test_input_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "changed.json"
            for src, digest in ((p.HERE / "sources.json", p.PINS),
                                (p.HERE.parent / "evidence/geometry.json", p.GEOMETRY)):
                path.write_bytes(src.read_bytes() + b" ")
                self.assertRaises(ValueError, p.checked, path, digest)


if __name__ == "__main__":
    unittest.main()
