"""Compare three independent evidence classes without producing any handoff data."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from intervals import MIB, coverage_ceiling, geometry, need, page_runs, synthetic, total

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "2f"), str(HERE.parent)]
import contract
import records

PINS = {
    "sources.json": "962bbae750dce18a279be7835b3b79c63e1b73730dc201a57d11cb0ecc1d728c",
    "../2i/plans.json": "2bb3aea5268c6da243d63a867930f17eb7b6b8068e3c33e7c292e43dc1f50870",
    "../2i/upstream.json": "538d339007b82d07ac782bd7ea056ec762e78046b1891bde1e570229d62d9f96",
}


def checked(name):
    raw = (HERE / name).read_bytes().replace(b"\r\n", b"\n")
    need(sha256(raw).hexdigest() == PINS[name], "archive drift")
    return json.loads(raw)


def static(board, pin, origin):
    common = contract.sample(board, pin, origin)
    prior = checked("../2i/plans.json")[board]["description"]
    old = records.load("geometry.json")["static"][board]
    need(prior["sample"] == pin == old["sha256"] and old["runtime_map"] is None, "identity")
    layout = contract.static_layout(common)
    banks = [(a, b - a) for a, b in layout["banks"]]
    shape = geometry(banks)
    need(shape["raw_ranges"] == prior["shared"]["memory_ranges"] == 3
         and "ADT requires one DRAM range" in prior["blockers"], "generator boundary")
    fixed = [(a, b) for a, b, _ in layout["fixed"]]
    for page in (4096, 16384):
        prev = old["per_granule"][str(page)]
        need(not prev["misaligned_fixed"] and total(page_runs(fixed, page)) == total(fixed)
             == prev["counts"]["fixed"] * page, "reservation accounting")
    need(set(layout["requests"]) == set(old["pending"]) and layout["unknown"] == old["unknown"],
         "unresolved reservations")
    limit = coverage_ceiling(banks)
    return dict(source=origin, sample=pin, geometry=shape,
                raw_coverage_upper_bound=limit, minimum_raw_shortfall=shape["total_bytes"] - limit,
                fixed_intervals=len(fixed), fixed_bytes=total(fixed),
                pending_requests=len(layout["requests"]),
                requested_bytes=sum(q[0] for q in layout["requests"].values()),
                placeholders=len(layout["unknown"]), disabled=len(layout["disabled"]),
                runtime_ownership=None, usable_bytes=None, handoff_allowed=False)


def virtual(capture):
    expected = contract.capture()
    need(capture == expected and json.dumps(capture, sort_keys=True) == json.dumps(expected, sort_keys=True),
         "not the pinned 2F observation")
    rows = capture["rows"]
    ram = []
    selected = []
    for _, kind, start, _, count, attr in rows:
        a, b = contract.span(start, count, "efi-pages")
        if kind not in (11, 12):
            ram.append((a, b - a))
        if kind == 7 and attr == 8:
            selected.append((a, b))
    prior = records.load("geometry.json")["virt"]
    rounded = {}
    for page in (4096, 16384):
        size = total(page_runs(selected, page))
        need(size == prior[str(page)]["whole_uniform_bytes"], "2G disagreement")
        rounded[str(page)] = size
    return dict(source=capture["source"], descriptors=len(rows), mmio_descriptors=len(rows) - len(ram),
                non_mmio=geometry(ram), type7_attr8=geometry([(a, b - a) for a, b in selected]),
                whole_type7_attr8_bytes=rounded, ownership=None, handoff_allowed=False)


def fixture():
    """Dimensioned synthetic byte offsets. No values are taken from a device."""
    return dict(source="synthetic", page=16384, banks=[(0, 128 * MIB), (160 * MIB, 96 * MIB)],
                owners=[(0, 128 * MIB), (160 * MIB, 96 * MIB)], fixed=[], requests=[],
                mmio=[], unknown=[], window=(0, 256 * MIB), slots=1, used=4 * MIB,
                excluded=[(128 * MIB, 32 * MIB)])


def report():
    specs = checked("sources.json")
    up = checked("../2i/upstream.json")
    expected = {"UniXNU/UniXNU": up["framework"], "apple-oss-distributions/xnu": up["os"]["xnu_revision"],
                "UniXNU/DarwinBoot": up["candidates"]["DarwinBoot"]["gitlink"]}
    need({k: v["revision"] for k, v in specs.items()} == expected, "revision mismatch")
    result = {b: static(b, pin, "static-ota") for b, pin in contract.BOARDS.items()}
    single = fixture()
    single.update(banks=[(0, 256 * MIB)], owners=[(0, 256 * MIB)], excluded=[])
    return dict(static=result, virtual=virtual(contract.capture()),
                synthetic=dict(single=synthetic(**single), split=synthetic(**fixture())),
                hardware_tested=[], boot_artifacts_generated=False)


if __name__ == "__main__":
    output = json.dumps(report(), indent=2) + "\n"
    need(output == (HERE / "results.json").read_text("ascii"), "result drift")
    print("2J: two static samples, one virtual snapshot, two synthetic cases. No handoff.")
