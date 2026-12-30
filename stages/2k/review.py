"""Verify selected source dependencies and disprove scalar substitutions offline."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2j"))
from intervals import geometry, need, ranges, total

PINS = {
    "sites.json": "16fe07d5b08704e16b7f95b87d022d8614b122ce8a59ccbb31ee98bf504b8271",
    "graph.json": "5d92c74820f331fa3086f3cb0d6555c32513ada4307dc489727764ca33dba6c1",
    "../2j/results.json": "98502f90ee9b60fbd4dafc9be2eae0f675588bed544a5246aae4df724db08388",
    "../evidence/common.json": "5f304535ccddc6325a73a39a0a572a8e0dd93a7f0596a05b84422f299a25e57b",
}


def read(name):
    data = (HERE / name).read_bytes().replace(b"\r\n", b"\n")
    need(sha256(data).hexdigest() == PINS[name], "input drift")
    return json.loads(data)


def closure(graph, start):
    seen = {start}
    while True:
        more = {b for a, b, _, _ in graph["edges"] if a in seen} - seen
        if not more:
            return seen
        seen.update(more)


def verify(graph, sites):
    edges = graph["edges"]
    need(len(edges) == len({tuple(e) for e in edges}) == 27, "edge count")
    for a, b, _, refs in edges:
        need(a not in closure(graph, b), "cycle")
        need(refs, "missing reference")
        for ref in refs.split():
            key, span = ref.split(":")
            repo, file = graph["files"][key].split(":")
            lo, *rest = map(int, span.split("-"))
            hi = rest[0] if rest else lo
            need(0 < lo <= hi, "source range")
            if key not in {"machine", "booter"}:
                need(file in sites[repo]["hits"], "untracked consumer")
    physical = closure(graph, "dram_pair")
    managed = closure(graph, "boot_args")
    need({"mapping", "bd", "radix", "free_mask", "tag_cells", "core_dump", "physmap_end",
          "debug_tools"} <= physical, "physical dependency")
    need({"isphysmem", "booter_stats"} <= managed, "managed dependency")
    need(physical & managed == {"outside_filter", "adoption", "reported_bytes"}, "mixed roles")
    need({"arm_init", "arm_init_sptm"} == {rel for _, b, rel, _ in edges if b == "dram_pair"},
         "init paths")


def classify(banks):
    """Size-only counterexamples. No output addresses or mapping instructions."""
    extent = ranges(banks)
    shape = geometry(banks)
    return dict(sum_false_positive=shape["false_inclusion_bytes"],
                sum_false_negative=shape["omitted_bytes"],
                span_false_positive=shape["span_bytes"] - total(extent),
                bd_zero_guard_if_called=extent[0][0] == 0,
                runtime_ownership=None)


def compare(common, prior):
    need(set(common["inputs"]) == set(prior["static"]) == {"Q18", "Q81A"}, "boards")
    banks = [(int(r["start"], 16), int(r["size"], 16)) for r in common["common"]["memory"]]
    for board, sample in prior["static"].items():
        need(sample["sample"] == common["inputs"][board] and sample["source"] == "static-ota", "source")
        need(sample["geometry"] == geometry(banks), "geometry")
        need(sample["runtime_ownership"] is None and sample["usable_bytes"] is None
             and sample["handoff_allowed"] is False, "ownership")
    return classify(banks)


def report():
    sites, graph = read("sites.json"), read("graph.json")
    verify(graph, sites)
    return compare(read("../evidence/common.json"), read("../2j/results.json"))


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True))
