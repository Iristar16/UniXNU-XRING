"""Offline composition checks. No build actions, register operations or payloads."""
from copy import deepcopy
import json
import sys

from upstream import HERE, require, snapshot

sys.path[:0] = [str(HERE.parent), str(HERE.parent / "2h")]
import pages
import records

OS = "macos-27.3-26C5035r"
SOC = "research.o3"
MATRIX = "cbf72a2e67bd63d8790077f23bd873cbc6211469c75a33305d4353b6db3ecfb2"
BOARDS = {
    "Q81A": ("yingtian", "pad", "XiaoMi Xring_o3 Q81A PAD", "XiaoMi,Xring_o3-q81a-pad"),
    "Q18": ("lhasa", "fold", "XiaoMi Xring_o3 Q18 PHONE", "XiaoMi,Xring_o3-q18-phone"),
}


def merge(layers):
    """Mappings merge recursively. A later list replaces its predecessor."""
    out = {}
    for layer in layers:
        for key, value in layer.items():
            old = out.get(key)
            if isinstance(old, dict) and isinstance(value, dict):
                out[key] = merge([old, value])
            else:
                out[key] = deepcopy(value)
    return out


def resolve(layers, target):
    config = merge(layers)
    choices = config.pop("os_overrides", {})
    require(isinstance(choices, dict) and isinstance(choices.get(target, {}), dict), "override")
    override = deepcopy(choices.get(target, {}))
    remove = override.pop("remove", [])
    require(isinstance(remove, list) and all(isinstance(p, str) for p in remove), "remove list")
    config = merge([config, override])
    for path in remove:
        *parents, leaf = path.split(".")
        node = config
        for name in parents:
            node = node.get(name, {})
            require(isinstance(node, dict), "remove path")
        node.pop(leaf, None)
    return config


def order(dependencies, roots):
    """Return each reachable node once, after its providers."""
    require(isinstance(roots, list) and all(isinstance(k, str) for k in roots), "include list")
    result, active = [], []

    def visit(name):
        require(name in dependencies, "missing provider: " + name)
        if name in active:
            raise ValueError("cycle: " + " -> ".join(active + [name]))
        if name not in result:
            active.append(name)
            for provider in dependencies[name]:
                visit(provider)
            active.pop()
            result.append(name)

    for root in roots:
        visit(root)
    return result


def archive_plan(specs, selected, markers):
    """Only standalone kernel recipes. No script commands or embedded providers."""
    require(isinstance(markers, list) and all(isinstance(k, str) for k in markers), "archive list")
    needed = [k for k in selected if specs[k]["stage"] == "kernel" and specs[k]["recipe"]]
    names = []
    for marker in markers:
        require(marker.startswith("component:"), "unknown archive marker")
        name = marker.removeprefix("component:")
        require(name in needed and name not in names, "archive owner")
        names.append(name)
    graph = {k: specs[k]["dependencies"] for k in selected}
    ordered = [k for k in order(graph, names or needed) if k in needed]
    require(set(ordered) == set(needed), "incomplete archives")
    outputs = [file for k in ordered for file in specs[k]["outputs"]]
    require(len(set(outputs)) == len(outputs), "output conflict")
    return ordered


def evidence(board):
    require(board in BOARDS, "unknown board")
    device, key, model, compatible = BOARDS[board]
    diff = records.load("differences.json")
    shared = records.load("common.json")
    matrix = json.loads(pages.checked(HERE.parent / "2h/matrix.json", MATRIX))
    pin = diff["input_sha256"][key]
    require(shared["inputs"] == matrix["boards"] and shared["inputs"][board] == pin
            and pin != diff["input_sha256"]["proxy"], "sample provenance")
    identity = dict(id=board, device=device, model=model, compatible=compatible, sha256=pin)
    wiring = diff["wiring"][key]
    # These booleans describe properties in the sample, never peripheral presence.
    board_io = dict(ufs_pin_ref=bool(wiring["pinctrl-0"]),
                    usb_redriver_ref=bool(wiring["ssusb_redriver"]),
                    extra_dsi_ref="/soc/dsi_display1" in wiring["components"],
                    panel_owner=device, touch_owner=device)
    return identity, board_io, shared["common"], matrix


def proposal(board, setting):
    """Synthetic inputs to inspect, mutate and validate. No actual O3 profile exists here."""
    lock = snapshot()
    identity, io, _, _ = evidence(board)
    return {
        "framework": lock["framework"],
        "pins": {k: [c["source"], c["gitlink"]] for k, c in lock["candidates"].items()},
        "device": {"board": {"soc_source": SOC, "os_profile": OS, "identity": identity},
                   "peripherals": io,
                   "uefi": {"owner": identity["device"], "entry_hob": None, "fd": None}},
        "settings": [setting],
    }


def check_memory(memory_nodes):
    """One necessary input shape for devicetree.generate, without selecting a window."""
    require(len(memory_nodes) == 1 and len(memory_nodes[0]) == 1,
            "ADT requires one DRAM range")


