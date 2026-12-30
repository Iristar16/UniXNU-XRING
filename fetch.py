"""Fetch only pinned public text references and optional portable DTC tools."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import subprocess

from ota import ROOT

LOCAL = ROOT / "local"
REFS = LOCAL / "refs"
LOCK = ROOT / "research/sources.json"
PACKAGES = {
    "dtc-1.8.1-1": ("8f08b21b7b932b193337d005c8c04732f678dac9e89dcd163eafda167af40d7c",
                    ["dtc.exe", "libfdt-1.dll"]),
    "libyaml-0.2.5-2": ("81cd4032639f5e6ec93803756f3d203d44a2b98a1fc2094f68470dc18098bd9d",
                        ["libyaml-0-2.dll"]),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def get_file(url, dest, expected, online):
    if dest.exists():
        if digest(dest.read_bytes()) == expected:
            return
        raise ValueError(f"cached file differs: {dest.name}")
    if not online:
        raise FileNotFoundError(f"missing {dest.name}, run fetch.py --fetch")
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = subprocess.check_output(["curl", "-q", "-fsS", "--retry", "2",
        "--max-time", "45", "--max-filesize", "4194304", url])
    if digest(data) != expected:
        raise ValueError(f"unexpected hash: {dest.name}")
    dest.write_bytes(data)


def sources(online=False):
    jobs = []
    for key, row in json.loads(LOCK.read_bytes()).items():
        base = f"https://raw.githubusercontent.com/{row['repo']}/{row['commit']}/"
        for name, sha in row["files"].items():
            dst = (REFS / key / name).resolve()
            if not dst.is_relative_to(REFS.resolve()):
                raise ValueError(name)
            jobs.append((base + name, dst, sha, online))
    with ThreadPoolExecutor(4) as pool:
        for job in [pool.submit(get_file, *args) for args in jobs]:
            job.result()
    print(f"Verified {len(jobs)} reference files")


def windows_tools():
    for pkg, (expected, names) in PACKAGES.items():
        name = f"mingw-w64-x86_64-{pkg}-any.pkg.tar.zst"
        archive = LOCAL / name
        get_file("https://repo.msys2.org/mingw/mingw64/"+name, archive, expected, True)
        for file in names:
            member = "mingw64/bin/" + file
            target = LOCAL / member
            target.parent.mkdir(parents=True, exist_ok=True)
            content = subprocess.check_output(["tar", "-xOf", str(archive), member])
            if target.exists():
                if target.read_bytes() != content:
                    raise ValueError(f"tool differs: {file}")
            else:
                target.write_bytes(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download missing references")
    options = parser.parse_args()
    sources(options.fetch)
    if os.name == "nt" and options.fetch:
        windows_tools()
