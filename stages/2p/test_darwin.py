"""In-memory structure checks. The dummy text is zeros, with no executable instructions."""
import struct
import unittest

from darwin import index_entries, inspect_object, members, name_at


def dummy(info=0x2d000001, site=0, tag=1):
    # One section with four zero bytes, one relocation and two named symbols.
    header = struct.pack("<8I", 0xfeedfacf, 0x100000c, 0, 1, 2, 176, 0, 0)
    segment = bytearray(152)
    struct.pack_into("<II", segment, 0, 25, 152)
    struct.pack_into("<I", segment, 64, 1)
    struct.pack_into("<16s16sQQIIII", segment, 72, b"__text", b"__TEXT", 0, 4, 208, 2, 216, 1)
    strings = b"\0_first\0_second\0"
    symtab = struct.pack("<6I", 2, 24, 224, 2, 256, len(strings))
    names = struct.pack("<IBBHQIBBHQ", 1, 15, 1, 0, 0, 8, tag, 0, 0, 0)
    return header + segment + symtab + bytes(8) + struct.pack("<II", site, info) + names + strings


def index():
    return struct.pack("<6I", 16, 0, 128, 3, 256, 6) + b"_x\0_y\0"


class Format(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(inspect_object(dummy()), (["_first"], ["_second"]))

    def test_object_cut(self):
        raw = dummy()
        for limit in range(len(raw)):
            with self.assertRaises(ValueError):
                inspect_object(raw[:limit])

    def test_bad_branch(self):
        for change in (1 << 24, 1 << 25, 1 << 27, 1 << 28):
            with self.assertRaisesRegex(ValueError, "branch relocation"):
                inspect_object(dummy(info=0x2d000001 ^ change))
        with self.assertRaisesRegex(ValueError, "branch relocation"):
            inspect_object(dummy(site=4))

    def test_symbol_selection(self):
        for index_value in (0, 2, 0xffffff):
            with self.assertRaisesRegex(ValueError, "external index"):
                inspect_object(dummy(info=0x2d000000 + index_value))
        with self.assertRaisesRegex(ValueError, "unexpected symbol"):
            inspect_object(dummy(tag=0))

    def test_not_an_object(self):
        raw = bytearray(dummy())
        struct.pack_into("<I", raw, 12, 2)
        with self.assertRaisesRegex(ValueError, "MH_OBJECT"):
            inspect_object(raw)

    def test_index(self):
        self.assertEqual(index_entries(index()), {"_x": 128, "_y": 256})

    def test_index_cut(self):
        for limit in range(len(index())):
            with self.assertRaises(ValueError):
                index_entries(index()[:limit])

    def test_index_conflict(self):
        with self.assertRaisesRegex(ValueError, "duplicate index"):
            index_entries(index().replace(b"_y", b"_x"))

    def test_string_boundary(self):
        for off in (1, 2, 6, 256):
            with self.assertRaises(ValueError):
                name_at(b"_x\0_y\0", off)

    def test_archive_header(self):
        for blob in (b"", b"!<arch>\n" + bytes(60), b"!<arch>\n#1/"):
            with self.assertRaises(ValueError):
                members(blob)


if __name__ == "__main__":
    unittest.main()
