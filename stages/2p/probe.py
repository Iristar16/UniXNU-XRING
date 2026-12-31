"""Run only local host tools on original, header-free C. Never link or run target code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from darwin import members, need, resolve

HERE = Path(__file__).resolve().parent
TARGET = "arm64-apple-macos11"
CODE = {
    "caller": "extern int scale(int); int sample(int a) {return scale(a) + 3;}",
    "provider": "int scale(int x) {return x*7;}",
    "decoy": "int spare(int x) {return x*11;}",
}
TRAITS = ("__builtin_popcount", "aligned", "__builtin_xnu_type_summary",
          "__builtin_xnu_type_signature", "__builtin_xnu_types_compatible", "xnu_usage_semantics")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def trial(root, zig, tar, controls):
    env = os.environ.copy()
    for key in ("TMP", "TEMP", "TMPDIR", "ZIG_GLOBAL_CACHE_DIR", "ZIG_LOCAL_CACHE_DIR"):
        env[key] = str(root)
    for key in ("CCC_OVERRIDE_OPTIONS", "SDKROOT", "CPATH", "C_INCLUDE_PATH", "LLVM_PROFILE_FILE"):
        env.pop(key, None)
    exits = []

    def run(*cmd):
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=45)
        exits.append(proc.returncode)
        need(proc.returncode == 0, f"host step {len(exits)} failed with exit {proc.returncode}")
        return proc.stdout

    def compile_one(name, code, target=TARGET):
        (root / (name + ".c")).write_bytes((code + "\n").encode("ascii"))
        run(zig, "clang", "-target", target, "-O1", "-ffreestanding", "-nostdinc",
            "-c", name + ".c", "-o", name + ".o")
        return (root / (name + ".o")).read_bytes()

    def pack(label, names, flags="rcsD"):
        run(zig, "ar", "--format=darwin", flags, label, *names)
        return (root / label).read_bytes()

    objects = {name + ".o": compile_one(name, code) for name, code in CODE.items()}
    caller = objects["caller.o"]
    names = ["decoy.o", "provider.o"]
    archive = pack("pair.a", names)
    need(resolve(caller, archive) == "provider.o", "wrong provider")
    result = dict(archive_bytes=len(archive), archive_sha256=digest(archive),
                  objects={n: dict(bytes=len(b), sha256=digest(b)) for n, b in objects.items()})
    if not controls:
        return result, exits

    zver = run(zig, "version").decode().strip()
    clang = run(zig, "clang", "--version").decode().splitlines()[0].split()[2]
    ar = re.search(rb"LLVM version ([0-9.]+)", run(zig, "ar", "--version"))
    tar_version = re.match(rb"bsdtar ([0-9.]+)", run(tar, "--version"))
    need(zver == "0.14.1" and clang == "19.1.7" and ar and tar_version, "tool versions")
    versions = dict(zig=zver, clang=clang, archive_llvm=ar[1].decode(), bsdtar=tar_version[1].decode())
    features = ["__has_" + ("builtin" if x.startswith("__") else "attribute") + "(" + x + ")"
                for x in TRAITS]
    (root / "features.c").write_bytes(("\n".join(features) + "\n").encode("ascii"))
    queries = {}
    for target, arm64e in ((TARGET, False), ("arm64e-apple-macos26.0", True)):
        front = (zig, "clang", "-target", target, "-ffreestanding", "-nostdinc", "-E")
        macros = run(*front, "-dM", "features.c").splitlines()
        need(b"#define __aarch64__ 1" in macros and
             (b"#define __arm64e__ 1" in macros) == arm64e, "target control")
        flags = run(*front, "-P", "features.c").split()
        need(len(flags) == len(TRAITS) and set(flags) <= {b"0", b"1"} and flags[:2] == [b"1", b"1"],
             "feature controls")
        queries[target] = dict(arm64e_macro=arm64e, **dict(zip(TRAITS, (v == b"1" for v in flags))))

    def listing(tool, *args):
        return run(tool, *args).decode("ascii").splitlines()

    need(listing(zig, "ar", "t", "pair.a") == names, "ar list")
    need(listing(tar, "-tf", "pair.a") == ["__.SYMDEF", *names], "libarchive list")
    index = members(archive)[0][2]
    need(run(tar, "-xOf", "pair.a", "__.SYMDEF") == index, "index bytes")
    for name in names:
        need(run(tar, "-xOf", "pair.a", name) == objects[name], "member bytes")

    rejected = {}

    def reject(label, raw, reason):
        try:
            resolve(caller, raw)
        except ValueError as error:
            need(str(error) == reason, label + " wrong rejection")
            rejected[label] = reason
        else:
            raise ValueError(label + " unexpectedly accepted")

    unindexed = pack("plain.a", names, "rcSD")
    need(listing(zig, "ar", "t", "plain.a") == names, "plain list")
    need(listing(tar, "-tf", "plain.a") == names, "plain libarchive list")
    reject("no_index", unindexed, "missing index")
    run(zig, "ranlib", "plain.a")
    rebuilt = (root / "plain.a").read_bytes()
    need(rebuilt == archive, "ranlib byte difference")

    reverse = pack("reverse.a", names[::-1])
    need(reverse != archive and resolve(caller, reverse) == "provider.o", "order")
    reject("absent", pack("absent.a", names[:1]), "missing definition")
    compile_one("other", "int scale(int x) {return x+11;}")
    reject("ambiguous", pack("duplicate.a", ["provider.o", "other.o"]), "duplicate definition")
    compile_one("host", CODE["provider"], "x86_64-apple-macos11")
    reject("wrong_cpu", pack("mixed.a", ["decoy.o", "host.o"]), "expected arm64 MH_OBJECT")

    # Swap entire index targets, leaving the string pool and both object members intact.
    swapped = index[:8] + index[16:20] + index[12:16] + index[8:12] + index[20:]
    need(archive.count(index) == 1, "index identity")
    reject("swapped_offsets", archive.replace(index, swapped), "index disagreement")
    reject("truncated", archive[:-1], "bounds")
    return dict(build=result, tools=versions, target=TARGET,
                feature_queries=queries,
                resolved={"normal": "provider.o", "reversed": "provider.o"},
                symbol="_scale", relocation="ARM64_RELOC_BRANCH26",
                unindexed_bytes=len(unindexed), ranlib_matches=True,
                libarchive_index_and_members_match=True, rejected=rejected), exits


def probe(zig, tar):
    tools = [shutil.which(x) for x in (zig, tar)]
    need(all(tools), "Zig and bsdtar required")
    paths = [str(Path(x).resolve()) for x in tools]
    with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
        result, main = trial(Path(first), *paths, controls=True)
        repeat, again = trial(Path(second), *paths, controls=False)
        need(result["build"] == repeat, "fresh directory mismatch")
        return dict(**result, repeat_matches=True, tool_exits=[main, again],
                    linked=False, executed_target=False, hardware_tested=[])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--zig", default="zig")
    cli.add_argument("--tar", default="tar")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    observed = probe(args.zig, args.tar)
    if args.check:
        need(json.loads((HERE / "results.json").read_bytes()) == observed, "record mismatch")
        print("2P: archive, features, cross-checks and negative controls match")
    else:
        print(json.dumps(observed, indent=2))
