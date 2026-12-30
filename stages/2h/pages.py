"""Conditional ARM64 source model. All sizes are in bytes. No device access."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMALL, LARGE = 4096, 16384
SIZES = (SMALL, LARGE)
GIB = 1 << 30
PINS = "91c4cb66b3a5790e6a4c14f07a1de5409c08e8cfee74adcda80bb49d9bb4f5cc"
GEOMETRY = "5b7ae0ed0414bd566ad4f14f923b95cc1ab7bcd66b3225f31f8ba824671dfcf9"


def checked(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("input digest mismatch: " + path.name)
    return data


def size(value):
    if type(value) is not int or value not in SIZES:
        raise ValueError("expected 4096 or 16384 bytes")
    return value


def select(settings, merged_arch=None):
    """Ordered occurrences of the page option only. [] means present config, absent key."""
    if not isinstance(settings, list):
        raise ValueError("need a final configuration")
    for value in settings:
        if value not in ("y", "n", "unset"):
            raise ValueError("only canonical boolean settings are modeled")
    if settings:
        return LARGE if settings[-1] == "y" else SMALL
    return SMALL if merged_arch is None else size(merged_arch)


def consistent(selected, c_shift, asm_shift, tg0, tg1):
    """Compare preprocessed shift and decoded granules with the requested mode."""
    shift = 14 if size(selected) == LARGE else 12
    return (c_shift, asm_shift, size(tg0), size(tg1)) == (shift, shift, selected, selected)


def mixed_guards(mixed, parameterized, protect):
    """Only the two proc_reg.h checks. Passing these cannot establish process support."""
    if any(type(x) is not bool for x in (mixed, parameterized, protect)):
        raise ValueError("need boolean macros")
    return not mixed or (parameterized and not protect)


def advertised(hw, native_abi, mem_size=None):
    """Evaluate PAGE_SHIFT_CONST in the selected non-Apple branch or the base rule."""
    size(hw)
    if type(native_abi) is not bool:
        raise ValueError("specify ABI branch")
    if mem_size is not None and (type(mem_size) is not int or not 0 <= mem_size < 1 << 64):
        raise ValueError("memSize must be an unsigned 64-bit byte count")
    if native_abi or hw == LARGE:
        return hw
    if mem_size is None:
        return None
    return LARGE if mem_size > GIB else SMALL


def verdict(hw, vm, branch, mem_size=None):
    """Does this pair fit the stated rule? None means missing evidence."""
    size(hw)
    size(vm)
    if branch not in ("native", "base", "O3"):
        raise ValueError("unknown evidence scope")
    if branch == "O3" and mem_size is not None:
        raise ValueError("no O3 boot argument available")
    report = advertised(hw, branch == "native", mem_size)
    if vm % hw:
        return False
    if branch == "O3" or report is None:
        return None
    return report == vm


def matrix():
    pins = json.loads(checked(HERE / "sources.json", PINS))
    g = json.loads(checked(HERE.parent / "evidence/geometry.json", GEOMETRY))
    rows = []
    for hw in SIZES:
        for vm in SIZES:
            count = g["independent_vm_page"][str(hw)][str(vm)]
            if count != (vm // hw if vm % hw == 0 else None):
                raise ValueError("geometry disagreement")
            rows.append(dict(hw=hw, vm=vm, units=count,
                             base_at_1GiB=verdict(hw, vm, "base", GIB),
                             base_above_1GiB=verdict(hw, vm, "base", GIB + 1),
                             base_unknown_memory=verdict(hw, vm, "base"),
                             native=verdict(hw, vm, "native"),
                             O3=verdict(hw, vm, "O3")))
    return {
        "scope": "single fixed kernel granule and advertised kernel VM page",
        "revisions": {k: v["revision"] for k, v in pins.items()},
        "geometry_sha256": GEOMETRY,
        "boards": {b: g["static"][b]["sha256"] for b in ("Q81A", "Q18")},
        "hardware_tested": [], "handoff_allowed": False, "rows": rows,
    }


if __name__ == "__main__":
    actual = json.dumps(matrix(), indent=2) + "\n"
    if actual != (HERE / "matrix.json").read_text(encoding="ascii"):
        raise SystemExit("matrix drift")
    print("2H: four pairs match 2G and the archived source model. O3 not tested.")
