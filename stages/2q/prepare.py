"""One fresh Linux user workspace. Configure only. No system installer or build here."""
import json
import os
from pathlib import Path
import shutil
import subprocess

from check_patch import HERE, REV, oid, patch_spec, require
from tree_check import restore_stamp, verify_tree

OPTIONS = [
    "LLVM_ENABLE_PROJECTS=clang", "LLVM_TARGETS_TO_BUILD=AArch64", "CMAKE_BUILD_TYPE=Release",
    "LLVM_ENABLE_ASSERTIONS=ON", "LLVM_INCLUDE_TESTS=OFF", "LLVM_INCLUDE_EXAMPLES=OFF",
    "LLVM_INCLUDE_BENCHMARKS=OFF", "CLANG_ENABLE_STATIC_ANALYZER=OFF", "CLANG_ENABLE_ARCMT=OFF",
    "LLVM_PARALLEL_LINK_JOBS=1",
]
TARGETS = ["install-clang", "install-clang-resource-headers"]


def configure():
    work = Path.cwd()
    require(os.getuid() != 0 and work.is_relative_to(Path.home().resolve()), "private user workdir")
    require(shutil.disk_usage(work).free >= 24 * 2**30, "insufficient workspace")
    src, build, prefix = (work / key for key in ("source", "build", "prefix"))
    require(not any(os.path.lexists(p) for p in (src, build, prefix)), "workspace already used")
    patch = (work / "builtin.patch").read_bytes()
    spec = patch_spec(patch)
    observed = json.loads((HERE / "patch-result.json").read_bytes())["observed_blobs"]
    require(set(observed) == set(spec), "patch file set")
    src.mkdir()
    subprocess.run(["tar", "--no-same-owner", "-xzf", "llvm.tar.gz", "--strip-components=1",
                    "-C", src, "llvm-project-" + REV], check=True)
    restore_stamp(src, (work / "archival.source").read_bytes())
    tree = verify_tree(src)
    print("source verified", tree, flush=True)
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(work),
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for flags in (["--check"], [], ["--reverse", "--check"]):
        subprocess.run(["git", "apply", *flags, "-"], cwd=src, env=env, input=patch, check=True)
    require(all(oid((src / path).read_bytes()) == value for path, value in observed.items()),
            "postimage mismatch")
    print("patch verified", flush=True)
    bindir = Path(subprocess.check_output(["llvm-config", "--bindir"], text=True).strip())
    opts = OPTIONS + [f"CMAKE_C_COMPILER={bindir / 'clang'}", f"CMAKE_CXX_COMPILER={bindir / 'clang++'}",
                      f"CMAKE_INSTALL_PREFIX={prefix}"]
    subprocess.run(["cmake", "-G", "Ninja", "-S", src / "llvm", "-B", build,
                    *["-D" + opt for opt in opts]], check=True)
    cache = (build / "CMakeCache.txt").read_text().splitlines()
    values = {line.split(":", 1)[0]: line.split("=", 1)[1] for line in cache
              if line and line[0] not in "/#" and ":" in line and "=" in line}
    for option in opts:
        key, value = option.split("=", 1)
        require(values.get(key) == value, key + " drift")
    require(values.get("CMAKE_GENERATOR") == "Ninja", "generator")
    dry = subprocess.run(["ninja", "-C", build, "-n", "-j2", *TARGETS],
                         check=True, stdout=subprocess.PIPE)
    require(dry.stdout, "empty Ninja plan")
    print("configuration and dry run verified", flush=True)


if __name__ == "__main__":
    configure()
