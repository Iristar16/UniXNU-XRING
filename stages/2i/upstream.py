"""Read a small projection of public metadata. Optional Git checks use local objects only."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tomllib

HERE = Path(__file__).resolve().parent
DIGEST = "538d339007b82d07ac782bd7ea056ec762e78046b1891bde1e570229d62d9f96"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def snapshot():
    data = (HERE / "upstream.json").read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == DIGEST, "upstream snapshot changed")
    return json.loads(data)


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-c", "protocol.allow=never", "-C", root, *args],
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"), timeout=15)


def check(root):
    """Compare the specified superproject commit, independent of working-tree contents."""
    lock = snapshot()
    rev = lock["framework"]
    refs = lock["candidates"]
    wanted = {p: ("100644", "blob", oid) for p, oid in lock["objects"].items()}
    wanted.update({v["path"]: ("160000", "commit", v["gitlink"]) for v in refs.values()})
    actual = {}
    for line in git(root, "ls-tree", rev, "--", *wanted).decode().splitlines():
        info, name = line.split("\t")
        actual[name] = tuple(info.split())
    require(actual == wanted, "tree identity")

    def read(path):
        return tomllib.loads(git(root, "cat-file", "blob", lock["objects"][path]).decode())

    arch = read("profiles/arch/arm64e/profile.toml")
    os_id = lock["os"]["name"]
    profile = read(f"profiles/os/{os_id}/profile.toml")
    require(arch["arch"] == lock["arch"] and arch["components"]["include"] == lock["include"]
            and arch["kernel"]["patch_series"] == lock["series"], "architecture profile")
    require(all(profile["os"][key] == value for key, value in lock["os"].items()), "OS profile")
    require(profile["kernel"]["prelink"]["tool"] == "kits/XnuPrelink/emit_prelink.py", "tool")
    catalog = read("components.toml")["component"]
    require(len({c["id"] for c in catalog}) == len(catalog), "duplicate catalog ID")
    for name, meta in refs.items():
        spec = next(c for c in catalog if c["id"] == name)
        declared = os_id in spec["os_abi"] if spec["os_abi"] else None
        require(spec["repository"] == "https://github.com/" + meta["source"] + ".git"
                and spec["revision"] == meta["catalog"] and declared == meta["declares_profile"]
                and spec["build_stage"] == meta["stage"] and spec["build"] == meta["recipe"]
                and all(spec[k] == meta[k] for k in ("path", "dependencies", "outputs")), name)
    print("18 framework paths, 4 gitlinks and 4 catalog records match.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    args = cli.parse_args()
    check(args.root)
