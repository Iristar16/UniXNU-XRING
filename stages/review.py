"""Verify the portable evidence, optionally checking separate, locally rebuilt inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

import records

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE / s) for s in ("2e", "2f", "2g")]
import verify as replay
import contract
import granules
import test_contract
import test_granules


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_bytes())


def review_inputs(folder, common, differences):
    """This path requires the real merged blobs. No digest-only fallback."""
    hashes = differences["input_sha256"]
    for name, path in (("pad", "firmware/q81a.dtb"), ("fold", "lhasa/q18.dtb"),
                       ("proxy", "xring-matrix/work/Q18.dtb")):
        check(sha256((folder/path).read_bytes()).hexdigest() == hashes[name], name)
    check(read(folder/"o3-2d/common.json") == common, "rebuilt descriptors")
    rebuilt = read(folder/"lhasa/comparison.json")
    for key in ("input_sha256", "base_sha256", "changed_overlay", "subtrees", "proxy_delta"):
        check(rebuilt[key] == differences[key], key)
    wiring = read(folder/"lhasa/wiring.json")
    values = [wiring[board].pop("u3-eye-param-host") for board in ("pad", "fold")]
    check(values[0] != values[1] and differences["usb_tuning_differs"], "USB tuning")
    check(wiring == differences["wiring"], "wiring")
    print("Local DTBs and rebuilt 2C/2D reports match.")


def review():
    for name in records.DIGESTS:
        records.raw(name)
    checks = records.load("tests.json")
    matrix = records.load("matrix.json")["boards"]
    diff = records.load("differences.json")
    common = records.load("common.json")
    base = read(ROOT/"research/board.json")
    hashes = diff["input_sha256"]
    check(hashes["pad"] == matrix["Q81A"]["sha256"] == base["merged"]["sha256"], "Q81A")
    check(hashes["proxy"] == matrix["Q18"]["sha256"] != hashes["fold"], "Q18 proxy")
    check(records.replay()["inputs"] == common["inputs"], "firmware identities")
    check(diff["base_sha256"] == base["vendor_boot"]["dtb_sha256"], "base DTB")
    entry = base["dtbo"]["entries"][6]
    check(diff["overlay_count"] == len(base["dtbo"]["entries"]) == 11 and
          diff["changed_overlay"] == [[entry["id"], entry["rev"], entry["model"]]] and
          diff["selected"]["sha256"] != entry["sha256"], "Q18 overlay")
    check(diff["added_preset"] == 4 and list(diff["proxy_delta"].values()) == [["preset"]], "proxy")
    passed = checks["passed"]
    check(passed["2B"] == ["Q81A: identity present, no handoff"] +
          [key + ": OtherBoard" for key in ("Q18", "Q1", "O81A", "O80", "model", "compatible")]
          and passed["2C"] == ["independent lhasa Q18: OtherBoard"], "negative controls")
    check(not common["hardware_tested"] and not common["boot_tests"], "scope")
    check(len(passed["2D"]) == len(passed["2E"]) == 8, "host counts")
    check(checks["qemu_exit"] == checks["build_exit"] == {"2E": 0, "2F": 0}, "exit status")
    print("2B-2D: evidence links checked. No firmware execution.")

    ref = replay.expected(common["common"])
    text = records.raw("2e.txt").decode("ascii")
    check(len(ref) == 23 and len(replay.verify(text, ref)) == 67, "2E diagnostic")
    mutations = checks["rejected_2e_mutations"]
    check(len(mutations) == 4, "mutation count")
    for source, replacement in mutations:
        try:
            replay.verify(text.replace(source, replacement), ref)
        except ValueError:
            continue
        raise ValueError("accepted modified diagnostic")
    print("2E: one virtual observation, two static replays, four rejected mutations.")

    for stage, module in (("2F", test_contract), ("2G", test_granules)):
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        names = [test.id().split(".")[-1] for group in suite for test in group]
        check(sorted(names) == sorted(passed[stage]), "case inventory " + stage)
        check(unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful(), stage)
    actual = json.loads(json.dumps(granules.run()))
    check(actual == records.load("geometry.json"), "granule totals")
    print("2F-2G: 63 virtual descriptors and three granule sizes verified.")
    return common, diff


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", action="store_true", help="also require rebuilt local inputs")
    parser.add_argument("--capture", type=Path, help="also check an independent local 2F run")
    args = parser.parse_args()
    common, diff = review()
    if args.inputs:
        review_inputs(ROOT/"local", common, diff)
    if args.capture:
        pin = contract.sha(args.capture/"capture.json")
        fresh = contract.check_new_capture(args.capture, pin)
        print("New capture (internal consistency only):", len(fresh["rows"]), "descriptors")
