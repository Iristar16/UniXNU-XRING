"""Offline regression and evidence-boundary tests; no device access."""
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import unittest

import capacity

HERE = Path(__file__).resolve().parent
RESULT = json.loads((HERE / "results.json").read_bytes())


def fixture(reg, address=2, size=2):
    # Invented tiny cells, not a hardware map.
    return (f"#address-cells = <{address}>; #size-cells = <{size}>; "
            f'xring_o3_memory: memory@fixture {{ device_type = "memory"; reg = {reg}; }};')


class SourceParsing(unittest.TestCase):
    def test_public_pins_shape(self):
        self.assertEqual(len(capacity.MANIFEST["public_source_inputs"]), 8)
        self.assertEqual(set(capacity.MANIFEST["prior_project"]["required_sha256"]),
                         {"stages/2j/results.json", "stages/evidence/common.json"})

    def test_mutated_source_rejected(self):
        data = b"public source fixture only"
        record = {"sha256": sha256(data).hexdigest(),
                  "git_blob": sha1(f"blob {len(data)}\0".encode() + data).hexdigest()}
        capacity.verify_file(data, record)
        with self.assertRaises(ValueError):
            capacity.verify_file(b"different", record)
        with self.assertRaises(ValueError):
            capacity.verify_file(data, {**record, "git_blob": "0" * 40})

    def test_address_cells_are_not_capacity(self):
        a = capacity.static_memory_aggregate(fixture("<0 1 0 2>, <0 4 0 3>"))
        b = capacity.static_memory_aggregate(fixture("<1 0 0 2>, <7 9 0 3>"))
        self.assertEqual(a, b)
        self.assertEqual(a, {"region_count": 2, "total_bytes": 5,
                             "address_cell_count": 2, "size_cell_count": 2})

    def test_incomplete_tuple_and_unknown_cells_fail_closed(self):
        for value in ("<0 0 1>", "<0 0 0 SYMBOL>", "<0 0 0 0>", "<0 0 0 4294967296>"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                capacity.static_memory_aggregate(fixture(value))

    def test_cell_width_mismatch_not_guessed(self):
        with self.assertRaises(ValueError):
            capacity.static_memory_aggregate(fixture("<0 0 8>", address=1))

    def test_duplicate_or_missing_reg_rejected(self):
        with self.assertRaises(ValueError):
            capacity.static_memory_aggregate(fixture("<0 0 0 8>; reg = <0 0 0 9>"))
        with self.assertRaises(ValueError):
            capacity.static_memory_aggregate(fixture("<0 0 0 8>").replace("reg =", "other ="))


class RecordedEvidence(unittest.TestCase):
    def test_official_board_family_markers(self):
        self.assertEqual(RESULT["public_board_markers"], {
            "Q81A": {"public_board_kind": "pad", "public_touch_codename": "yingtian"},
            "Q18": {"public_board_kind": "phone", "public_touch_codename": "lhasa"}})
        self.assertEqual(len(RESULT["official_branch_groups_retail_names"]), 2)
        self.assertIsNone(RESULT["specific_unit_board_binding"])

    def test_common_public_source_and_prior_samples_agree_only_in_aggregate(self):
        source = RESULT["public_common_source_memory"]
        self.assertEqual(source["region_count"], 3)
        self.assertEqual(source["total_bytes"], 8 * capacity.GIB)
        for sample in RESULT["prior_static_ota_snapshots"].values():
            self.assertEqual(sample["scope"], "static OTA sample")
            self.assertEqual(sample["region_count"], source["region_count"])
            self.assertEqual(sample["total_bytes"], source["total_bytes"])
            self.assertIsNone(sample["runtime_ownership"])
            self.assertIsNone(sample["runtime_usable_bytes"])
            self.assertFalse(sample["handoff_allowed"])
        self.assertEqual(RESULT["prior_reserved_node_count"], 44)

    def test_public_listing_does_not_prove_ram_variants(self):
        listing = RESULT["official_product_listing"]
        self.assertEqual(listing["official_product_listing_id"], "25324")
        self.assertEqual(listing["product_page_http"], 200)
        self.assertEqual(listing["specification_page_http"], 200)
        self.assertTrue(listing["public_product_info_multi_price"])
        self.assertEqual(listing["public_frontend_detail_request_http"], 406)
        self.assertIsNone(listing["accessible_page_ram_options"])
        self.assertIsNone(listing["verified_ram_skus"])
        self.assertIsNone(listing["regulatory_model_mapping"])
        self.assertIsNone(RESULT["verified_nominal_ram_skus"])

    def test_synthetic_equal_total_different_regions(self):
        cases = capacity.synthetic_capacity_cases()["equal_sum_different_region_count"]
        self.assertEqual(cases[0]["total_gib"], cases[1]["total_gib"])
        self.assertNotEqual(cases[0]["region_count"], cases[1]["region_count"])

    def test_synthetic_visible_does_not_identify_nominal(self):
        cases = capacity.synthetic_capacity_cases()["equal_visible_different_nominal"]
        self.assertEqual(cases[0]["illustrative_visible_gib"], cases[1]["illustrative_visible_gib"])
        self.assertNotEqual(cases[0]["nominal_gib"], cases[1]["nominal_gib"])
        self.assertEqual(cases[0]["same_hypothetical_static_description_gib"],
                         cases[1]["same_hypothetical_static_description_gib"])
        self.assertEqual(RESULT["synthetic_examples"], capacity.synthetic_capacity_cases())

    def test_runtime_unknown_and_no_handoff(self):
        self.assertIsNone(RESULT["target_runtime_ram_map"])
        self.assertIsNone(RESULT["target_runtime_usable_bytes"])
        for key in ("hardware_accessed", "address_values_exported", "handoff_allowed"):
            self.assertIs(RESULT[key], False)

    def test_no_raw_address_or_private_path_fields(self):
        output = json.dumps(RESULT)
        self.assertIsNone(re.search(
            r"(?i)(?:\b[A-Z]:[\\/]|/mnt/[a-z]/|/Users/|/home/|/tmp/|BEGIN PRIVATE KEY|0x[0-9a-f]{4,})",
            output))
        for forbidden in ("raw_ranges", "physical_address", "raw_memtotal"):
            self.assertNotIn(forbidden, output)


if __name__ == "__main__":
    unittest.main()
