"""Compare the original and disposable host prefix. Never run linked files."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def probe(recipe, headers, build, root):
    prior = Path(__file__).resolve().parents[1] / "3d/probe.py"
    check(digest(prior) == "859e7cd6452037d31e066b4a329da3660f2b7c00bcb6c18b42ba09eda46eaa49", "3D")
    runpy.run_path(str(prior))["probe"](recipe, headers, build, root)
    prefix = root / "include/unixnu-host-prefix.h"
    copy = root / "include/copyfile.h"
    tool = root / "bin/xnu-host-cc"
    unchanged = [digest(p) for p in (recipe, copy, tool)]
    print("original", digest(prefix), digest(copy))
    check(digest(prefix) == "a9ea947ffbeb4f32316f3f8586eb1129f0faf987083b16f9f82f0bf3d98dd64b", "prefix")
    check(digest(copy) == "cdf60410b6045f5a8472034e8b193334458d4e812343496c43663c771d174f26", "copy")
    original = prefix.read_bytes()
    cases = [("c11", True), ("gnu11", True), ("c++17", False), ("c++17", True)]
    results = {}
    for phase in ("before", "after"):
        if phase == "after":
            anchor = b"#include <bsd/unistd.h>"
            check(original.count(anchor) == 1, "anchor")
            prefix.write_bytes(original.replace(anchor, b"#include <sys/types.h>\n#include <errno.h>\n" + anchor))
            print("temporary", digest(prefix))
        results[phase] = []
        for i, (std, with_copy) in enumerate(cases):
            output = phase + str(i)
            code = "#include <copyfile.h>\n" if with_copy else ""
            code += "int main(void) { return getprogname() == 0; }\n"
            args = [tool, "-std=" + std, "-x", "c++" if "+" in std else "c", "-"]

            def run(*flags):
                return subprocess.run([*args, *flags], cwd=root, input=code,
                                      text=True, capture_output=True, timeout=15)

            pre = run("-c", "-E", "-H")
            check(pre.returncode == 0 and ("copyfile.h" in pre.stderr) == with_copy, "includes")
            text = pre.stdout
            if i < 2:
                early = text.index("typedef __mode_t mode_t;") < text.index("mode_t getmode(")
                check(early == (phase == "after" or i == 1), "type order")
            if i == 3:
                name = "extern char *program_invocation_short_name;"
                first, last = text.index(name), text.rindex(name)
                check(first < last, "two declarations")
                interval = text[first:last]
                origins = []
                current = ""
                for line in text.splitlines():
                    if line.startswith("# ") and '"' in line:
                        current = Path(line.split('"')[1]).name
                    if name in line:
                        origins.append(current)
                order = [prefix.name, "errno.h"]
                check(origins == (order if phase == "before" else order[::-1]), "origins")
                errno_pos = last if phase == "before" else first
                block = text[:errno_pos].rsplit('extern "C" {', 1)
                check(len(block) == 2 and "}" not in block[1], "errno C linkage")
                check(("return program_invocation_short_name;" in interval) ==
                      (phase == "before"), "prefix order")
            result = run("-o", output)
            results[phase].append(result.returncode)
            failure = phase == "before" and i in (0, 3)
            check(result.returncode == int(failure), output + result.stderr[:500])
            artifact = root / output
            if failure:
                marker = "unknown type name 'mode_t'" if i == 0 else "different language linkage"
                header = "bsd/unistd.h" if i == 0 else "errno.h"
                check(header in result.stderr and marker in result.stderr and
                      not artifact.exists(), "original diagnostic")
            else:
                check(artifact.read_bytes()[:4] == b"\x7fELF", "host ELF")
    check(unchanged == [digest(p) for p in (recipe, copy, tool)], "unexpected change")
    print(json.dumps(results))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        probe(*(Path(x).resolve() for x in sys.argv[1:]), Path(folder))
