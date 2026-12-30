"""Run from the repository root with python -B stages/2i/test_plan.py -v."""
import json
import unittest

import plan as p
from upstream import HERE, snapshot


class Composition(unittest.TestCase):
    def setUp(self):
        self.pad = p.proposal("Q81A", "y")
        self.phone = p.proposal("Q18", "y")
        self.device = self.pad["device"]
        self.profile = snapshot()

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            p.plan("Q81A", self.pad)

    def test_two_boards_two_pages(self):
        rows = p.report()
        self.assertEqual(p.archive(), json.loads((HERE / "plans.json").read_bytes()))
        self.assertEqual([(r["board"], r["kernel_page_bytes"]) for r in rows],
                         [("Q81A", 16384), ("Q81A", 4096), ("Q18", 16384), ("Q18", 4096)])
        for row in rows:
            self.assertEqual(row["prelink_page_bytes"], row["kernel_page_bytes"])
            self.assertIs(row["handoff_allowed"], False)
            self.assertIs(row["hardware_tested"], False)
            self.assertIn("ADT requires one DRAM range", row["blockers"])
            self.assertEqual(row["selected"], ["ArmDTPlatform", "ArmCpu", "XnuPrelink"])
            self.assertEqual(row["kernel_recipes"], ["ArmDTPlatform", "ArmCpu"])
            self.assertNotIn("DarwinBoot", row["selected"])

    def test_common_resources_and_distinct_wiring(self):
        left, right = (p.plan(board, request) for board, request in
                       [("Q81A", self.pad), ("Q18", self.phone)])
        self.assertNotEqual(left["sample"], right["sample"])
        self.assertEqual(left["shared"], right["shared"])
        self.assertEqual(left["shared"]["cpu_groups"], [4, 4, 2])
        self.assertEqual(left["shared"]["gic_slots"], 10)
        self.assertEqual(left["shared"]["reservations"], 44)
        for key in ("usb_redriver_ref", "ufs_pin_ref", "extra_dsi_ref", "panel_owner", "touch_owner"):
            self.assertNotEqual(left["peripherals"][key], right["peripherals"][key])

    def test_review_edges(self):
        for row in p.report():
            seq = row["review_order"]
            self.assertEqual(len(seq), len(set(seq)))
            self.assertEqual(seq[-1], "review")
            self.assertEqual(set(seq), set(row["review_dependencies"]))
            for consumer, providers in row["review_dependencies"].items():
                for provider in providers:
                    self.assertLess(seq.index(provider), seq.index(consumer))
            for provider, consumer in [("arm64e", p.SOC), ("DarwinBoot", "uefi.check"),
                                       ("ArmCpu", "adt.check"), ("XnuPrelink", "kernel.check")]:
                self.assertLess(seq.index(provider), seq.index(consumer))

    def test_diamond_missing_and_cycle(self):
        graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
        self.assertEqual(p.order(graph, ["A", "B"]), ["D", "B", "C", "A"])
        del graph["D"]
        with self.assertRaisesRegex(ValueError, "missing provider: D"):
            p.order(graph, ["A"])
        graph["D"] = ["A"]
        with self.assertRaisesRegex(ValueError, "cycle: A -> B -> D -> A"):
            p.order(graph, ["A"])

    def test_layer_precedence_and_removal(self):
        layers = [{"t": {"who": label, "items": [n]}} for n, label in
                  enumerate(["arch", "soc", "os", "device"])]
        layers[0]["t"]["preserved"] = True
        layers[-1]["os_overrides"] = {p.OS: {"t": {"who": "match"}, "remove": ["t.items"]}}
        self.assertEqual(p.resolve(layers, p.OS)["t"], {"who": "match", "preserved": True})
        self.assertEqual(p.resolve(layers, "other")["t"],
                         {"who": "device", "items": [3], "preserved": True})

    def test_page_precedence(self):
        self.device["arch"] = {"page_size": 16384}
        self.device["os_overrides"] = {p.OS: {"arch": {"page_size": 4096}}}
        self.assertEqual(p.plan("Q81A", self.pad)["kernel_page_bytes"], 16384)
        self.pad["settings"] = []
        self.assertEqual(p.plan("Q81A", self.pad)["kernel_page_bytes"], 4096)
        self.pad["settings"] = None
        self.reject("need a final configuration")

    def test_prelink_override_conflict(self):
        self.device["kernel"] = {"prelink": {"page_bytes": 4096}}
        self.reject("prelink page conflict")
        self.pad["settings"] = ["n"]
        self.assertEqual(p.plan("Q81A", self.pad)["prelink_page_bytes"], 4096)

    def test_board_identity(self):
        for board in ("O81A", "Q81", "unknown"):
            with self.assertRaisesRegex(ValueError, "unknown board"):
                p.plan(board, self.pad)
        for expected, other in [("Q81A", self.phone), ("Q18", self.pad)]:
            with self.assertRaisesRegex(ValueError, "board binding"):
                p.plan(expected, other)
        for key in ("id", "device", "model", "compatible", "sha256"):
            q = p.proposal("Q81A", "y")
            q["device"]["board"]["identity"][key] = self.phone["device"]["board"]["identity"][key]
            with self.assertRaisesRegex(ValueError, "board binding"):
                p.plan("Q81A", q)

    def test_proxy_rejected(self):
        proxy = p.records.load("differences.json")["input_sha256"]["proxy"]
        self.phone["device"]["board"]["identity"]["sha256"] = proxy
        with self.assertRaisesRegex(ValueError, "board binding"):
            p.plan("Q18", self.phone)

    def test_peripheral_crossover(self):
        self.device["peripherals"] = self.phone["device"]["peripherals"]
        self.reject("peripheral ownership")

    def test_uefi_is_unresolved(self):
        for key, value in (("entry_hob", "QEMU"), ("fd", "present"), ("owner", "lhasa")):
            self.device["uefi"][key] = value
            self.reject("UEFI boundary")
            self.device["uefi"] = p.proposal("Q81A", "y")["device"]["uefi"]

    def test_shared_conflicts(self):
        self.device["shared"] = {"psci": "hvc"}
        self.reject("shared resource conflict")
        self.device["shared"] = {"panel_owner": "yingtian"}
        self.reject("shared resource conflict")
        common = p.records.load("common.json")["common"]
        common["redistributor_stride"] = "0x20000"
        with self.assertRaisesRegex(ValueError, "redistributor geometry"):
            p.shared_summary(common)

    def test_framework_and_os_pins(self):
        self.pad["framework"] = "main"
        self.reject("framework pin")
        self.pad["framework"] = self.profile["framework"]
        self.device["os"] = {"xnu_revision": "main"}
        self.reject("OS or XNU pin")
        self.device.pop("os")
        self.device["arch"] = {"name": "arm64"}
        self.reject("arch")

    def test_unreviewed_source_or_catalog_pin(self):
        for name, spec in self.profile["candidates"].items():
            self.assertNotEqual(spec["gitlink"], spec["catalog"])
            for pair in [["other/" + name, spec["gitlink"]], [spec["source"], spec["catalog"]]]:
                self.pad["pins"][name] = pair
                self.reject("source: " + name)
            self.pad["pins"][name] = [spec["source"], spec["gitlink"]]
        del self.pad["pins"]["XnuPrelink"]
        self.reject("source set")

    def test_component_replacement(self):
        self.device["components"] = {"include": ["ArmCpu"]}
        self.reject("component set")
        self.device["components"] = {"include": ["unresolved"]}
        self.reject("missing provider")
        self.device["os_overrides"] = {p.OS: {"remove": ["components.include"]}}
        self.reject("component fields")

    def test_patch_series(self):
        series = self.profile["series"]
        for bad in ([], series[::-1], series + series, ["device:unreviewed"]):
            self.device["kernel"] = {"patch_series": bad}
            self.reject("series order")

    def test_archive_ownership(self):
        markers = ["component:ArmCpu", "component:ArmDTPlatform"]
        self.device["kernel"] = {"archives": markers}
        self.assertEqual(p.plan("Q81A", self.pad)["kernel_recipes"], ["ArmCpu", "ArmDTPlatform"])
        markers.pop()
        self.reject("incomplete archives")
        markers.append("component:ArmCpu")
        self.reject("archive owner")
        markers[-1] = "component:XnuPrelink"
        self.reject("archive owner")

    def test_synthetic_recipe_conflicts(self):
        specs = self.profile["candidates"]
        specs["ArmCpu"]["dependencies"] = ["ArmDTPlatform"]
        self.assertEqual(p.archive_plan(specs, self.profile["include"], ["component:ArmCpu"]),
                         ["ArmDTPlatform", "ArmCpu"])
        specs["ArmCpu"]["outputs"] = specs["ArmDTPlatform"]["outputs"]
        with self.assertRaisesRegex(ValueError, "output conflict"):
            p.archive_plan(specs, self.profile["include"], [])

    def test_strict_types(self):
        self.device["kernel"] = {"archives": {}}
        self.reject("archive list")
        self.device["kernel"] = {"archives": []}
        self.device["peripherals"]["ufs_pin_ref"] = 1
        self.reject("peripheral ownership")

    def test_memory_shape_only(self):
        p.check_memory([["synthetic"]])
        for invalid in ([], [[]], [[1, 2, 3]], [[1], [2]]):
            with self.assertRaisesRegex(ValueError, "one DRAM range"):
                p.check_memory(invalid)


if __name__ == "__main__":
    unittest.main()
