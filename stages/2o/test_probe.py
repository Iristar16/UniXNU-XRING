"""Tests use fabricated object headers, not real hardware data."""
import struct
import unittest
from probe import classify


def mach(kind=1, cpu=0x0100000c):
    return b'\xcf\xfa\xed\xfe' + struct.pack('<III', cpu, 0, kind) + bytes(16)


def elf(kind=1, cpu=183):
    return b'\x7fELF\x02\x01' + bytes(10) + struct.pack('<HH', kind, cpu) + bytes(44)


class Headers(unittest.TestCase):
    def test_mach(self):
        self.assertEqual(classify(mach()), 'arm64-mach-o-relocatable')

    def test_elf(self):
        self.assertEqual(classify(elf()), 'aarch64-elf-relocatable')

    def test_nonrelocatable(self):
        for header in (mach(2), elf(2)):
            with self.assertRaises(ValueError):
                classify(header)

    def test_wrong_architecture(self):
        for header in (mach(cpu=7), elf(cpu=62)):
            with self.assertRaises(ValueError):
                classify(header)

    def test_truncated(self):
        for header in (mach()[:12], elf()[:19], b''):
            with self.assertRaises(ValueError):
                classify(header)
