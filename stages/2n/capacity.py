"""Read public DTS capacity totals without reconstructing addresses.

No device access, SKU inference, real memory-map generation, or handoff authorization.
"""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "sources.json").read_bytes())
GIB = 1 << 30


def need(condition, message):
    if not condition:
        raise ValueError(message)


def verify_file(data, record):
    need(sha256(data).hexdigest() == record["sha256"], "public input SHA-256 differs")
    blob = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    need(blob == record["git_blob"], "public input blob differs")


def static_memory_aggregate(text):
    """Consume size cells only; neither convert nor return address cells."""
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    marker = re.search(r"\bxring_o3_memory\s*:\s*memory@\w+\s*\{([^{}]*)\}", text, re.S)
    need(marker is not None, "expected static memory node absent")
    prefix = text[:marker.start()]
    addr = re.findall(r"#address-cells\s*=\s*<(\d+)>\s*;", prefix)
    size = re.findall(r"#size-cells\s*=\s*<(\d+)>\s*;", prefix)
    need(addr == ["2"] and size == ["2"], "ambiguous or unsupported cell widths")
    node = marker.group(1)
    need(re.search(r'device_type\s*=\s*"memory"\s*;', node) is not None, "node type")
    reg = re.findall(r"\breg\s*=\s*([^;]+);", node, re.S)
    need(len(reg) == 1, "reg property ambiguity")
    body = reg[0]
    tokens = re.findall(r"0x[0-9a-fA-F]+|\b\d+\b", body)
    rest = re.sub(r"0x[0-9a-fA-F]+|\b\d+\b", "", body)
    need(re.fullmatch(r"[<>,\s]*", rest) is not None, "non-literal reg cell")
    need(len(tokens) >= 4 and len(tokens) % 4 == 0, "incomplete cell tuple")
    total = 0
    for i in range(0, len(tokens), 4):
        high, low = (int(value, 0) for value in tokens[i + 2:i + 4])
        need(0 <= high < (1 << 32) and 0 <= low < (1 << 32), "invalid size cell")
        length = (high << 32) + low
        need(length > 0, "zero-size region")
        total += length
    return {"region_count": len(tokens) // 4, "total_bytes": total,
            "address_cell_count": 2, "size_cell_count": 2}


def board_markers(data):
    readme = data["branch-readme.md"]
    rows = [line for line in readme.splitlines()
            if "lhasa-x-oss" in line and "Xiaomi 18 Fold / Xiaomi Pad 9 Pro Max" in line]
    need(len(rows) == 1 and "release-26-O3" in rows[0], "official branch row drift")
    layout = data["dtbo.layout"]
    result = {}
    for board, kind, codename, stem in (
        ("Q81A", "PAD", "yingtian", "q81a-pad"),
        ("Q18", "PHONE", "lhasa", "q18-phone"),
    ):
        dtsi = data[stem + ".dtsi"]
        dtso = data[board.lower() + "-overlay.dtso"]
        need(f"# {board} {kind.title()} Overlay Config" in layout, "layout label")
        need(f'model = "XiaoMi Xring_o3 {board} {kind}";' in dtsi, "public model label")
        need(f'compatible = "XiaoMi,Xring_o3-{board.lower()}-{kind.lower()}";' in dtsi,
             "public compatible label")
        need(f'compatible = "xiaomi-touch-{codename}";' in dtso, "public touch marker")
        result[board] = {"public_board_kind": kind.lower(),
                         "public_touch_codename": codename}
    need("| shuntian-x-oss | Xiaomi Pad 9 Pro |" in readme,
         "distinct Pro branch source")
    return result


def synthetic_capacity_cases():
    """Arithmetic illustrations only, with sizes rather than physical intervals."""
    def count(lengths):
        return {"total_gib": sum(lengths), "region_count": len(lengths)}

    def hypothetical(nominal, unavailable):
        need(0 <= unavailable <= nominal, "invalid synthetic accounting")
        return {"nominal_gib": nominal, "not_counted_gib": unavailable,
                "illustrative_visible_gib": nominal - unavailable,
                "same_hypothetical_static_description_gib": 8}

    return {"scope": "invented arithmetic, not product evidence",
            "equal_sum_different_region_count": [count([8]), count([2, 3, 3])],
            "equal_visible_different_nominal": [hypothetical(8, 2), hypothetical(16, 10)]}


def prior_public_snapshots(root):
    records = {}
    for path, digest in MANIFEST["prior_project"]["required_sha256"].items():
        blob = (root / path).read_bytes()
        need(sha256(blob).hexdigest() == digest, "prior published evidence changed")
        records[path] = json.loads(blob)
    static = records["stages/2j/results.json"]
    common = records["stages/evidence/common.json"]
    need(not static["hardware_tested"] and not common["hardware_tested"], "unexpected hardware scope")
    need(len(common["common"]["memory"]) == 3, "prior shared region count")
    result = {}
    for board in ("Q81A", "Q18"):
        info = static["static"][board]
        need(info["source"] == "static-ota", "wrong source type")
        need(info["runtime_ownership"] is None and info["usable_bytes"] is None,
             "unexpected runtime statement")
        geo = info["geometry"]
        need(not info["handoff_allowed"], "unexpected handoff")
        need(type(geo["raw_ranges"]) is int and geo["raw_ranges"] > 0, "invalid prior range count")
        result[board] = {"scope": "static OTA sample",
                         "region_count": geo["raw_ranges"],
                         "total_bytes": geo["total_bytes"],
                         "runtime_ownership": None,
                         "runtime_usable_bytes": None,
                         "handoff_allowed": False}
    return result, len(common["common"]["reserved"])


def run(inputs, root):
    data = {}
    for name, record in MANIFEST["public_source_inputs"].items():
        raw = (inputs / name).read_bytes()
        verify_file(raw, record)
        data[name] = raw.decode("utf-8")
    boards = board_markers(data)
    source_memory = static_memory_aggregate(data["xring-o3-basic.dts"])
    need(source_memory["region_count"] == 3 and source_memory["total_bytes"] == 8 * GIB,
         "public common static aggregate differs")
    prior, reservation_count = prior_public_snapshots(root)
    need(all(x["region_count"] == source_memory["region_count"]
             and x["total_bytes"] == source_memory["total_bytes"] for x in prior.values()),
         "prior snapshot totals differ from public source")
    ddr = data["ddr-info.dtsi"]
    need('compatible = "xring,ddr_info";' in ddr, "public DDR info marker")
    return {
        "schema": MANIFEST["schema"],
        "scope": "public board-family and aggregate static memory evidence only",
        "official_branch_groups_retail_names": ["Xiaomi 18 Fold", "Xiaomi Pad 9 Pro Max"],
        "public_board_markers": boards,
        "official_product_listing": MANIFEST["web_observation"],
        "public_common_source_memory": source_memory,
        "prior_static_ota_snapshots": prior,
        "prior_reserved_node_count": reservation_count,
        "public_ddr_info_node_is_not_a_verified_sku_list": True,
        "synthetic_examples": synthetic_capacity_cases(),
        "specific_unit_board_binding": None,
        "verified_nominal_ram_skus": None,
        "target_runtime_ram_map": None,
        "target_runtime_usable_bytes": None,
        "handoff_allowed": False,
        "hardware_accessed": False,
        "address_values_exported": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--repo", type=Path, default=HERE.parent.parent)
    args = parser.parse_args()
    print(json.dumps(run(args.inputs, args.repo), indent=2, sort_keys=True))
