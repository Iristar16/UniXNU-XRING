"""Host-only O3 descriptor reader for the two measured FDT v17 layouts."""
import ctypes as ct
from pathlib import Path
import struct
import sys

# Reuse the 2C path decoder without running the comparison or any build.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lhasa"))
from compare import tree, board

GIC = "/soc/interrupt-controller@DDC00000"
RSV = "/reserved-memory"
LIMIT = 1 << 64


def require(ok, why):
    if not ok:
        raise ValueError(why)


def decode(blob):
    require(isinstance(blob, bytes) and 40 <= len(blob) <= 4 * 1024**2, "size")
    magic, size, body, names, rsv, ver, compat, _, ns, bs = struct.unpack_from(">10I", blob)
    require((magic, size, ver, compat) == (0xd00dfeed, len(blob), 17, 16), "header")
    require(rsv == 40 and body == 56 and blob[40:56] == bytes(16), "unsupported reserve map")
    require(body + bs == names and bs % 4 == 0 and names + ns == size, "layout")
    verify = ct.CDLL(str(board.TOOLS / "libfdt-1.dll")).fdt_check_full
    verify.argtypes = (ct.c_char_p, ct.c_size_t)
    verify.restype = ct.c_int
    require(verify(blob, len(blob)) == 0, "invalid FDT")
    try:
        return tree(blob)
    except (IndexError, KeyError, struct.error, UnicodeError) as exc:
        raise ValueError("invalid tree") from exc


def cells(data, count):
    require(len(data) == count * 4, "cell width")
    return struct.unpack(">" + "I"*count, data)


def ranges(data):
    require(data and len(data) % 16 == 0, "range width")
    out = []
    for start, size in struct.iter_unpack(">QQ", data):
        require(size and start + size < LIMIT, "invalid range")
        out.append({"start": hex(start), "size": hex(size)})
    return out


def reservations(t):
    require(t[RSV]["ranges"] == b"", "reserved translation")
    out = {}
    for path, p in t.items():
        if not path.startswith(RSV + "/"):
            continue
        name = path[len(RSV)+1:]
        require("/" not in name, "nested reservation")
        status = p.get("status", b"okay\0")
        require(status in (b"disabled\0", b"okay\0"), "reserved status")
        item = dict(disabled=status == b"disabled\0", no_map="no-map" in p,
                    reusable="reusable" in p)
        require(not (item["no_map"] and item["reusable"]), "inconsistent flags")
        require(all(p.get(k, b"") == b"" for k in ("reusable", "no-map")), "flag width")
        if "reg" in p:
            require(not {"size", "alloc-ranges", "alignment"}.intersection(p), "mixed allocation")
            item.update(kind="fixed", regions=ranges(p["reg"]))
        elif "size" in p:
            size = int.from_bytes(p["size"], "big")
            require(len(p["size"]) == 8 and size, "dynamic size")
            windows = ranges(p["alloc-ranges"])
            require(any(int(w["size"], 16) >= size for w in windows), "allocation window")
            item.update(kind="dynamic", size=hex(size), windows=windows)
            if "alignment" in p:
                n = int.from_bytes(p["alignment"], "big")
                require(len(p["alignment"]) == 8 and n and not n & (n-1), "alignment")
                item["alignment"] = hex(n)
        else:
            require(name == "pkvm_guest_firmware" and not p, "missing allocation")
            item.update(kind="placeholder")
        out[name] = item
    require(len(out) == 44, "reservation count")
    return out


def topology(t):
    cpu = {k:v for k,v in t.items() if k.startswith("/cpus/cpu@")}
    require(len(cpu) == 10, "cpu count")
    refs = {v["phandle"]:k for k,v in cpu.items()}
    require(len(refs) == 10, "cpu phandles")
    clusters, used = [], set()
    for i, count in enumerate((4, 4, 2)):
        cluster = []
        for j in range(count):
            ref = t[f"/cpus/cpu-map/cluster{i}/core{j}"]["cpu"]
            require(len(ref) == 4 and ref in refs and ref not in used, "cpu-map")
            used.add(ref)
            node = cpu[refs[ref]]
            reg = int.from_bytes(node["reg"], "big")
            require(len(node["reg"]) == 8 and reg == (4*i+j)*256, "cpu affinity")
            require(node["device_type"] == b"cpu\0" and node["status"] == b"okay\0"
                    and node["enable-method"] == b"psci\0", "cpu method")
            cluster.append(hex(reg))
        clusters.append(cluster)
    require(sum(k.startswith("/cpus/cpu-map/") for k in t) == 13, "map size")
    return clusters


def describe(t):
    """No board selection, hardware access, address allocation or boot decisions."""
    try:
        for k in ("/", "/soc", RSV, "/cpus"):
            require(cells(t[k]["#address-cells"], 1) == (2,) and
                    cells(t[k]["#size-cells"], 1) == ((0,) if k == "/cpus" else (2,)), "cells")
        require(t["/soc"]["ranges"] == b"", "bus translation")
        psci, timer, g = t["/psci"], t["/timer"], t[GIC]
        require(psci["compatible"] == b"arm,psci-1.0\0" and psci["method"] == b"smc\0", "PSCI")
        require(g["compatible"] == b"arm,gic-v3\0" and g["interrupt-controller"] == b"" and
                g["status"] == b"okay\0" and cells(g["#interrupt-cells"],1) == (3,), "GIC")
        regions = ranges(g["reg"])
        require(cells(g["reg"],8) == (0,0xddc00000,0,0x10000,0,0xddc80000,0,0x280000)
                and cells(g["redistributor-stride"],2) == (0,0x40000)
                and cells(g["#redistributor-regions"],1) == (1,), "GIC regions")
        require(timer["compatible"] == b"arm,armv8-timer\0" and
                timer["interrupt-parent"] == t["/"]["interrupt-parent"] == g["phandle"]
                and len(g["phandle"]) == 4, "timer parent")
        irq = cells(timer["interrupts"],12)
        require(irq[::3] == (1,)*4 and irq[1::3] == (13,14,11,10) and
                irq[2::3] == (0x3ff08,)*4, "timer interrupts")
        require([k for k in t if k.startswith("/memory@")] == ["/memory@0"]
                and t["/memory@0"]["device_type"] == b"memory\0", "memory")
        ram = ranges(t["/memory@0"]["reg"])
        require(len(ram) == 3, "bank count")
        for a,b in zip(ram, ram[1:]):
            require(int(a["start"],16) + int(a["size"],16) <= int(b["start"],16), "bank overlap")
        return dict(cpu_clusters=topology(t), psci=psci["method"][:-1].decode(),
                    timer_ppi=list(irq[1::3]), timer_flags=list(irq[2::3]), gic=regions,
                    redistributor_stride=hex(int.from_bytes(g["redistributor-stride"],"big")),
                    memory=ram, reserved=reservations(t))
    except KeyError as exc:
        raise ValueError(f"missing {exc}") from exc
