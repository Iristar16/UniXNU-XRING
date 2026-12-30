"""Optional read-only rescan of the pinned Apple tarball and UniXNU Git objects."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
REVS = {k: v["revision"] for k, v in json.loads((HERE.parent / "2j/sources.json").read_bytes()).items()
        if k in {"apple-oss-distributions/xnu", "UniXNU/UniXNU"}}
APPLE = REVS["apple-oss-distributions/xnu"]
UP = REVS["UniXNU/UniXNU"]
TERMS = re.compile(rb"gDramBase|gDramSize|dram-base|dram-size|is_dram_addr|pmap_first_pnum|"
                   rb"pmap_map_bd(?:_with_options)?|wimg_to_pte|map_paddr_to_tag_ppnum|"
                   rb"map_tag_ppnum_to_first_covered_ppnum|tag_coverage_start_phys", re.I)
PROFILE = "profiles/os/macos-27.3-26C5035r/patches/"
EXTRA = {"scripts/unixnu/devicetree.py", PROFILE + "xnu/series", "profiles/arch/arm64e/patches/xnu/series"}


def apple(path):
    prefix = "xnu-" + APPLE + "/"
    with tarfile.open(path, "r:gz") as archive:
        for entry in archive:
            if entry.isfile():
                if not entry.name.startswith(prefix):
                    raise ValueError("Apple revision")
                yield entry.name[len(prefix):], archive.extractfile(entry).read()


def upstream(path):
    def git(*args, data=None):
        return subprocess.check_output(["git", "-C", str(path), *args], input=data)

    selected = {}
    for row in git("ls-tree", "-rz", UP).split(b"\0"):
        if row:
            meta, name = row.decode().split("\t", 1)
            if name.endswith(".patch") or name in EXTRA:
                selected[name] = meta.split()[2]
    stream = BytesIO(git("cat-file", "--batch", data="".join(v + "\n" for v in selected.values()).encode()))
    for name, expected in selected.items():
        oid, kind, size = stream.readline().decode().split()
        raw = stream.read(int(size))
        if oid != expected or kind != "blob" or stream.read(1) != b"\n":
            raise ValueError("Git input")
        yield name, raw


def inventory(entries, references=None):
    files, hits = {}, {}
    pending = dict(references or {})
    for name, raw in entries:
        if name in files:
            raise ValueError("duplicate path")
        files[name] = hashlib.sha256(raw).hexdigest()
        for lo, hi in pending.pop(name, []):
            if not 1 <= lo <= hi <= len(raw.rstrip(b"\n").split(b"\n")):
                raise ValueError("reference bounds")
        if TERMS.search(raw):
            hits[name] = [i for i, s in enumerate(raw.split(b"\n"), 1) if TERMS.search(s)]
    if pending:
        raise ValueError("missing file")
    index = json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
    return dict(count=len(files), index_sha256=hashlib.sha256(index).hexdigest(), hits=hits)


def scan(archive, repo):
    graph = json.loads((HERE / "graph.json").read_bytes())
    refs = {"xnu": {}, "unixnu": {}}
    for _, _, _, locations in graph["edges"]:
        for item in locations.split():
            key, lines = item.split(":")
            source, path = graph["files"][key].split(":")
            ends = list(map(int, lines.split("-")))
            refs[source].setdefault(path, []).append((ends[0], ends[-1]))
    return dict(revisions=REVS, xnu=inventory(apple(archive), refs["xnu"]),
                unixnu=inventory(upstream(repo), refs["unixnu"]))


if __name__ == "__main__":
    if scan(*sys.argv[1:]) != json.loads((HERE / "sites.json").read_bytes()):
        raise SystemExit("source or reference mismatch")
    print("2K: both inventories and all matched lines agree")
