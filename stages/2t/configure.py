"""Copy verified sources into an empty workspace, check the patch and plan Clang."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2q"))
from check_patch import BASE, HERE, oid, patch_spec, require
from prepare import OPTIONS, TARGETS
from tree_check import verify_tree


def check_blobs(src, pins):
    for path, expected in pins.items():
        item = src / path
        require(item.is_file() and item.resolve() == item and oid(item.read_bytes()) == expected,
                "wrong blob: " + path)


def check_cache(lines, options):
    values = {line.split(":", 1)[0]: line.split("=", 1)[1] for line in lines
              if line and line[0] not in "/#" and ":" in line and "=" in line}
    for option in options + ["CMAKE_GENERATOR=Ninja"]:
        key, expected = option.split("=", 1)
        require(values.get(key) == expected, key + " drift")


def check_plan(text, commands):
    rows = re.findall(r"^\[(\d+)/(\d+)\] (.+)$", text, re.M)
    # Console jobs can suppress progress lines. %s counts starts, not completions.
    total = len(commands)
    require(rows and total and all(0 < int(a) <= int(b) == total for a, b, _ in rows)
            and int(rows[-1][0]) == total, "incomplete plan")
    require("Building CXX object" in text and "Linking CXX executable bin/clang-" in text,
            "missing compilation or link")
    require(any("XnuTypeSignature.cpp" in cmd and " -c " in cmd for cmd in commands), "missing frontend")
    for component in ("clang", "clang-resource-headers"):
        require(any(f'CMAKE_INSTALL_COMPONENT="{component}"' in cmd for cmd in commands), component)
    return total


def plan(work):
    ninja = ["ninja", "-C", work / "build"]
    commands = subprocess.check_output([*ninja, "-t", "commands", *TARGETS], text=True).splitlines()
    dry = subprocess.check_output([*ninja, "-j2", "-n", *TARGETS],
                                  env=dict(os.environ, NINJA_STATUS="[%s/%t] ", LC_ALL="C"), text=True)
    (work / "plan.log").write_text(dry)
    print("dry run steps", check_plan(dry, commands), flush=True)


def configure(original, patch_file):
    work = Path.cwd()
    require(os.getuid() != 0 and work.is_relative_to(Path.home().resolve()), "user workspace")
    require(not work.is_relative_to(original.resolve()) and not any(work.iterdir()), "fresh directory")
    require(shutil.disk_usage(work).free >= 24 * 2**30, "disk")
    src, build, prefix = (work / part for part in ("source", "build", "prefix"))
    patch = patch_file.read_bytes()
    paths = patch_spec(patch)
    observed = json.loads((HERE / "patch-result.json").read_bytes())["observed_blobs"]
    require(set(paths) == set(observed), "patch set")
    subprocess.run(["cp", "-a", "--reflink=auto", "--", original.resolve(), src], check=True)
    print("root", verify_tree(src), flush=True)
    check_blobs(src, BASE)
    require(all(not os.path.lexists(src / p) for p in set(paths) - set(BASE)), "unexpected additions")
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(work), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull)
    for flags in (["--check"], [], ["--reverse", "--check"]):
        subprocess.run(["git", "apply", *flags, "-"], cwd=src, input=patch, env=env, check=True)
    check_blobs(src, observed)
    check_blobs(original.resolve(), BASE)
    require(all(not os.path.lexists(original / p) for p in set(paths) - set(BASE)), "original changed")
    print("patch verified", len(BASE), len(observed), flush=True)
    bindir = Path(subprocess.check_output(["llvm-config", "--bindir"], text=True).strip())
    opts = OPTIONS + [f"CMAKE_C_COMPILER={bindir / 'clang'}", f"CMAKE_CXX_COMPILER={bindir / 'clang++'}",
                      f"CMAKE_INSTALL_PREFIX={prefix}"]
    subprocess.run(["cmake", "-G", "Ninja", "-S", src / "llvm", "-B", build,
                    *["-D" + opt for opt in opts]], check=True)
    check_cache((build / "CMakeCache.txt").read_text().splitlines(), opts)
    print("cache verified", len(opts) + 1, flush=True)
    plan(work)


if __name__ == "__main__":
    configure(*map(Path, sys.argv[1:]))
