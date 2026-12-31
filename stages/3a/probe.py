"""Check a synthetic declaration and parse log. Generated text stays temporary."""
from pathlib import Path
import subprocess
import sys
import tempfile


def check(ok, label):
    if not ok:
        raise ValueError(label)


def probe(tool):
    version = subprocess.check_output([tool, "--version"], text=True, timeout=10).strip()
    check(version == "DriverKit-440", "banner")
    for kind, expected in [("int", 0), ("AbsentType", 1)]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = """#if !defined(__APPLE__) || !defined(__aarch64__)
#error unexpected target
#endif
class Math {
public:
 virtual int Sum(int left, TYPE right);
};
"""
            (root / "Math.iig").write_text(source.replace("TYPE", kind))
            result = subprocess.run([tool, "--def", "Math.iig", "--header", "Math.h",
                                     "--impl", "Math.cpp", "--log", "info", "--",
                                     "-x", "c++", "-std=c++17"], cwd=root, capture_output=True,
                                    text=True, timeout=15)
            check(result.returncode == expected, "status")
            if expected:
                check("unknown type name 'AbsentType'" in result.stderr, "wrong error")
            else:
                check("Sum(int left, int right)" in (root / "Math.h").read_text(), "header")
                log = (root / "info").read_text()
                check("method Math::Sum result=int" in log, "result")
                for name in ("left", "right"):
                    check("param Math::Sum type=int name=" + name in log, "argument")
                impl = (root / "Math.cpp").read_text()
                check(impl.strip() and "Math.iig" in impl, "implementation output")
                print("Sum present in implementation:", "Sum" in impl)
            print(version, kind, result.returncode)


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve())
