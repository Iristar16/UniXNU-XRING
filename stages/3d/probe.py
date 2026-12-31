"""Exercise only the pinned host_cc writer in a temporary Linux prefix."""
import ast
import hashlib
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace


def check(ok, case):
    if not ok:
        raise ValueError(case)


def probe(recipe, headers, build, root):
    src = recipe.read_bytes()
    check(hashlib.sha256(src).hexdigest() ==
          "82a4bae15dfaa680c081e32ca3143d593abe9b9be307a5a498e39ed19f0c5415", "recipe")
    check(platform.machine() == "x86_64", "host")
    env = {"platform": platform}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ("HOST_CC", "HOST_PREFIX_H", "COPYFILE_H"):
                env[key] = ast.literal_eval(node.value)
        if isinstance(node, ast.FunctionDef) and node.name == "host_cc":
            exec(compile(ast.Module([node], []), "recipe", "exec"), env)
    inc = root / "include"
    shutil.copytree(headers, inc)
    (root / "bin").mkdir()
    lib = root / "lib"
    lib.mkdir()
    for name in ("libmacho", "libstuff"):
        shutil.copy2(build / name / ".libs" / (name + ".a"), lib)
    bindir = subprocess.check_output(["llvm-config", "--bindir"], text=True).strip()
    env["host_cc"](root, inc, SimpleNamespace(cc=Path(bindir) / "clang"))
    tool = root / "bin/xnu-host-cc"

    def run(label, args, error=None):
        r = subprocess.run([tool, *args], cwd=root, capture_output=True, text=True, timeout=15)
        print(label, r.returncode)
        check(r.returncode == int(error is not None), label + r.stderr[:400])
        if error:
            check(error in r.stderr, label + " diagnostic")
        return r.stdout + r.stderr

    source = """#ifndef _UNIXNU_HOST_PREFIX_H_
#error missing prefix
#endif
#ifndef OMIT_COPY
#include <copyfile.h>
#ifndef COPYFILE_DATA
#error missing copyfile
#endif
#endif
static int twice(int n) { return n + n; }
int main(void) { return twice(VALUE) != 12; }
"""
    for ext, std in (("c", "gnu11"), ("cpp", "c++17")):
        unit = "sum test." + ext
        (root / unit).write_text(source)
        args = ["-std=" + std, "-DVALUE=6", "-c", unit, "-o", ext + ".o"]
        if ext == "c":
            run("strict C11", ["-std=c11", *args[1:]], "unknown type name 'mode_t'")
        else:
            run("C++ copyfile", args, "'program_invocation_short_name' has a different language linkage")
            args.append("-DOMIT_COPY")
        trace = run(ext + " trace", ["-###", *args])
        check(all(flag not in trace for flag in ("-lmacho", "-lstuff", "-luuid", "-lbsd")),
              "compile flags")
        run(ext + " compile", args)
        link = run(ext + " link", [ext + ".o", "-Wl,-t", "-o", ext + ".elf"])
        for item in (str(lib / "libmacho.a"), str(lib / "libstuff.a"), "libuuid.so", "libbsd.so"):
            check(item in link, item)
        for suffix in (".o", ".elf"):
            data = (root / (ext + suffix)).read_bytes()
            check(data[:6] == b"\x7fELF\x02\x01" and data[18:20] == b">\0", "ELF")
        check('"/usr/bin/ld"' in run(ext + " ld", ["-###", ext + ".o"]), "linker")
    run("missing define", ["-c", "sum test.c", "-o", "bad.o"], "undeclared identifier 'VALUE'")
    run("bad option", ["-c", "-funknown-3d-option", "sum test.c"], "unknown argument")
    check(not (root / "bad.o").exists(), "unexpected output")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        probe(*(Path(arg).resolve() for arg in sys.argv[1:]), Path(tmp))
