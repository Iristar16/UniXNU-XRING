"""Check the published emulator evidence without running QEMU or connecting hardware."""
import json
import re
import unittest

import efi_lab as lab


class UefiEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = lab.ROOT / "research"
        cls.report = json.loads((root / "uefi.json").read_bytes())
        transcript = (root / "uefi-serial.txt").read_text(encoding="utf8")
        cls.logs = dict(re.findall(r"(?ms)^\[([\w-]+)\]\n(.*?)(?=^\[|\Z)", transcript))

    def test_evidence_scope_and_images(self):
        report = self.report
        self.assertEqual(report["physical_devices_tested"], [])
        self.assertEqual(report["scope"], "simulator-and-host-only")
        self.assertEqual({c["case"] for c in report["cases"]},
                         {"acpi", "virt-dt", "q81a", "violin", "jinghu"})
        self.assertEqual(len(report["cases"]), 5)
        self.assertEqual(set(self.logs), {c["case"] for c in report["cases"]})
        for name, image in report["images"].items():
            self.assertEqual((image["machine"], image["subsystem"]), ("0xaa64", 10))
            self.assertRegex(image["sha256"], r"^[a-f0-9]{64}$")
            self.assertEqual("embedded_dtb_sha256" in image, name.startswith("replay-"))
        board = json.loads((lab.ROOT / "research/board.json").read_bytes())
        self.assertEqual(report["images"]["replay-q81a"]["embedded_dtb_sha256"],
                         board["merged"]["sha256"])

    def test_serial_matches_cases(self):
        for case in self.report["cases"]:
            name = case["case"]
            replay = name in {"q81a", "violin", "jinghu"}
            self.assertEqual(case["image"], "replay-"+name if replay else "yingtian-probe")
            self.assertTrue(case["return_to_boot_manager"])
            expected = ["board=unconfirmed reason=OtherBoard"]
            if name == "acpi":
                expected = ["board=unconfirmed reason=NoTable"]
            if name == "q81a":
                expected = ["board=Q81A banks=3 fixed=31 gic=match",
                            "o1_entry=reserved mailbox=outside initrd=missing"]
            self.assertEqual(lab.check_serial(self.logs[name], expected, replay), case["serial"])

    def test_diagnostic_exit_marker_alone_does_not_prove_return(self):
        text = self.logs["acpi"].split("BdsDxe: loading Boot0000")[0]
        with self.assertRaisesRegex(ValueError, "missing return"):
            lab.check_serial(text, [], False)

    def test_replay_cannot_count_as_firmware_detection(self):
        with self.assertRaises(ValueError):
            lab.check_serial(self.logs["q81a"], [], False)


if __name__ == "__main__":
    unittest.main()
