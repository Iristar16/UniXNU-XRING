"""Offline source-path logic. Never consume target addresses, emit configurations or run XNU."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "sources.json": "ac75a879a61b75d75acc6c624fedc34be595040dd7a2628f23644e05a11a88db",
    "../2h/matrix.json": "cbf72a2e67bd63d8790077f23bd873cbc6211469c75a33305d4353b6db3ecfb2",
    "../2i/plans.json": "2bb3aea5268c6da243d63a867930f17eb7b6b8068e3c33e7c292e43dc1f50870",
    "../2k/graph.json": "5d92c74820f331fa3086f3cb0d6555c32513ada4307dc489727764ca33dba6c1",
    "../2k/sites.json": "16fe07d5b08704e16b7f95b87d022d8614b122ce8a59ccbb31ee98bf504b8271",
}


def read(name):
    data = (HERE / name).read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError("evidence drift")
    return json.loads(data)


def conjunction(*terms):
    if not terms or any(v is not None and type(v) is not bool for v in terms):
        raise ValueError("expected explicit three-state facts")
    return False if False in terms else None if None in terms else True


def trace(*, selected, entered, caller, before_kmem, aligned, zero_base):
    # entered includes prior successful initialization and a valid nonempty DRAM size.
    early = conjunction(selected, entered, caller, before_kmem)
    guard = conjunction(early, aligned)
    return dict(early_bd=early, guard=guard, zero_conflict=conjunction(guard, zero_base))


def callers(*, fixed_log, valid_log, boot_cpu, soc_present, master_match, valid_reg, pio_present):
    """Local edge conditions only, assuming control reaches each site independently."""
    conjunction(fixed_log, valid_log)
    if fixed_log is True or valid_log is True:
        log = True
    elif fixed_log is False and valid_log is False:
        log = False
    else:
        log = None
    return dict(console=log, controller=conjunction(boot_cpu, soc_present, master_match, valid_reg),
                cpu_pio=conjunction(pio_present))


def selection(spec):
    # Only the three positive file conditions from the pinned ARM_EXTRAS_BASE.
    opts = set(spec["options"])
    required = spec["required"]
    return {path: set(names) <= opts for path, names in required.items()}


def boards(matrix, plans):
    if set(matrix["boards"]) != set(plans) or set(plans) != {"Q81A", "Q18"}:
        raise ValueError("boards")
    result = {}
    for name, plan in plans.items():
        desc = plan["description"]
        if desc["sample"] != matrix["boards"][name] or desc["shared"]["memory_ranges"] != 3:
            raise ValueError("sample")
        result[name] = {}
        for row in matrix["rows"]:
            if row["native"] is True and row["hw"] == row["vm"]:
                if row["O3"] is not None:
                    raise ValueError("runtime inference")
                result[name][str(row["hw"])] = dict(direct_input=False, actual_guard=None, zero_conflict=None)
        if set(result[name]) != {"4096", "16384"}:
            raise ValueError("page candidates")
    return result


def report():
    spec, matrix, plans, graph, sites = map(read, PINS)
    if spec["revisions"] != matrix["revisions"] or spec["revisions"] != sites["revisions"]:
        raise ValueError("revision")
    if not {"nonzero_guard", "early_direct_or_wrapper"} <= {e[2] for e in graph["edges"]}:
        raise ValueError("missing 2K dependency")
    files = selection(spec)
    # Projection of one early caller. Unknown alternatives are never treated as absent.
    baseline = dict(selected=files["osfmk/arm/arm_init.c"] and files["osfmk/arm/pmap/pmap.c"],
                    entered=True, caller=True, before_kmem=True, aligned=True, zero_base=True)
    changes = dict(early_zero={}, early_nonzero=dict(zero_base=False), unknown_base=dict(zero_base=None),
                   missing_caller=dict(caller=False), unknown_caller=dict(caller=None),
                   kmem_or_later=dict(before_kmem=False), alignment_failure=dict(aligned=False),
                   prior_unknown=dict(entered=None), sptm_template=dict(selected=files["osfmk/arm64/sptm/pmap/pmap.c"]
                       and files["osfmk/arm64/sptm/arm_init_sptm.c"]))
    unknown = dict(fixed_log=None, valid_log=None, boot_cpu=True, soc_present=True, master_match=None,
                   valid_reg=None, pio_present=None)
    samples = dict(unknown={}, no_properties=dict(fixed_log=False, valid_log=False, master_match=False,
                                                 pio_present=False),
                   valid_log=dict(fixed_log=False, valid_log=True), secondary=dict(boot_cpu=False),
                   matched_controller=dict(master_match=True, valid_reg=True))
    return dict(template_files=files, local_edges={k: callers(**(unknown | v)) for k, v in samples.items()},
                synthetic={k: trace(**(baseline | v)) for k, v in changes.items()},
                static=boards(matrix, plans), hardware_tested=[], handoff_allowed=False)


if __name__ == "__main__":
    if report() != json.loads((HERE / "results.json").read_bytes()):
        raise SystemExit("2L result mismatch")
    print("2L: template and synthetic cases match. Both boards remain unknown.")
