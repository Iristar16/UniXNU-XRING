"""Static method selection regression. Never compile or execute generated text."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def check(ok, label):
    if not ok:
        raise ValueError(label)


def probe(tool):
    prior = Path(__file__).resolve().parents[1] / "3a" / "checks.json"
    digest = hashlib.sha256(tool.read_bytes()).hexdigest()
    print("same_binary", digest == json.loads(prior.read_text())["binary_sha256"])
    source = """#if !defined(__APPLE__) || !defined(__aarch64__)
#error unexpected target
#endif
class Math {
public:
 virtual int Sum(int left, TYPE right)TAG;
};
"""
    for case in ("plain", "localonly", "remote", "invalid"):
        bad = case == "invalid"
        tag = '' if bad or case == "plain" else f' __attribute__((annotate("{case}")))'
        kind = "AbsentType" if bad else "int"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Math.iig").write_text(source.replace("TYPE", kind).replace("TAG", tag))
            r = subprocess.run([tool, "--def", "Math.iig", "--header", "Math.h",
                                "--impl", "Math.cpp", "--log", "info", "--",
                                "-x", "c++", "-std=c++17"], cwd=root, capture_output=True,
                               text=True, timeout=15)
            check(r.returncode == int(bad), case)
            if bad:
                check("unknown type name 'AbsentType'" in r.stderr, "diagnostic")
                print(case, r.returncode, kind)
                continue
            log = (root / "info").read_text()
            header = (root / "Math.h").read_text()
            impl = (root / "Math.cpp").read_text()
            check("method Math::Sum result=int" in log, "method")
            for name in ("left", "right"):
                check("param Math::Sum type=int name=" + name in log, name)
            check("Sum(int left, int right)" in header and "Math.iig" in impl, "output")
            check(("Sum_Call(" in header) == (case == "localonly"), "local")
            rpc = case == "remote"
            check(("Math_Sum_ID" in header) == rpc, "ID")
            for marker in ("Sum", "Math_Sum_Msg", "Math_Sum_Rpl", "Sum_Invoke"):
                check((marker in impl) == rpc, marker)
            print(case, r.returncode, "impl_Sum", "Sum" in impl, "invoke", "Sum_Invoke" in impl)


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve())
