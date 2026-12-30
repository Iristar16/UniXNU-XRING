"""Independent serial checker. Never runs the emulator or rebuilds the image."""
from lab import *
def load(name):
    return json.loads((D/name).read_bytes())
def expected(c):
    ids=sum(c["cpu_clusters"],[])
    r=list(c["reserved"].values())
    fixed=[x for x in r if x["kind"]=="fixed"]
    dyn=[x for x in r if x["kind"]=="dynamic"]
    amount=sum(int(x["size"],16) for x in dyn if not x["disabled"])
    out=["cpu=%d clusters=%s psci=%s"%(len(ids),",".join(str(len(x)) for x in c["cpu_clusters"]),c["psci"])]
    out.extend(f"cpu{i}={int(x,16):x}" for i,x in enumerate(ids))
    out.extend(f"irq{i}={x},{c['timer_flags'][i]:x}" for i,x in enumerate(c["timer_ppi"]))
    def spans(label,items):
        return [f"{label}{i}={int(x['start'],16):x},{int(x['size'],16):x}" for i,x in enumerate(items)]
    out+=spans("gic",c["gic"])
    out.append(f"stride={int(c['redistributor_stride'],16):x} banks={len(c['memory'])}")
    out+=spans("ram",c["memory"])
    out.append("fixed=%d off=%d dynamic=%d off=%d empty=%d"%(len(fixed),sum(x["disabled"] for x in fixed),
        len(dyn),sum(x["disabled"] for x in dyn),sum(x["kind"]=="placeholder" for x in r)))
    out.append("nomap=%d reusable=%d requested=%d header=0"%(sum(x["no_map"] for x in r),sum(x["reusable"] for x in r),amount))
    return out

virt=["cpu=2 clusters=2,0,0 psci=hvc","cpu0=0","cpu1=1","irq0=13,4","irq1=14,4","irq2=11,4","irq3=10,4",
      "gic0=8000000,10000","gic1=80a0000,f60000","stride=0 banks=1","ram0=40000000,20000000",
      "fixed=0 off=0 dynamic=0 off=0 empty=0","nomap=0 reusable=0 requested=0 header=0"]
def verify(text,ref):
    lines=re.findall(r"(?m)^XR2E ([^\r\n]+)",text)
    check(lines and re.fullmatch(r"virtual_counter_hz=[1-9]\d* map_entries=[1-9]\d*",lines[0]),"runtime")
    wanted=["begin=virt source=firmware",*virt,"done=virt"]
    for key in ("Q81A","Q18"):
        wanted.extend([f"begin={key} source=static",*ref,f"done={key}"])
    check(lines[1:]==wanted+["handoff=disabled exit=return"],"serial sequence or values")
    tail=text.partition("XR2E handoff=disabled exit=return")[2]
    check(re.search(r'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"',tail),"return")
    return lines

def verify_guest():
    guest=load("guest.json")
    image=load("image.json")
    serial=D/guest["folder"]/"serial.log"
    check(guest["exit"]==0 and digest(serial)==guest["sha256"],"serial provenance")
    check(guest["image"]==image["sha256"]==digest(D/guest["folder"]/"esp/EFI/BOOT/BOOTAA64.EFI"),"image")
    for name,pin in image["sources"].items():
        check(digest(D/name)==pin,name)
    base=L/"o3-2d/common.json"
    check(digest(base)=="5f304535ccddc6325a73a39a0a572a8e0dd93a7f0596a05b84422f299a25e57b","2D")
    context=json.loads(base.read_bytes())
    for k,f in [("Q81A","pad.dtb"),("Q18","fold.dtb")]:
        check(context["inputs"][k]==digest(D/f),k)
    ref=expected(context["common"])
    text=serial.read_text(encoding="utf8",errors="replace")
    lines=verify(text,ref)
    bad=[]
    for original,wrong in [("Q18 source=static","Q18 source=firmware"),("dynamic=12","dynamic=7"),
                           ("psci=hvc","psci=smc"),("BootManagerMenuApp","missing")]:
        try:
            verify(text.replace(original,wrong),ref)
        except ValueError:
            bad.append([original,wrong])
        else:
            raise ValueError("accepted mutated log")
    report=dict(physical_devices_tested=[],real_macos=False,inputs=context["inputs"],guest=guest,
                verified_serial=lines,fields_per_replay_lines=len(ref),rejected_mutations=bad)
    (D/"verified.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS",len(lines),"ordered lines,",len(ref),"descriptor lines per replay,",len(bad),"mutations rejected")

if __name__ == "__main__":
    verify_guest()
