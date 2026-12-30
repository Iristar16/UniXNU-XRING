"""2F offline model. No pointer dereference, allocator, binary boot_args or handoff."""
from pathlib import Path
import hashlib, json, re

D=Path(__file__).resolve().parent
L=D.parent
PAGE=4096
END=1<<64
import sys
sys.path.insert(0,str(L))
import records

# Check metadata in the portable tests. Use stages/review.py --inputs to hash actual local DTBs.
BOARDS=records.load("common.json")["inputs"]
PROXY=records.load("matrix.json")["boards"]["Q18"]["sha256"]

def need(ok,why):
    if not ok:
        raise ValueError(why)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def pinned(p,pin):
    raw=p.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==pin,"digest")
    return json.loads(raw)

def uint(x,bits=64):
    need(type(x) is int and 0<=x<1<<bits,"uint")
    return x

def span(a,n,unit="bytes"):
    uint(a)
    uint(n)
    need(unit in ("bytes","efi-pages"),"unit")
    need(n>0,"zero")
    step=PAGE if unit=="efi-pages" else 1
    need(a%step==0,"page alignment")
    need(n<=(END-a)//step,"overflow")
    # Python represents 2**64 only as an exclusive upper bound, never an address.
    return a,a+n*step

def region(r):
    return span(int(r["start"],16),int(r["size"],16))

def ordered(items):
    out=sorted(items)
    need(all(x[1]<=y[0] for x,y in zip(out,out[1:])),"overlap")
    return out

def covers(bank,s):
    return bank[0]<=s[0] and s[1]<=bank[1]

def hits(a,b):
    return a[0]<b[1] and b[0]<a[1]

def map_check(rows,size,stride,version):
    need(uint(version,32)==1 and uint(stride)>=40 and stride%8==0,"descriptor format")
    need(uint(size)==len(rows)*stride and rows,"size")
    intervals=[]
    for i,row in enumerate(rows):
        index,kind,start,virtual,pages,attr=row
        need(uint(index)==i,"ordinal")
        uint(kind,32)
        uint(attr)
        span(virtual,pages,"efi-pages")
        a,b=span(start,pages,"efi-pages")
        intervals.append((a,b,i))
    return ordered(intervals)

def check_new_capture(folder,pin):
    provenance=pinned(folder/"capture.json",pin)
    for name in ("snapshot.zig","serial.log","commands.jsonl","firmware.fd","esp/EFI/BOOT/BOOTAA64.EFI"):
        need(sha(folder/name)==provenance[name],"capture file")
    need(provenance["snapshot.zig"]==sha(D/"snapshot.zig"),"snapshot source")
    commands=[json.loads(s) for s in (folder/"commands.jsonl").read_text().splitlines()]
    need([c["exit"] for c in commands]==[0,0] and commands[-1]["stop"]=="BootManagerMenuApp","exit")
    text=(folder/"serial.log").read_text(errors="replace")
    return parse_capture(text)

def capture():
    return parse_capture(records.raw("2f.txt").decode("ascii"))

def parse_capture(text):
    lines=re.findall(r"(?m)^XR2F ([^\r\n]+)",text)
    need(lines and lines[-1]=="no-handoff return" and
         re.search(r'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"',text.partition("XR2F no-handoff return")[2]),"return")
    header=re.fullmatch(r"map (\d+) (\d+) (\d+) (\d+)",lines[0])
    need(header,"header")
    size,stride,version,count=map(int,header.groups())
    rows=[]
    for line in lines[1:-1]:
        m=re.fullmatch(r"d (\d+) (\d+) ([0-9a-f]+) ([0-9a-f]+) (\d+) ([0-9a-f]+)",line)
        need(m,"serial row")
        rows.append(tuple(int(x,base) for x,base in zip(m.groups(),(10,10,16,16,10,16))))
    need(len(rows)==count,"count")
    view=map_check(rows,size,stride,version)
    return dict(source="QEMU-2F-before-console",size=size,stride=stride,version=version,
        columns=["index","type","physical","virtual","pages_4KiB","attributes"],rows=rows,
        physical_order=[s[2] for s in view],conventional_bytes=sum(x[4]*PAGE for x in rows if x[1]==7),
        exit_boot_services=False)

def candidate(snapshot,a,n):
    # A containment test only. No ownership, allocation or post-exit validity implied.
    need(snapshot.get("source")=="QEMU-2F-before-console","origin")
    rows=snapshot["rows"]
    map_check(rows,snapshot["size"],snapshot["stride"],snapshot["version"])
    need(snapshot==capture(),"capture mismatch")
    target=span(a,n)
    need(a%PAGE==0 and n%PAGE==0,"page alignment")
    need(any(kind==7 and not attr&(1<<63) and covers(span(base,pages,"efi-pages"),target)
             for _,kind,base,_,pages,attr in rows),"not conventional")

def sample(board,claimed_digest,source):
    need(board in BOARDS and source=="static-ota","origin")
    common=records.load("common.json")
    log=records.replay()
    need(common["inputs"]==log["inputs"] and claimed_digest==common["inputs"][board],"board/source")
    lines=log["verified_serial"]
    need("begin="+board+" source=static" in lines and "done="+board in lines,"source tag")
    return common["common"]

def static_layout(c):
    banks=ordered([region(r) for r in c["memory"]])
    fixed,requests,unresolved,disabled=[],{},[],[]
    for name,r in c["reserved"].items():
        need(not (r["no_map"] and r["reusable"]),"flags")
        if r["disabled"]:
            disabled.append(name)
            continue
        if r["kind"]=="fixed":
            for raw in r["regions"]:
                s=region(raw)
                need(any(covers(b,s) for b in banks),"outside bank")
                fixed.append((*s,name))
        elif r["kind"]=="dynamic":
            size=uint(int(r["size"],16))
            alignment=uint(int(r.get("alignment","1"),16))
            need(alignment and alignment&(alignment-1)==0,"alignment")
            windows=[region(w) for w in r["windows"]]
            need(size and any(b-a>=size for a,b in windows),"request size")
            requests[name]=(size,alignment,windows)
        elif r["kind"]=="placeholder":
            unresolved.append(name)
        else:
            raise ValueError("kind")
    return dict(banks=banks,fixed=ordered(fixed),requests=requests,unknown=unresolved,disabled=disabled)

def check_mock_placements(layout,proposed):
    # Synthetic assertions only. Do not assign addresses for unresolved requests.
    occupied=list(layout["fixed"])
    for name,a in proposed.items():
        need(name in layout["requests"],"not active")
        size,alignment,windows=layout["requests"][name]
        s=span(a,size)
        need(a%alignment==0,"alignment")
        need(any(covers(b,s) for b in layout["banks"]),"outside bank")
        need(any(covers(w,s) for w in windows),"window")
        need(not any(hits(s,x) for x in occupied),"collision")
        occupied.append((*s,name))
    return sorted(layout["requests"].keys()-proposed.keys())

def mock_args(x):
    """Constrained single-span synthetic exercise. Not an ABI serializer."""
    need(x["source"]=="synthetic" and x["tree_kind"]=="mock-apple-tree","mock only")
    need(uint(x["Revision"],16)==2 and uint(x["Version"],16)==2,"mock version")
    need(x["unit"]=="bytes","unit")
    base=span(x["physBase"],x["memSize"])
    virtual=span(x["virtBase"],x["memSize"])
    need(uint(x["memSizeActual"])>=x["memSize"],"actual")
    need(base[0]<=uint(x["topOfKernelData"])<base[1],"kernel data")
    s=span(x["deviceTreeP"],uint(x["deviceTreeLength"],32))
    need(covers(virtual,s),"tree bounds")
    return {"shape_only":True,"bootable":False}

def report():
    m=capture()
    log=records.replay()
    old=log["verified_serial"]
    ram=old[old.index("begin=virt source=firmware"):old.index("done=virt")]
    need("ram0=40000000,20000000" in ram,"virt bank")
    ram_span=span(0x40000000,0x20000000)
    intervals=[span(row[2],row[4],"efi-pages") for row in m["rows"] if row[1]!=11]
    need(all(covers(ram_span,s) for s in intervals) and sum(b-a for a,b in intervals)==0x20000000,"virt coverage")
    need(all(not hits(ram_span,span(r[2],r[4],"efi-pages")) for r in m["rows"] if r[1]==11),"MMIO within RAM")
    out={"simulation_only":True,"physical_devices":[],"xnu_boot_args_generated":False,
         "2E_count_only":old[0],"2F_capture":m,"static_ota":{}}
    for name,claim in BOARDS.items():
        layout=static_layout(sample(name,claim,"static-ota"))
        out["static_ota"][name]=dict(sha256=claim,runtime_map=None,layout=layout,
            pending=check_mock_placements(layout,{}),handoff_allowed=False)
    return out

if __name__=="__main__":
    result=report()
    # Return JSON through report() without mutating the reviewed fixtures.
    m=result["2F_capture"]
    print(len(m["rows"]),m["physical_order"][:4],m["conventional_bytes"])
