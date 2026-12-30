"""Offline regression tests. No downloads and no ADB needed."""
import bz2
import hashlib
import json
import lzma
import struct
import unittest

import board
import build
import ota


def read(filename):
    return json.loads((build.OUT / filename).read_bytes())


class Readers(unittest.TestCase):
    def test_varint_and_message(self):
        self.assertEqual(ota.fields(b"\x08\x96\x01\x12\x02ok\x08\x01"), {1:[150,1], 2:[b"ok"]})
        for bad in [b"\x12\x02a", b"\x0d", b"\x08"+b"\x80"*10]:
            with self.assertRaises(ValueError):
                ota.fields(bad)

    def test_three_operation_types_and_noncontiguous_extents(self):
        raw = b"abcdefgh"
        expected = raw[4:] + raw[:4]
        for op, data in [(0, raw), (1, bz2.compress(raw)), (8, lzma.compress(raw))]:
            record = {1:[op],2:[0],3:[len(data)],6:[b"\x08\x01\x10\x01", b"\x08\x00\x10\x01"],
                      8:[hashlib.sha256(data).digest()]}
            part = (8, board.sha(expected), [record])
            self.assertEqual(ota.unpack(part, 4, data), expected)
            with self.assertRaisesRegex(ValueError, "operation hash"):
                ota.unpack(part, 4, data[:-1])
            with self.assertRaisesRegex(ValueError, "partition hash"):
                ota.unpack((8, "0"*64, [record]), 4, data)

    def test_wrong_machine_rejected(self):
        fake = bytearray(256)
        fake[:2] = b"MZ"
        struct.pack_into("<I", fake, 60, 64)
        struct.pack_into("<4sH", fake, 64, b"PE\0\0", 0x8664)
        struct.pack_into("<H", fake, 64+24+68, 10)
        with self.assertRaisesRegex(ValueError,"AArch64"):
            board.pe_info(fake)

    def test_no_overlay_rejected(self):
        img = struct.pack(">8I",0xd7b7ab1e,32,32,32,0,32,2048,0)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            board.overlays(img)

    def test_region_end_exclusive(self):
        area = {"start":"0x10000","size":"0x800000"}
        self.assertTrue(build.contains(area,0x10000))
        self.assertFalse(build.contains(area,0x810000))


class Evidence(unittest.TestCase):
    def test_ota_scope(self):
        report = read("ota.json")
        self.assertEqual(report["metadata_sha256"], ota.PIN)
        verified = {n:p for n,p in report["partitions"].items() if p["verified"]}
        self.assertEqual(set(verified), set(ota.TARGETS))
        self.assertEqual(sum(p["operations"] for p in verified.values()), 184)
        self.assertIn("pre-device=yingtian",report["ota"])

    def test_board_identity(self):
        report = read("board.json")
        table = report["dtbo"]
        self.assertEqual(len(table["entries"]),11)
        entry = table["entries"][table["selected"]]
        self.assertEqual((entry["id"], entry["model"]), ("0x19040000", report["merged"]["model"]))
        self.assertIn("xiaomi_touch_yingtian.ko", report["module_name_strings"])
        self.assertEqual(report["android_esp"]["machine"], "0xaa64")
        self.assertTrue(report["android_esp"]["gbl_string"])

    def test_board_resources(self):
        comp = read("comparison.json")
        self.assertEqual(comp["physical_devices_tested"], [])
        self.assertTrue(comp["q81a_roundtrip_selected_properties"])
        boards = comp["devices"]
        self.assertEqual(set(boards), {"yingtian","violin","jinghu"})
        q = boards["yingtian"]
        self.assertEqual(q["cluster_counts"],[4,4,2])
        self.assertEqual(q["touch_bus"],15)
        self.assertEqual(sum(int(r["size"],16) for r in q["memory"]), 8*1024**3)
        for ref in ("violin","jinghu"):
            for key in ("cpu_reg","psci_method","timer_ppi"):
                self.assertEqual(boards[ref][key], q[key])
            for key in ("gic","ufs","gpu","dwc3"):
                self.assertNotEqual(boards[ref][key][0]["start"],q[key][0]["start"])

    def test_legacy_address_conflicts(self):
        comp = read("comparison.json")
        r = comp["devices"]["yingtian"]["reservations"]["rsv_mem_memdump_reserve"]
        self.assertTrue(r["no_map"] and not r["disabled"])
        self.assertTrue(build.contains(r["regions"][0],int(comp["violin_documented_entry"],16)))

    def test_graph(self):
        graph = read("graph.json")
        ids = {item["id"] for item in graph["nodes"]}
        self.assertEqual(len(ids), len(graph["nodes"]))
        connected = set()
        for start, predicate, end, level in graph["edges"]:
            self.assertTrue(predicate)
            self.assertIn(level, {"firmware_static","source_static","host_build","upstream_report","plan","qemu"})
            connected.update([start, end])
        self.assertEqual(ids,connected)
        refs = read("sources.json")
        for node in graph["nodes"]:
            if "source" in node:
                row = refs[node["source"]]
                if "location" in node:
                    self.assertIn(node["location"].split("#")[0],row["files"])
            if node["kind"] == "observation":
                value = read(node["file"])
                for key in node["pointer"].strip("/").split("/"):
                    value = value[int(key)] if isinstance(value,list) else value[key]
                self.assertEqual(node["value"],value,node["id"])
            if node["kind"] == "goal":
                self.assertEqual(node["status"],"unverified")


if __name__ == "__main__":
    unittest.main()