def shared_summary(common):
    cpus = [len(group) for group in common["cpu_clusters"]]
    stride = int(common["redistributor_stride"], 16)
    span = int(common["gic"][1]["size"], 16)
    require(stride in (0x20000, 0x30000, 0x40000) and span == stride * sum(cpus),
            "redistributor geometry")
    require(common["psci"] in ("smc", "hvc"), "PSCI method")
    return dict(cpu_groups=cpus, psci=common["psci"], timer_ppi=common["timer_ppi"],
                gic_stride_bytes=stride, gic_slots=span // stride,
                memory_ranges=len(common["memory"]), reservations=len(common["reserved"]))


def plan(expected, request):
    lock = snapshot()
    identity, io, common, matrix = evidence(expected)
    require(isinstance(request, dict) and set(request) == {"framework", "pins", "device", "settings"}
            and isinstance(request["device"], dict), "request fields")
    require(request["framework"] == lock["framework"] == matrix["revisions"]["UniXNU/UniXNU"],
            "framework pin")
    specs = lock["candidates"]
    require(isinstance(request["pins"], dict) and set(request["pins"]) == set(specs), "source set")
    for name, spec in specs.items():
        require(request["pins"][name] == [spec["source"], spec["gitlink"]], "source: " + name)

    generic = {"arch": lock["arch"], "components": {"include": lock["include"]},
               "kernel": {"patch_series": lock["series"], "archives": [], "prelink": {}}}
    soc = {"shared": shared_summary(common)}
    device = request["device"]
    config = resolve([generic, soc, {"os": lock["os"]}, device], OS)
    require(all(isinstance(v, dict) for v in config.values()), "profile tables")
    require(set(config) == {"arch", "os", "components", "kernel", "shared", "board",
                            "peripherals", "uefi"}, "profile fields")
    require(config["board"] == {"soc_source": SOC, "os_profile": OS, "identity": identity},
            "board binding")
    require(config["peripherals"] == io and all(type(config["peripherals"][k]) is type(v)
                                                for k, v in io.items()), "peripheral ownership")
    require(config["uefi"] == {"owner": identity["device"], "entry_hob": None, "fd": None},
            "UEFI boundary")
    require(json.dumps(config["shared"], sort_keys=True) == json.dumps(soc["shared"], sort_keys=True),
            "shared resource conflict")
    require(config["os"] == lock["os"] and config["os"]["name"] == OS
            and config["os"]["xnu_revision"] == matrix["revisions"]["apple-oss-distributions/xnu"],
            "OS or XNU pin")
    arch = config["arch"]
    require(set(arch) == {"name", "page_size"} and arch["name"] == config["os"]["arch"], "arch")
    kernel = config["kernel"]
    require(set(kernel) == {"patch_series", "archives", "prelink"}
            and kernel["patch_series"] == lock["series"], "series order")
    page = pages.select(request["settings"], pages.size(arch["page_size"]))
    require(any(r["native"] and r["hw"] == r["vm"] == page for r in matrix["rows"]), "2H pair")
    # One normalized optional prelink override, never an arbitrary command line.
    prelink = kernel["prelink"]
    require(isinstance(prelink, dict) and set(prelink) <= {"page_bytes"}
            and pages.size(prelink.get("page_bytes", page)) == page,
            "prelink page conflict")

    graph = {k: v["dependencies"] for k, v in specs.items()}
    require(set(config["components"]) == {"include"}, "component fields")
    selected = order(graph, config["components"]["include"])
    require(set(selected) == set(lock["include"]), "component set")
    archives = archive_plan(specs, selected, kernel["archives"])
    # Logical review dependencies only. A firmware reference is not a kernel component.
    device_id = "board." + identity["device"]
    graph.update({
        SOC: ["arm64e"], "arm64e": [], OS: ["arm64e"], device_id: [SOC, OS],
        "adt.check": [device_id, "ArmDTPlatform", "ArmCpu"],
        "uefi.check": [device_id, "DarwinBoot"],
        "kernel.check": [OS, *archives, "XnuPrelink"],
        "review": ["adt.check", "uefi.check", "kernel.check"],
    })
    review = order(graph, ["review"])
    blockers = ["no board firmware or entry HOB evidence", "no runtime memory ownership",
                "no O3 translation capability evidence", "no target build or boot"]
    try:
        check_memory([common["memory"]])
    except ValueError as error:
        blockers.append(str(error))
    return dict(board=expected, sample=identity["sha256"], peripherals=io, shared=config["shared"],
                kernel_page_bytes=page, prelink_page_bytes=page, selected=selected,
                kernel_recipes=archives, review_dependencies=graph, review_order=review,
                blockers=blockers,
                hardware_tested=False, handoff_allowed=False)


def report():
    return [plan(b, proposal(b, setting)) for b in BOARDS for setting in ("y", "n")]


def archive():
    """Keep one graph per board and list only the fields that vary with the page mode."""
    result = {}
    for row in report():
        mode = {k: row.pop(k) for k in ("kernel_page_bytes", "prelink_page_bytes")}
        board = row.pop("board")
        entry = result.setdefault(board, {"description": row, "modes": []})
        require(entry["description"] == row, "mode-dependent graph")
        entry["modes"].append(mode)
    return result


if __name__ == "__main__":
    actual = json.dumps(archive(), indent=2) + "\n"
    require(actual == (HERE / "plans.json").read_text("ascii"), "plan drift")
    print("2I: four offline plans match. All direct handoffs blocked.")
