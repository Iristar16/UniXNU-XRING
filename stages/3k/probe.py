"""Read public Git tree metadata only. Do not fetch SDK or file bodies."""
import json
from pathlib import Path
from urllib.request import urlopen


def check(ok, label):
    if not ok:
        raise ValueError(label)


def probe():
    root = Path(__file__).resolve().parent
    data = json.loads((root / "checks.json").read_bytes())
    prev = json.loads((root.parent / "3g/checks.json").read_bytes())
    check(prev["target"] == data["target"] and prev["mig"]["absent"] == ["string.h"], "3G")
    unknown = set(prev["iig"]["unknown_types"] + prev["iig"]["undeclared"])
    check(set(data["iorpc_candidates"]) <= unknown, "declaration mapping")
    for repo in ("Libc", "xnu", "IOKitUser"):
        pin = data["sources"][repo]
        url = f"https://api.github.com/repos/apple-oss-distributions/{repo}/git/trees/{pin['rev']}?recursive=1"
        with urlopen(url, timeout=25) as response:
            tree = json.load(response)
        check(tree["truncated"] is False, "incomplete tree")
        files = {x["path"]: x["sha"] for x in tree["tree"] if x["type"] == "blob"}
        check(len(files) == pin["blobs"] and "APPLE_LICENSE" in files, repo)
        for path, oid in pin["files"].items():
            check(files.get(path) == oid, path)
        for suffix in data["absent_suffixes"]:
            check(not any(p == suffix or p.endswith("/" + suffix) for p in files), suffix)
        print(repo, len(files), "feature headers", sum(
            p.split("/")[-1] == "libc-features.h" for p in files))
    print("Tree evidence matched. Header closure unverified.")


if __name__ == "__main__":
    probe()
