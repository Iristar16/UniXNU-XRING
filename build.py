"""Build host-side DTBs and compare static board descriptions. No target I/O."""
import json
import re

import board
import fetch
import ota

CACHE = ota.CACHE
REFS = fetch.REFS
OUT = ota.ROOT / "research"


def nodes(text, selector):
    """Select named blocks in dtc's tab-indented, canonical DTS output."""
    pattern = r"(?m)^(\t+)(?:[\w]+: )?(" + selector + r") \{\n(.*?)^\1\};"
    return [(m[2], m[3]) for m in re.finditer(pattern, text, re.S)]


def one(text, selector):
    matches = nodes(text, selector)
    board.check(len(matches) == 1, f"{selector} matched {len(matches)} nodes")
    return matches[0][1]


def cells(body, name):
    match = re.search(r"(?m)^\t+"+re.escape(name)+r" = <([^>]+)>;", body)
    if not match:
        raise ValueError("missing cells for "+name)
    return [int(s, 0) for s in match[1].split()]


def regions(body):
    c = cells(body, "reg")
    board.check(len(c) % 4 == 0, "expected 64-bit address and size")
    return [dict(start=hex(a << 32 | b), size=hex(h << 32 | l))
            for a, b, h, l in zip(c[::4], c[1::4], c[2::4], c[3::4])]


def contains(region, address):
    start = int(region["start"], 16)
    return start <= address < start + int(region["size"], 16)


def profile(text):
    result = {"model": re.search(r'(?m)^\tmodel = "([^"]+)";', text)[1]}
    result["cpu_reg"] = [hex(cells(cpu, "reg")[-1]) for _, cpu in nodes(text, "cpu@\\w+")]
    result["psci_method"] = re.search(r'method = "([^"]+)"', one(text, "psci"))[1]
    result["timer_ppi"] = cells(one(text, "timer"), "interrupts")[1::3]
    result["memory"] = regions(one(text, "memory@\\w+"))
    for key, name in [("gic","interrupt-controller"), ("ufs","(?:dwc_ufs|ufshc)"),
                      ("dwc3","(?:dwc3|usb)"), ("gpu","gpu")]:
        body = one(text, name+"@\\w+")
        result[key] = regions(body)
        if key == "gpu":
            result["gpu_irq_names"] = re.findall(r'"([^"]+)"',
                re.search(r"interrupt-names = (.*);", body)[1])
            result["gpu_spi"] = cells(body, "interrupts")[1::3]
    return result


def yingtian(text):
    row = profile(text)
    row["cluster_counts"] = [len(nodes(body, "core[0-9]+"))
                             for _, body in nodes(one(text,"cpu-map"), "cluster[0-9]+")]
    row["dpu"] = regions(one(text, "dpu@\\w+"))
    row["touch_bus"] = cells(one(text, "spi@CF130000"), "bus-num")[0]
    row["smmu_v3_nodes"] = text.count('compatible = "arm,smmu-v3";')
    row["reservations"] = {}
    for name, body in nodes(one(text, "reserved-memory"), r"[\w,-]+"):
        item = dict(no_map="no-map;" in body, disabled='status = "disabled";' in body)
        if "\treg = " in body:
            item["regions"] = regions(body)
        if "\talloc-ranges = " in body:
            item["dynamic_size_cells"] = cells(body, "size")
        row["reservations"][name] = item
    return row


def compile_dts(source, target):
    board.tool("dtc", "-q", "-I", "dts", "-O", "dtb", "-i", "../refs/UniXNU-xring-o1-common/dts",
               "-o", target + ".dtb", source)
    board.tool("dtc", "-q", "-I", "dtb", "-O", "dts", "-o", target + ".dts", target + ".dtb")
    return (CACHE / (target + ".dts")).read_text(encoding="utf8")


def main():
    fetch.sources()
    ota.main()
    board.main()
    text = (CACHE / "q81a.dts").read_text(encoding="utf8")
    q = yingtian(text)
    rebuilt = compile_dts("q81a.dts", "q81a-rebuilt")
    roundtrip = yingtian(rebuilt) == q
    board.check(roundtrip, "Q81A round-trip")
    devices = {"yingtian": q}
    for ref in ("violin", "jinghu"):
        dts = compile_dts(f"../refs/UniXNU-{ref}/dts/{ref}.dts", ref)
        devices[ref] = profile(dts)
    shim = (REFS / "uefi-violin/BootShim/BootShim.S").read_text(encoding="utf8")
    observed = int(re.search(r"LOAD_PC=(0x[0-9a-fA-F]+) on violin", shim)[1], 16)
    conflicts = [name for name, item in q["reservations"].items()
                 if item["no_map"] and not item["disabled"]
                 and any(contains(area, observed) for area in item.get("regions", []))]
    report = {"evidence": "offline-device-tree-only", "physical_devices_tested": [],
              "q81a_roundtrip_selected_properties": roundtrip,
              "violin_documented_entry": hex(observed), "overlap_on_static_q81a": conflicts,
              "devices": devices}
    (OUT/"comparison.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8", newline="\n")
    print("Offline DTS checks:", list(devices), "violin entry conflicts:", conflicts)


if __name__ == "__main__":
    main()
