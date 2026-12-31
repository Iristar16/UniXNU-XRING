"""Exercise the pinned frontend patch on a disposable subset. No compiler execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "sources.json").read_bytes())
REV = PINS["llvm"]["revision"]
BASE = PINS["llvm"]["files"]
ADDED = {"clang/include/clang/AST/XnuTypeSignature.h", "clang/lib/AST/XnuTypeSignature.cpp"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def oid(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def patch_spec(data):
    pin = PINS["unixnu"]
    require(hashlib.sha256(data).hexdigest() == pin["patch_sha256"] and oid(data) == pin["patch_blob"],
            "patch identity")
    items = re.findall(r"^diff --git a/(\S+) b/\1\n(?:new file mode 100644\n)?"
                       r"index ([0-9a-f]+)\.\.([0-9a-f]+)", data.decode(), re.M)
    require(len(items) == 9 and {p for p, _, _ in items} == set(BASE) | ADDED, "paths")
    for p, before, _ in items:
        require(BASE.get(p, "0000000").startswith(before), "preimage prefix")
    return {p: after for p, _, after in items}


def subset(archive):
    # Early exit is intentional. Only the seven complete blobs are authenticated here.
    wanted = {"llvm-project-" + REV + "/" + p: p for p in BASE}
    result = {}
    with tarfile.open(archive, mode="r|gz") as src:
        for entry in src:
            if entry.name in wanted:
                path = wanted[entry.name]
                require(entry.isfile() and 0 < entry.size <= 2**20 and path not in result, "entry")
                data = src.extractfile(entry).read()
                require(oid(data) == BASE[path], "input identity")
                result[path] = data
                if len(result) == len(wanted):
                    return result
    raise ValueError("missing inputs")


def verify(archive, patch):
    spec = patch_spec(patch)
    initial = subset(archive)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for path, raw in initial.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(raw)
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(root.parent),
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        exits = {}

        def apply(label, *args):
            p = subprocess.run(["git", "apply", *args, "-"], cwd=root, input=patch,
                               env=env, capture_output=True, timeout=30)
            exits[label] = p.returncode
            return p.returncode

        require(apply("check", "--check") == 0 and apply("apply") == 0, "patch")
        observed = {path: oid((root / path).read_bytes()) for path in sorted(spec)}
        require(all(observed[path].startswith(prefix) for path, prefix in spec.items()), "postimage")
        require(apply("second_check", "--check") == 1, "reapplication accepted")
        require(apply("reverse_check", "--reverse", "--check") == 0, "reverse check")
        require(apply("reverse", "--reverse") == 0, "reverse")
        restored = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        require(restored == initial, "round trip")
        return dict(input_files=len(initial), new_files=len(ADDED), observed_blobs=observed,
                    git_exits=exits, restored=True, scope="isolated patch only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = verify(args.archive, args.patch.read_bytes())
    if args.check:
        require(report == json.loads((HERE / "patch-result.json").read_bytes()), "record drift")
        print("2Q: nine patched blobs match, seven original files restored")
    else:
        print(json.dumps(report, indent=2))
