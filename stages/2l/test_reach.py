"""Exhaustive Boolean refinements and local counterexamples. No target execution."""
import itertools
import unittest
import reach as r


class Reach(unittest.TestCase):
    def test_refinements(self):
        keys = ("selected", "entered", "caller", "before_kmem", "aligned", "zero_base")
        for row in itertools.product((False, True, None), repeat=6):
            actual = r.trace(**dict(zip(keys, row)))
            alternatives = [(True, False) if t is None else (t,) for t in row]
            for key, count in (("early_bd", 4), ("guard", 5), ("zero_conflict", 6)):
                outcomes = {all(values) for values in itertools.product(*alternatives[:count])}
                self.assertIs(actual[key], outcomes.pop() if len(outcomes) == 1 else None)

    def test_config(self):
        spec = r.read("sources.json")
        chosen = {path for path, flag in r.selection(spec).items() if flag}
        self.assertEqual(chosen, {"osfmk/arm/arm_init.c", "osfmk/arm/pmap/pmap.c"})
        self.assertIn("nos_arm_asm", spec["options"])
        self.assertNotIn("config_sptm", spec["options"])

    def test_phase_and_alignment(self):
        rows = r.report()["synthetic"]
        self.assertFalse(rows["kmem_or_later"]["early_bd"])
        self.assertTrue(rows["alignment_failure"]["early_bd"])
        self.assertFalse(rows["alignment_failure"]["guard"])
        self.assertFalse(rows["sptm_template"]["guard"])

    def test_guard_distinct_from_conflict(self):
        rows = r.report()["synthetic"]
        for name, value in (("early_zero", True), ("early_nonzero", False), ("unknown_base", None)):
            self.assertTrue(rows[name]["guard"])
            self.assertIs(rows[name]["zero_conflict"], value)
        self.assertIsNone(rows["prior_unknown"]["guard"])

    def test_callers(self):
        edges = r.report()["local_edges"]
        self.assertIsNone(edges["unknown"]["controller"])
        self.assertIs(edges["secondary"]["controller"], False)
        self.assertTrue(edges["matched_controller"]["controller"])
        self.assertTrue(edges["valid_log"]["console"])
        self.assertTrue(all(v is False for v in edges["no_properties"].values()))

    def test_log_choices(self):
        for a, b in itertools.product((True, False, None), repeat=2):
            result = r.callers(fixed_log=a, valid_log=b, boot_cpu=None, soc_present=None,
                               master_match=None, valid_reg=None, pio_present=None)
            outcomes = {x or y for x, y in itertools.product((True, False), repeat=2)
                        if a in (None, x) and b in (None, y)}
            self.assertIs(result["console"], outcomes.pop() if len(outcomes) == 1 else None)

    def test_reject_inference(self):
        matrix, plans = r.read("../2h/matrix.json"), r.read("../2i/plans.json")
        bad = dict(plans, Q18=plans["Q81A"])
        with self.assertRaisesRegex(ValueError, "sample"):
            r.boards(matrix, bad)
        matrix["rows"][0]["O3"] = True
        with self.assertRaisesRegex(ValueError, "runtime inference"):
            r.boards(matrix, plans)

    def test_no_hardware_claim(self):
        for cases in r.report()["static"].values():
            self.assertEqual(set(cases), {"4096", "16384"})
            for row in cases.values():
                self.assertIs(row["direct_input"], False)
                self.assertIsNone(row["actual_guard"])
                self.assertIsNone(row["zero_conflict"])

    def test_invalid_facts(self):
        for item in ("true", 0, 1, [], {}):
            with self.assertRaises(ValueError):
                r.conjunction(False, item)


if __name__ == "__main__":
    unittest.main()
