"""Offline aggregate analysis of intervals. No page tables, PTEs or device access."""
from pathlib import Path
from collections import Counter
import json, re
from typing import NamedTuple

D = Path(__file__).resolve().parent
L = D.parent
EFI_PAGE = 4096
SIZES = (4096, 16384, 65536)
END = 1 << 64
import sys
sys.path[:0] = [str(L),str(L/"2f")]
import records
import contract

FILES = contract.BOARDS
PROXY = contract.PROXY

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def number(n):
    need(type(n) is int and 0 <= n < END, "uint64")
    return n

def granule(g):
    need(type(g) is int and g in SIZES, "granule")

def vm_group(vm_bytes, hw_bytes):
    """Independent protection of one aligned VM page, without adjacent pages."""
    granule(hw_bytes)
    need(type(vm_bytes) is int and vm_bytes in (4096,16384), "VM assumption")
    need(vm_bytes % hw_bytes == 0, "cannot isolate smaller VM page")
    return vm_bytes // hw_bytes

def span(a, size, unit="bytes"):
    number(a)
    number(size)
    need(unit in ("bytes", "efi-pages"), "unit")
    scale = EFI_PAGE if unit == "efi-pages" else 1
    need(a % scale == 0 and size, "size/alignment")
    need(size <= (END-a)//scale, "overflow")
    return a, a + size*scale

def translation_shape(va, pa, length, g, va_bits, pa_bits):
    """Synthetic untagged windows, equal VA widths at both ends. No mapping output."""
    granule(g)
    need(16 <= number(va_bits) <= 52 and 16 <= number(pa_bits) <= 52, "width")
    _, ve = span(va, length)
    _, pe = span(pa, length)
    need(ve <= 1 << va_bits or va >= END-(1 << va_bits), "VA range")
    need(pe <= 1 << pa_bits, "PA range")
    need(va % g == pa % g, "offset mismatch")
    need(va % g == length % g == 0, "rounding required")
    return length//g

class Part(NamedTuple):
    lo: int
    hi: int
    kind: str
    attr: int = 0
    owner: str = ""

def sorted_parts(parts):
    result = sorted(parts)
    for i,p in enumerate(result):
        need(number(p.lo) < p.hi <= END and type(p.hi) is int, "interval")
        number(p.attr)
        need(not i or result[i-1].hi <= p.lo, "overlap")
    return result

def eligible(p):
    # Conservative 2F comparison class, not evidence of current CPU attributes.
    return p.kind == "efi7" and p.attr == 8

def analyze(parts, g):
    """Count runs of whole granules directly. Inspect only non-aligned edges."""
    granule(g)
    counts = Counter()
    reasons = Counter()
    edges = {}
    good = total = touched = 0
    for p in sorted_parts(parts):
        if eligible(p):
            total += p.hi-p.lo
        first, stop = (p.lo+g-1)//g, p.hi//g
        whole = max(0,stop-first)
        if whole:
            counts[p.kind] += whole
            touched += whole
            if eligible(p):
                good += whole
        for k in sorted({p.lo//g,(p.hi-1)//g}):
            if first <= k < stop:
                continue
            edges.setdefault(k,[]).append((p,min(p.hi,(k+1)*g)-max(p.lo,k*g)))
    for chunks in edges.values():
        touched += 1
        group = [p for p,_ in chunks]
        issues = []
        if sum(n for _,n in chunks) != g:
            issues.append("gap")
        for key in ("kind","attr","owner"):
            if len({getattr(p,key) for p in group}) > 1:
                issues.append(key)
        if issues:
            reasons.update(issues)
            counts["mixed_or_partial"] += 1
            if all(p.kind=="fixed" for p in group) and "gap" not in issues:
                reasons["reserved_only"] += 1
            if any(p.kind=="mmio" for p in group):
                reasons["mmio_edge"] += 1
            if any(eligible(p) for p in group):
                reasons["conventional_edge"] += 1
        else:
            counts[group[0].kind] += 1
            good += int(eligible(group[0]))
    need(0 <= good*g <= total and sum(counts.values()) == touched, "accounting")
    out = dict(touched=touched, counts=dict(counts), reasons_nonexclusive=dict(reasons))
    if total:
        out.update(efi7_attr8_bytes=total, whole_uniform_bytes=good*g, excluded_edge_bytes=total-good*g)
    return out

def qemu_parts(m, serial):
    need(m["source"]=="QEMU-2F-before-console" and m["exit_boot_services"] is False, "source")
    need(m["columns"]==["index","type","physical","virtual","pages_4KiB","attributes"], "units")
    head = re.findall(rb"(?m)^XR2F map (\d+) (\d+) (\d+) (\d+)\r?$", serial)
    need(len(head)==1 and list(map(int,head[0]))==[m["size"],m["stride"],m["version"],len(m["rows"])], "header")
    raw = re.findall(rb"(?m)^XR2F d ([^\r\n]+)",serial)
    need(len(raw)==len(m["rows"]), "count")
    parts=[]
    for i,(line,row) in enumerate(zip(raw,m["rows"])):
        fields=line.split()
        need(len(fields)==6 and [int(v,b) for v,b in zip(fields,(10,10,16,16,10,16))]==row,"serial")
        idx,kind,base,_,pages,attr=row
        need(idx==i,"index")
        parts.append(Part(*span(base,pages,"efi-pages"),"mmio" if kind in (11,12) else f"efi{kind}",attr))
    return sorted_parts(parts)

def integer_region(r):
    return span(int(r["start"],16),int(r["size"],16))

def static_parts(c):
    banks=sorted_parts([Part(*integer_region(x),"bank",owner=str(i)) for i,x in enumerate(c["memory"])])
    fixed=[]
    pending=[]
    unknown=[]
    for name,r in c["reserved"].items():
        if r["disabled"]:
            continue
        if r["kind"]=="dynamic":
            pending.append(name)
        elif r["kind"]=="placeholder":
            unknown.append(name)
        else:
            need(r["kind"]=="fixed","reservation")
            flags=int(r["no_map"])+2*int(r["reusable"])
            for x in r["regions"]:
                fixed.append(Part(*integer_region(x),"fixed",flags,name))
    fixed=sorted_parts(fixed)
    need(all(any(b.lo<=p.lo<p.hi<=b.hi for b in banks) for p in fixed),"outside bank")
    parts=[]
    for b in banks:
        cursor=b.lo
        for p in fixed:
            if b.lo <= p.lo < b.hi:
                if cursor < p.lo:
                    parts.append(Part(cursor,p.lo,"unresolved_ram",owner=b.owner))
                parts.append(p)
                cursor=p.hi
        if cursor<b.hi:
            parts.append(Part(cursor,b.hi,"unresolved_ram",owner=b.owner))
    parts.extend(Part(*integer_region(x),"mmio",owner="GIC"+str(i)) for i,x in enumerate(c["gic"]))
    return sorted_parts(parts),pending,unknown

def board_check(board, claimed_digest, evidence, c2, e2):
    need(board in FILES and evidence["runtime_map"] is None and evidence["handoff_allowed"] is False,"origin")
    pin=c2["inputs"][board]
    need(pin==e2["inputs"][board]==evidence["sha256"],"board digest")
    need(claimed_digest==pin,"wrong digest")
    need("begin="+board+" source=static" in e2["verified_serial"],"static marker")
    parts,pending,unknown=static_parts(c2["common"])
    need(sorted(pending)==sorted(evidence["pending"]) and sorted(unknown)==sorted(evidence["layout"]["unknown"]),"pending")
    need([[x.lo,x.hi,x.owner] for x in parts if x.kind=="fixed"]==evidence["layout"]["fixed"],"fixed mismatch")
    need([list(integer_region(r)) for r in c2["common"]["memory"]]==evidence["layout"]["banks"],"bank mismatch")
    return parts,pending,unknown

def unresolved_reasons(pending,unknown):
    result=["runtime_ownership_unknown","translation_features_unknown","actual_attributes_unknown"]
    if pending:
        result.append("unplaced_dynamic")
    if unknown:
        result.append("placeholder")
    return result

def inputs():
    # Preserve the original JSON interface, including lists for descriptor rows.
    report = json.loads(json.dumps(contract.report()))
    return records.load("common.json"), records.replay(), report, records.raw("2f.txt")

def run():
    d,e,f,serial=inputs()
    virt=qemu_parts(f["2F_capture"],serial)
    out=dict(scope="offline geometry only",hardware_tested=[],handoff_allowed=False,
             uefi_page=EFI_PAGE,virt={},static={},independent_vm_page={})
    for g in SIZES:
        out["virt"][g]=analyze(virt,g)
        out["independent_vm_page"][g]={v:vm_group(v,g) if v>=g else None for v in (4096,16384)}
    for k,claim in FILES.items():
        evidence=f["static_ota"][k]
        parts,pending,unknown=board_check(k,claim,evidence,d,e)
        high=max(p.hi for p in parts if p.kind!="mmio")
        row=dict(sha256=evidence["sha256"],pending=pending,unknown=unknown,pa_min_bits=(high-1).bit_length(),
                 exclusive_ram_top=hex(high),runtime_map=None,blockers=unresolved_reasons(pending,unknown),
                 per_granule={})
        for g in SIZES:
            data=analyze(parts,g)
            data["misaligned_fixed"]=[p.owner for p in parts if p.kind=="fixed" and (p.lo%g or p.hi%g)]
            data["pending_nonmultiple_size"]=[n for n in pending if int(d["common"]["reserved"][n]["size"],16)%g]
            data["pending_without_granule_alignment"]=[n for n in pending if int(d["common"]["reserved"][n].get("alignment","1"),16)%g]
            row["per_granule"][g]=data
        out["static"][k]=row
    return out

if __name__=="__main__":
    out=run()
    need(json.loads(json.dumps(out)) == records.load("geometry.json"),"geometry")
    for size,v in out["virt"].items():
        print(size,v["whole_uniform_bytes"],v["excluded_edge_bytes"],v["reasons_nonexclusive"])
    for name,item in out["static"].items():
        print(name,item["pa_min_bits"],item["exclusive_ram_top"],len(item["pending"]),item["unknown"])
        for g,v in item["per_granule"].items():
            print(g,v["misaligned_fixed"],v["reasons_nonexclusive"])
