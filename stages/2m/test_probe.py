"""Offline regression checks for the recorded configuration experiment."""
from hashlib import sha256
import json
from pathlib import Path
import re
import unittest

import probe

HERE = Path(__file__).resolve().parent
RESULT = json.loads((HERE / "results.json").read_bytes())
CASES = RESULT["cases"]


class Inputs(unittest.TestCase):
    def test_pins_and_results(self):
        self.assertEqual(RESULT["input_source_sha256"],
                         {k: v["sha256"] for k, v in probe.MANIFEST["inputs"].items()})
        self.assertEqual(RESULT["machine_file_git_blob"], probe.MANIFEST["machine_file_blob"])
        self.assertEqual(RESULT["csh_package_sha256"], probe.MANIFEST["csh_package"]["sha256"])

    def test_content_drift_fails(self):
        data = b"synthetic source fixture"
        good = {"sha256": sha256(data).hexdigest(), "git_blob": probe.git_blob(data)}
        probe.verify_input(data, good)
        with self.assertRaises(ValueError):
            probe.verify_input(data + b"!", good)
        with self.assertRaises(ValueError):
            probe.verify_input(data, {**good, "git_blob": "0" * 40})


class Parsing(unittest.TestCase):
    def example(self, folder="/public/example"):
        return f'objectdir "{folder}/obj"\nsourcedir "{folder}/src"\noptions ALPHA\noptions BETA=1\n'

    def test_normalized_path_independence(self):
        a = probe.parse_config(self.example("/example/one"))
        b = probe.parse_config(self.example("/example/two"))
        self.assertEqual(a, b)
        self.assertEqual(a[0], {"ALPHA", "BETA"})
        self.assertEqual(a[1], ["options ALPHA", "options BETA=1"])

    def test_reject_missing_or_duplicate_paths(self):
        with self.assertRaises(ValueError):
            probe.parse_config("options ALPHA")
        with self.assertRaises(ValueError):
            probe.parse_config(self.example() + 'objectdir "/other"\n')

    def test_unsupported_option_is_not_silently_ignored(self):
        for bad in ("options", "options invalid", "options 12"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                probe.parse_config(self.example() + bad + "\n")

    def test_positive_projection(self):
        rules = {"example/a": ["alpha"], "example/b": ["alpha", "beta"]}
        self.assertEqual(probe.project({"ALPHA"}, rules),
                         {"example/a": True, "example/b": False})
        self.assertEqual(probe.project({"ALPHA", "BETA"}, rules),
                         {"example/a": True, "example/b": True})

    def test_rule_parser_rejects_incomplete_or_unknown_logic(self):
        fixture = "\n".join(path + " optional alpha" for path in probe.FILE_PATHS)
        self.assertEqual(len(probe.selected_requirements(fixture)), 4)
        for change in (
            fixture.splitlines()[0],
            fixture.replace("optional alpha", "standard alpha", 1),
            fixture.replace("optional alpha", "optional !alpha", 1),
            fixture + "\n" + fixture.splitlines()[0],
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                probe.selected_requirements(change)


class Observations(unittest.TestCase):
    def test_baseline_repeat(self):
        baseline = CASES["baseline_development"]
        self.assertEqual(baseline, CASES["repeat_development"])
        self.assertEqual(baseline["distinct_option_count"], 166)
        self.assertEqual(baseline["normalized_directive_count"], 186)
        self.assertEqual(baseline["selected_master"], "MASTER.arm64.bcm2837")

    def test_public_release_does_not_equal_development(self):
        baseline, release = CASES["baseline_development"], CASES["public_release_comparison"]
        self.assertNotEqual(baseline["normalized_sha256"], release["normalized_sha256"])
        self.assertEqual(release["distinct_option_count"], 138)
        self.assertEqual(release["normalized_directive_count"], 150)
        self.assertEqual(baseline["emitted_options"], release["emitted_options"])

    def test_marker_is_synthetic_and_discriminates_precedence(self):
        baseline = CASES["baseline_development"]
        overlay = CASES["synthetic_precedence_marker"]
        self.assertFalse(baseline["synthetic_marker_present"])
        self.assertTrue(overlay["synthetic_marker_present"])
        self.assertEqual(overlay["selected_master"], "MASTER.arm64.bcm2837.iPhoneOS")
        self.assertEqual(overlay["distinct_option_count"], baseline["distinct_option_count"] + 1)
        self.assertEqual(overlay["normalized_directive_count"],
                         baseline["normalized_directive_count"] + 1)
        self.assertEqual(overlay["emitted_options"], baseline["emitted_options"])

    def test_missing_fixture_stops(self):
        self.assertEqual(CASES["missing_machine_and_fallback_fixture"],
                         {"exit_code": 1, "generated": False})

    def test_observed_options_and_limited_file_projection(self):
        expected = {"CONFIG_PMAP_PPL": True, "NOS_ARM_ASM": True,
                    "NOS_ARM_PMAP": True, "CONFIG_SPTM": False}
        rules = RESULT["positive_requirements"]
        self.assertEqual(set(rules), set(probe.FILE_PATHS))
        for key in ("baseline_development", "public_release_comparison",
                    "synthetic_precedence_marker"):
            case = CASES[key]
            self.assertEqual(case["emitted_options"], expected)
            self.assertEqual(case["projected_file_selection"],
                             {path: not "/sptm/" in path for path in rules})

    def test_claim_scope_fails_closed(self):
        for key in ("actual_final_file_list_generated", "doconf_config_binary_invoked",
                    "kernel_compiled", "raw_generated_config_published"):
            self.assertIs(RESULT[key], False)
        self.assertIsNone(RESULT["target_config_evidence"])
        self.assertIsNone(RESULT["runtime_call_evidence"])
        self.assertIn("not XRING O3", RESULT["machine"])

    def test_observations_do_not_disclose_private_paths(self):
        data = json.dumps(RESULT)
        self.assertIsNone(re.search(
            r"(?i)(?:[A-Z]:[\\/]|/mnt/[a-z]/|/Users/|/home/|/tmp/|BEGIN PRIVATE KEY)", data))
        self.assertNotIn("raw_config_contents", RESULT)


if __name__ == "__main__":
    unittest.main()
