"""No network, target binaries, device operations or source archive required."""
import unittest
import review as r
from scan import inventory


class Trace(unittest.TestCase):
    def test_static(self):
        g = 1 << 30
        self.assertEqual(r.report(), dict(sum_false_positive=3*g//2, sum_false_negative=3*g//2,
                                          span_false_positive=115*g//2, bd_zero_guard_if_called=True,
                                          runtime_ownership=None))

    def test_zero_guard_independent_of_gaps(self):
        whole = r.classify([(0, 8)])
        split = r.classify([(1, 2), (5, 4)])
        self.assertTrue(whole["bd_zero_guard_if_called"])
        self.assertEqual(whole["span_false_positive"], 0)
        self.assertFalse(split["bd_zero_guard_if_called"])
        self.assertEqual(split["span_false_positive"], 2)
        self.assertIsNone(split["runtime_ownership"])

    def test_wrong_origin_or_runtime_claim(self):
        for change in (dict(source="virtual"), dict(sample="other"), dict(usable_bytes=0),
                       dict(handoff_allowed=True), dict(runtime_ownership=True)):
            old = r.read("../2j/results.json")
            old["static"]["Q18"].update(change)
            with self.assertRaises(ValueError):
                r.compare(r.read("../evidence/common.json"), old)

    def test_incomplete_branch(self):
        graph = r.read("graph.json")
        graph["edges"][2][2] = "unverified"
        with self.assertRaisesRegex(ValueError, "init paths"):
            r.verify(graph, r.read("sites.json"))

    def test_statistics_not_geometry(self):
        graph = r.read("graph.json")
        for e in graph["edges"]:
            if e[2] == "size_difference":
                e[0] = "dram_pair"
        with self.assertRaisesRegex(ValueError, "mixed roles"):
            r.verify(graph, r.read("sites.json"))

    def test_no_feedback(self):
        graph = r.read("graph.json")
        graph["edges"][-1][1] = "dram_pair"
        with self.assertRaisesRegex(ValueError, "cycle"):
            r.verify(graph, r.read("sites.json"))

    def test_patch_context_and_alias(self):
        # Counts include context, diagnostics and comments, even when no code is added.
        data = b" gDramBase\n+PMap_first_pnum\n// is_dram_addr\nother\n"
        a = inventory([("example", data)])
        b = inventory([("example", data + b"extra")])
        self.assertEqual(a["hits"], {"example": [1, 2, 3]})
        self.assertNotEqual(a["index_sha256"], b["index_sha256"])

    def test_source_bounds(self):
        for refs in ({"other": [(1, 1)]}, {"example": [(1, 2)]}):
            with self.assertRaises(ValueError):
                inventory([("example", b"single\n")], refs)


if __name__ == "__main__":
    unittest.main()
