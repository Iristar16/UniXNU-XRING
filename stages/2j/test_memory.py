"""Offline arithmetic, provenance and failure cases. No target toolchain required."""
import unittest
import json
from itertools import permutations

import intervals as m
import review as r

M, G = m.MIB, m.GIB


class Geometry(unittest.TestCase):
    def test_sort_and_adjacent(self):
        for rows in permutations([(0, 5), (5, 4), (10, 1)]):
            self.assertEqual(m.geometry(rows)["gap_bytes"], [1])
        self.assertTrue(m.geometry([(5, 4), (0, 5)])["continuous"])
        self.assertEqual(m.geometry([(5, 4), (0, 5)])["raw_ranges"], 2)

    def test_invalid_ranges(self):
        for items in ([], [(0, 0)], [(-1, 8)], [(True, 8)], [(0, 4.0)], [(0, 2), (1, 3)],
                      [(1, 1), (1, 1)], [(0, 1 << 64)], [(1 << 64, 1)], [(m.LIMIT - 1, 2)]):
            with self.assertRaises(ValueError):
                m.geometry(items)
        self.assertEqual(m.span(m.LIMIT - 1, 1)[1], m.LIMIT)

    def test_small_domain_oracle(self):
        # All nonempty subsets of eight cells. Compare with explicit byte sets.
        for mask in range(1, 256):
            cells = {i for i in range(8) if mask & (1 << i)}
            raw = [(i, 1) for i in cells]
            shape = m.geometry(raw)
            prefix = set(range(min(cells), min(cells) + len(cells)))
            self.assertEqual(shape["false_inclusion_bytes"], len(prefix - cells))
            self.assertEqual(shape["omitted_bytes"], len(cells - prefix))
            self.assertEqual(sum(shape["gap_bytes"]), max(cells) + 1 - min(cells) - len(cells))
            # Exhaust all main window starts plus every lower interval. Shorter main
            # windows cannot add cells if the start and outside aperture are unchanged.
            for width in (1, 2, 4):
                for below in (1, 2, 3):
                    best = 0
                    for start in range(9):
                        main = set(range(start, start + width))
                        for end in range(start + 1):
                            lower = set(range(max(0, end - below), end))
                            best = max(best, len(cells & (main | lower)))
                    self.assertLessEqual(best, m.coverage_ceiling(raw, width, below))

    def test_full_scale_independent_scan(self):
        # Eight GiB occupies sixteen half-GiB cells in the static samples.
        cells = set(range(5)) | set(range(8, 16)) | set(range(128, 131))
        best = 0
        for start in range(132):
            front = set(range(start, start + 32))
            for end in range(start + 1):
                best = max(best, len(cells & (front | set(range(end - 8, end)))))
        self.assertEqual(best, 13)
        for row in r.report()["static"].values():
            self.assertEqual(row["raw_coverage_upper_bound"], best * (G // 2))

    def test_page_class_oracle(self):
        for mask in range(256):
            rows = [(i * 4096, (i + 1) * 4096) for i in range(8) if mask & (1 << i)]
            expected = sum(16384 for offset in (0, 4) if (mask >> offset) & 15 == 15)
            self.assertEqual(m.total(m.page_runs(rows, 16384)), expected)


class Window(unittest.TestCase):
    def reject(self, reason, **updates):
        with self.assertRaisesRegex(ValueError, reason):
            m.synthetic(**(r.fixture() | updates))

    def test_hole_and_false_merging(self):
        case = r.fixture()
        self.assertEqual(m.synthetic(**case)["excluded_bytes"], 32 * M)
        self.reject("exclusions disagree", excluded=[])
        self.reject("exclusions disagree", excluded=[(128 * M, 16 * M)])
        self.reject("outside RAM", owners=[(0, 256 * M)])
        self.reject("outside RAM", fixed=[(130 * M, M)])
        self.reject("overlap", banks=[(0, 224 * M), (160 * M, 96 * M)])

    def test_missing_or_wrong_evidence(self):
        for tag in ("static-ota", "QEMU-2F-before-console", None):
            self.reject("source", source=tag)
        self.reject("placeholder", unknown=["pending"])
        self.reject("missing range list", owners=None)
        self.reject("discontinuous head", owners=[])
        self.reject("request list", requests=None)

    def test_mmio_and_fixed(self):
        self.reject("MMIO overlap", mmio=[(255 * M, M)])
        self.reject("ownership collision", fixed=[(M, 1)])
        self.reject("overlap", fixed=[(0, 2), (1, 2)], owners=[])
        valid = r.fixture() | {"mmio": [(128 * M, M)]}
        self.assertEqual(m.synthetic(**valid)["whole_owned_bytes"], 224 * M)

    def test_partial_page_and_slots(self):
        updates = dict(owners=[(0, 128 * M), (160 * M, 32 * M), (192 * M + 1, 64 * M - 1)],
                       fixed=[(192 * M, 1)], excluded=[(128 * M, 32 * M), (192 * M, 16384)])
        self.reject("slot budget", **updates)
        for page in (4096, 16384):
            updates["excluded"][-1] = (192 * M, page)
            result = m.synthetic(**(r.fixture() | updates | dict(page=page, slots=2)))
            self.assertEqual(result["excluded_bytes"], 32 * M + page)
            self.assertEqual(result["whole_owned_bytes"], 224 * M - page)
        self.reject("exclusion alignment", excluded=[(128 * M, 32 * M - 1)])

    def test_dynamic_request(self):
        req = dict(size=M, alignment=2 * M, windows=[(192 * M, 4 * M)], placement=None)
        self.reject("unplaced request", requests=[req])
        for start, reason in [(191 * M, "alignment"), (196 * M, "request window"),
                              (192 * M, "ownership collision")]:
            self.reject(reason, requests=[req | dict(placement=start)])
        req["placement"] = 192 * M
        case = r.fixture() | dict(requests=[req], slots=2,
                                  owners=[(0, 128 * M), (160 * M, 32 * M), (193 * M, 63 * M)],
                                  excluded=[(128 * M, 32 * M), (192 * M, M)])
        self.assertEqual(m.synthetic(**case)["whole_owned_bytes"], 223 * M)
        self.reject("request alignment", requests=[req | dict(alignment=3)])
        self.reject("request fields", requests=[{"size": M}])

    def test_head_and_limits(self):
        self.assertFalse(m.synthetic(**(r.fixture() | dict(used=96 * M)))["handoff_allowed"])
        self.reject("discontinuous head", used=96 * M + 1)
        for size in (254 * M, 257 * M, 16 * G + 2 * M):
            self.reject("window shape", window=(0, size))
        self.reject("window shape", window=(m.LIMIT - 256 * M, 256 * M))
        self.reject("window shape", window=(1, 256 * M))
        self.reject("page bytes", page=16)
        for slots in (0, 4097, True):
            self.reject("slot budget", slots=slots)
        case = r.fixture() | dict(banks=[(0, 16 * G)], owners=[(0, 16 * G)],
                                  excluded=[], window=(0, 16 * G), slots=4096)
        self.assertEqual(m.synthetic(**case)["whole_owned_bytes"], 16 * G)
        self.reject("wraparound", window=(m.LIMIT - 1, 2))


class Evidence(unittest.TestCase):
    def test_archive_and_boards(self):
        report = r.report()
        self.assertEqual(report, json.loads((r.HERE / "results.json").read_bytes()))
        pad, fold = (report["static"][b] for b in ("Q81A", "Q18"))
        self.assertNotEqual(pad["sample"], fold["sample"])
        self.assertEqual(pad["geometry"], fold["geometry"])
        for record in (pad, fold):
            self.assertEqual(record["geometry"]["total_bytes"], 8 * G)
            self.assertEqual(record["geometry"]["span_bytes"], 131 * (G // 2))
            self.assertEqual(record["geometry"]["gap_bytes"], [3 * (G // 2), 56 * G])
            self.assertEqual(record["geometry"]["false_inclusion_bytes"], 3 * (G // 2))
            self.assertEqual(record["fixed_bytes"], 792920064)
            self.assertEqual(record["requested_bytes"], 412745728)
            self.assertIsNone(record["usable_bytes"])
            self.assertFalse(record["handoff_allowed"])

    def test_wrong_origin(self):
        pins = r.contract.BOARDS
        for board, pin, tag in (("Q18", pins["Q81A"], "static-ota"),
                                ("Q81A", pins["Q18"], "static-ota"),
                                ("Q18", r.contract.PROXY, "static-ota"),
                                ("O81A", pins["Q81A"], "static-ota"),
                                ("Q81A", pins["Q81A"], "QEMU-2F-before-console")):
            with self.assertRaises(ValueError):
                r.static(board, pin, tag)

    def test_virtual_record(self):
        observation = r.contract.capture()
        summary = r.virtual(observation)
        self.assertEqual(summary["descriptors"], 63)
        self.assertEqual(summary["non_mmio"]["total_bytes"], 512 * M)
        self.assertEqual(summary["whole_type7_attr8_bytes"], {"4096": 494407680, "16384": 494354432})
        self.assertIsNone(summary["ownership"])
        for change in (dict(source="static-ota"), dict(exit_boot_services=0), dict(rows=observation["rows"][1:])):
            with self.assertRaisesRegex(ValueError, "pinned"):
                r.virtual(observation | change)


if __name__ == "__main__":
    unittest.main()
