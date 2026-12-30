"""Read selected partitions of the pinned yingtian A/B full OTA. Python 3.11+.

Only the protobuf subset required by this OTA is decoded. Field definitions
follow AOSP system/update_engine/update_metadata.proto. No device I/O.
"""
import argparse
import base64
import bz2
import hashlib
import json
import lzma
from pathlib import Path
import re
import struct
import subprocess

URL = "https://bn.d.miui.com/OS4.0.100.3.XBMCNXM/yingtian-ota_full-OS4.0.100.3.XBMCNXM-user-17.0-b8f299d0e6.zip"
ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "local/firmware"
PIN = "5f43dcd86ab4a2054bbe13ac00bec0367249afb700d265629ad37ed7dcf4f161"
TARGETS = ("dtbo", "vendor_boot", "boot", "vendor_dlkm", "android_esp", "uefi")


def varint(buf, i):
    n = 0
    for shift in range(0, 70, 7):
        v = buf[i]
        i += 1
        n |= (v & 127) << shift
        if v < 128:
            return n, i
    raise ValueError("invalid varint")


def fields(buf):
    out = {}
    i = 0
    while i < len(buf):
        tag, i = varint(buf, i)
        if tag & 7 == 0:
            value, i = varint(buf, i)
        elif tag & 7 == 2:
            size, i = varint(buf, i)
            value = buf[i:i+size]
            i += size
            if i > len(buf):
                raise ValueError("truncated field")
        else:
            raise ValueError(f"unexpected tag {tag}")
        out.setdefault(tag >> 3, []).append(value)
    return out


def inspect(data, properties):
    meta = re.search(rb'ota-property-files=payload_metadata\.bin:(\d+):(\d+),payload\.bin:(\d+):(\d+),payload_properties\.txt:(\d+):(\d+)', data)
    if not meta:
        raise ValueError("missing OTA range table")
    off, mlen, start, plen, prop, n = map(int, meta.groups())
    magic, version, length, sig = struct.unpack_from(">4sQQI", data, off)
    if (magic, version, start, mlen) != (b'CrAU', 2, off, 24+length+sig):
        raise ValueError("unexpected OTA layout")
    attrs = dict(line.split("=", 1) for line in properties.splitlines())
    digest = hashlib.sha256(data[off:off+24+length]).digest()
    if (digest.hex() != PIN or digest != base64.b64decode(attrs["METADATA_HASH"])
            or int(attrs["METADATA_SIZE"]) != 24+length or int(attrs["FILE_SIZE"]) != plen
            or (off, prop, n) != (5348, 10839974977, 157)):
        raise ValueError("wrong OTA metadata")
    pb = fields(data[off+24:off+24+length])
    parts = {}
    for item in pb[13]:
        p = fields(item)
        name = p[1][0].decode()
        info = fields(p[7][0])
        ops = [fields(op) for op in p.get(8, [])]
        parts[name] = (info[1][0], info[2][0].hex(), ops)
    return pb.get(3, [4096])[0], off+mlen, parts


def get_range(name, offset, size, online):
    path = CACHE / name
    if not path.exists() or path.stat().st_size != size:
        if not online:
            raise ValueError(f"missing or incomplete {name}, use --fetch")
        tmp = path.with_suffix(".part")
        for url in (URL.replace("bn.d.", "cdnorg.d."), URL):
            result = subprocess.run(["curl", "-q", "-fsS", "--max-time", "180",
                "--max-filesize", str(size), "--range", f"{offset}-{offset+size-1}",
                "-o", str(tmp), url])
            if result.returncode == 0 and tmp.stat().st_size == size:
                tmp.replace(path)
                break
        else:
            raise OSError(f"download failed for {name}")
    return path.read_bytes()


def unpack(part, block, data):
    size, sha, ops = part
    image = bytearray(size)
    first = ops[0][2][0]
    for op in ops:
        start = op[2][0] - first
        chunk = data[start:start + op[3][0]]
        if hashlib.sha256(chunk).digest() != op[8][0]:
            raise ValueError("operation hash mismatch")
        decoded = {0: bytes, 1: bz2.decompress, 8: lzma.decompress}[op[1][0]](chunk)
        pos = 0
        for raw in op[6]:
            ext = fields(raw)
            dest, count = ext[1][0] * block, ext[2][0] * block
            if dest + count > size or pos + count > len(decoded):
                raise ValueError("invalid extent")
            image[dest:dest+count] = decoded[pos:pos+count]
            pos += count
        if pos != len(decoded):
            raise ValueError("unused bytes")
    if hashlib.sha256(image).hexdigest() != sha:
        raise ValueError("partition hash mismatch")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download missing OTA ranges")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True, parents=True)
    head = get_range("ota-start.bin", 0, 4194304, args.fetch)
    props = get_range("payload_properties.range", 10839974977, 157, args.fetch)
    block, base, parts = inspect(head, props.decode())
    report = dict(url=URL, metadata_sha256=PIN, block_bytes=block,
                  ota=head[69:802].decode().splitlines(), partitions={})
    for name, (size, sha, ops) in parts.items():
        start = base + ops[0][2][0]
        count = sum(op[3][0] for op in ops)
        report["partitions"][name] = dict(size=size, sha256=sha, zip_offset=start,
            compressed_bytes=count, operations=len(ops), verified=False)
    for name in TARGETS:
        row = report["partitions"][name]
        data = get_range(name+".range", row["zip_offset"], row["compressed_bytes"], args.fetch)
        image = unpack(parts[name], block, data)
        (CACHE / (name + ".img")).write_bytes(image)
        row["verified"] = True
        print(name, len(image), row["sha256"])
    out = ROOT / "research/ota.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
