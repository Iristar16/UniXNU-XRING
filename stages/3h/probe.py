"""Build a temporary native TextAPI reader. Only parse synthetic TBD data."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

reader = r"""
#include "llvm/TextAPI/InterfaceFile.h"
#include "llvm/TextAPI/TextAPIReader.h"
#include "llvm/Support/MemoryBuffer.h"
#include "llvm/Support/Error.h"
#include <iostream>
using namespace llvm;
using namespace llvm::MachO;
int main() {
  auto data = MemoryBuffer::getSTDIN();
  if (!data) return 9;
  auto parsed = TextAPIReader::get((*data)->getMemBufferRef());
  if (!parsed) {
    consumeError(parsed.takeError());
    return 2;
  }
  auto &file = **parsed;
  if (file.getFileType() != FileType::TBD_V4 ||
      file.getInstallName() != "@rpath/libToySums.dylib") return 3;
  for (const auto &t : file.targets()) {
    if (t.Arch != AK_arm64 || t.Platform != PLATFORM_MACOS) continue;
    for (auto *s : file.exports()) {
      if (s->getName() == "_toy_add" && s->hasTarget(t)) {
        std::cout << getArchitectureName(t.Arch).str() << " " << s->getName().str();
        return 0;
      }
    }
    return 5;
  }
  return 4;
}
"""

stub = """--- !tapi-tbd
tbd-version: 4
targets: [ arm64-macos, x86_64-macos ]
install-name: '@rpath/libToySums.dylib'
exports:
  - targets: [ arm64-macos ]
    symbols: [ _toy_add ]
  - targets: [ x86_64-macos ]
    symbols: [ _toy_sub ]
...
"""


def probe(job, root):
    lib = job / "build/lib"
    with (lib / "libLLVMTextAPI.a").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (
                "f8f91485a8cba868157fc3b2f9527c87f6bc515e3b07fe5c35f9806e7edf3244"):
            raise ValueError("TextAPI snapshot")
    exe = root / "reader"
    libs = ["TextAPI", "BinaryFormat", "TargetParser", "Plugins", "Support", "Demangle"]
    subprocess.run(["clang++-18", "-std=c++17", "-fno-rtti", "-fno-exceptions",
                    "-DNDEBUG", "-I", job / "build/include", "-I", job / "source/llvm/include",
                    "-x", "c++", "-", "-x", "none", "-Wl,--start-group",
                    *(lib / ("libLLVM" + name + ".a") for name in libs),
                    "-Wl,--end-group", "-lrt", "-ldl", "-lm", "-lz",
                    "-o", exe], cwd=root, input=reader, text=True, check=True, timeout=60)
    cases = [
        ("valid", stub, 0),
        ("bad_yaml", stub.replace("targets: [", "targets: [[", 1), 2),
        ("identity", stub.replace("ToySums", "ToyOther"), 3),
        ("arch", stub.replace("arm64-macos", "arm64e-macos"), 4),
        ("absent", stub.replace("_toy_add", "_toy_mul"), 5),
        ("wrong_slice", stub.replace("_toy_add", "_toy_mul").replace("_toy_sub", "_toy_add"), 5),
    ]
    for label, text, expected in cases:
        p = subprocess.run([exe], input=text, text=True, cwd=root, capture_output=True, timeout=5)
        print(label, p.returncode, p.stdout)
        if p.returncode != expected or p.stdout != ("arm64 _toy_add" if not expected else ""):
            raise ValueError(label)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        probe(Path(sys.argv[1]).resolve(), Path(tmp))
