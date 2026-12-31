"""Local acceptance and rejection cases without running CMake or building code."""
from pathlib import Path
import tempfile
import unittest

from configure import check_blobs, check_cache, check_plan


class Configuration(unittest.TestCase):
    def test_blob(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            item = root / "sample"
            item.write_bytes(b"")
            pins = {"sample": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"}
            check_blobs(root, pins)
            item.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "wrong blob"):
                check_blobs(root, pins)

    def test_cache(self):
        options = ["LLVM_TARGETS_TO_BUILD=AArch64", "LLVM_PARALLEL_LINK_JOBS=1"]
        cache = ["LLVM_TARGETS_TO_BUILD:STRING=AArch64", "LLVM_PARALLEL_LINK_JOBS:STRING=1",
                 "CMAKE_GENERATOR:INTERNAL=Ninja"]
        check_cache(cache, options)
        for changed in (cache[1:], cache[:-1], cache + ["LLVM_TARGETS_TO_BUILD:STRING=X86"]):
            with self.subTest(cache=changed), self.assertRaises(ValueError):
                check_cache(changed, options)

    def test_plan(self):
        ok = ("[2/4] Building CXX object demo.o\n[2/4] Linking CXX executable bin/clang-24\n"
              "[4/4] install\n")
        commands = ["cc -c XnuTypeSignature.cpp", "cc -o bin/clang-24",
                    'cmake -DCMAKE_INSTALL_COMPONENT="clang"',
                    'cmake -DCMAKE_INSTALL_COMPONENT="clang-resource-headers"']
        self.assertEqual(check_plan(ok, commands), 4)
        for text in ("", "ninja: no work to do.", "[1/1] Re-running CMake...", ok[:-15],
                     ok.replace("4/4", "3/4"), ok.replace("2/4", "2/5")):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_plan(text, commands)
        for bad in (commands[:-1], ["cc other"] + commands[1:], commands[:-1] + ["cmake"]):
            with self.subTest(commands=bad), self.assertRaises(ValueError):
                check_plan(ok, bad)


if __name__ == "__main__":
    unittest.main()
