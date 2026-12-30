"""Static derived evidence. This module never reads a DTB or contacts a device."""
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "evidence"
DIGESTS = {
    "2e.txt": "2a28a8c79cb8b999d1309030e6921e7bab46781589adbc33eb5170c474514bed",
    "2f.txt": "d5926ae3cc5e460f01d3433798223e05fbce3c9062efbe901abf9aeaaf15efd8",
    "common.json": "5f304535ccddc6325a73a39a0a572a8e0dd93a7f0596a05b84422f299a25e57b",
    "differences.json": "01fa100db6ec8d3d2a5045ad1d76b1f84a413d00999de9aa75431b7b66dfd25e",
    "geometry.json": "5b7ae0ed0414bd566ad4f14f923b95cc1ab7bcd66b3225f31f8ba824671dfcf9",
    "matrix.json": "4685ac72bf06ed71ee072ae98acc88de9df1a55ad4e4c14bcac8c79e21724cda",
    "tests.json": "a81f8e2dd78d07769fe86de194e03df12417c01cf4d3ab7f3f9b35c10b8c084d"
}


def raw(name):
    b = (DATA/name).read_bytes()
    if hashlib.sha256(b).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Archive digest changed: {name}")
    return b


def load(name):
    return json.loads(raw(name))


def replay():
    lines = raw("2e.txt").decode("ascii").splitlines()
    pins = load("differences.json")["input_sha256"]
    return {
        "inputs": {"Q81A": pins["pad"], "Q18": pins["fold"]},
        "verified_serial": [s[5:] for s in lines if s.startswith("XR2E ")],
    }
