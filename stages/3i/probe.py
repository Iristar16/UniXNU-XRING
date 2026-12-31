"""Native libtapi API and independent negative control with the original ld64."""
from pathlib import Path
import hashlib
import json
import os
import runpy
import subprocess
import sys
import tempfile

reader = r"""
#include <tapi/tapi.h>
#include <iostream>
#include <memory>
int main(int argc, char **argv) {
  if (argc == 1) {
    std::cout << tapi::Version::getAsString() << " API "
              << tapi::APIVersion::getMajor() << "." << tapi::APIVersion::getMinor()
              << "." << tapi::APIVersion::getPatch() << "\n";
    return tapi::APIVersion::isAtLeast(1, 6) ? 0 : 1;
  }
  std::string error;
  constexpr int arm64 = 0x0100000c;
  std::unique_ptr<tapi::LinkerInterfaceFile> file(tapi::LinkerInterfaceFile::create(
      argv[1], arm64, 0, tapi::ParsingFlags::ExactCpuSubType,
      tapi::PackedVersion32(13, 0, 0), error));
  if (!file) { std::cerr << error; return 2; }
  if (file->getInstallName() != "@rpath/libToySums.dylib") return 3;
  for (const auto &symbol : file->exports())
    if (symbol.getName() == "_toy_add") return 0;
  return 4;
}
"""


def check(ok, label):
    if not ok:
        raise ValueError(label)


def pin(path, expected):
    with path.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() == expected, path.name)


def probe(job, cc, ld, tmp):
    stages = Path(__file__).resolve().parents[1]

    def record(stage):
        return json.loads((stages / stage / "checks.json").read_bytes())

    def run(*args, data=None):
        return subprocess.run(args, input=data, cwd=tmp, capture_output=True, text=True,
                              env=dict(PATH=os.defpath, LC_ALL="C", TMPDIR=str(tmp)), timeout=30)

    src = job / "source" / ("apple-libtapi-" + record("3h")["port"])
    build = job / "build"
    generated = build / "tools/clang/tools/tapi/include"
    lib = build / "lib"
    pin(generated / "tapi/Version.inc", "48ae66240a928e8e5d188d13229d8466c5411ab78daad84b23831c5732329a81")
    pin(lib / "libtapi.so.17", "5ae3f998621fc08fc2b31f9ec9605272fc99f71fe5824bc44fd7c4c000fcf457")
    check((lib / "libtapi.so").samefile(lib / "libtapi.so.17"), "library alias")
    pin(cc, record("2u")["probe"]["compiler_sha256"])
    pin(ld, record("2x")["sha256"]["ld"])
    exe = tmp / "reader"
    r = run("/usr/bin/clang++-18", "-std=c++17", "-I", src / "src/tapi/include",
            "-I", generated, "-x", "c++", "-", "-L", lib, "-Wl,-rpath," + str(lib),
            "-ltapi", "-o", exe, data=reader)
    check(r.returncode == 0, r.stderr)
    version = run(exe)
    print(version.stdout.strip())
    check(version.returncode == 0 and version.stdout.strip() == "1600.0.11 API 2.3.0", "version")
    stub = runpy.run_path(str(stages / "3h/probe.py"))["stub"]
    cases = [
        ("good", stub, 0),
        ("yaml", stub.replace("targets: [", "targets: [[", 1), 2),
        ("arch", stub.replace("arm64-macos", "arm64e-macos"), 2),
        ("identity", stub.replace("ToySums", "ToyOther"), 3),
        ("missing", stub.replace("_toy_add", "_toy_mul"), 4),
        ("slice", stub.replace("_toy_add", "_toy_mul").replace("_toy_sub", "_toy_add"), 4),
    ]
    for name, text, expected in cases:
        path = tmp / (name + ".tbd")
        path.write_text(text)
        r = run(exe, path)
        print(name, r.returncode)
        check(r.returncode == expected, name)
        if expected == 2:
            diagnostic = "malformed file" if name == "yaml" else "missing required architecture arm64"
            check(diagnostic in r.stderr, name + " diagnostic")
    r = run(cc, "-target", "arm64-apple-macos13.0", "-ffreestanding", "-nostdinc",
            "-x", "c", "-c", "-", "-o", "toy.o",
            data="extern int toy_add(int,int); int demo(void){return toy_add(1,2);}")
    check(r.returncode == 0, "synthetic client")
    r = run(ld, "-arch", "arm64", "-platform_version", "macos", "13.0", "13.0",
            "-dylib", "toy.o", "good.tbd", "-o", "demo.dylib")
    check(r.returncode == 1 and all(s in r.stderr for s in
          ("ignoring file good.tbd", "unsupported file format", "Undefined symbols", "_toy_add")),
          "original linker control")
    print("original ld64", r.returncode, "unsupported stub, undefined _toy_add")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        probe(*(Path(x).resolve() for x in sys.argv[1:]), Path(tmp))
