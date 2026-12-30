"""Compare canonical FDT paths and raw property bytes. No networking or device I/O."""
from extract import D, board, ota, check, sha, json, struct
import build, re, os, shutil, subprocess
from pathlib import Path
R=ota.ROOT
pad=R/"local/firmware"
old=R/"local/xring-matrix"
def load(p):
    return json.loads(p.read_bytes())

def tree(b):
    magic,n,i,s=struct.unpack_from(">4I",b)
    check((magic,n)==(0xd00dfeed,len(b)),"FDT")
    stack=[]
    nodes={}
    while i<n:
        tag=struct.unpack_from(">I",b,i)[0]
        i+=4
        if tag==1:
            end=b.index(0,i)
            stack.append(b[i:end].decode())
            path="/".join(stack) or "/"
            check(path not in nodes,"duplicate path")
            nodes[path]={}
            i=end+1
        elif tag==2:
            stack.pop()
        elif tag==3:
            size,k=struct.unpack_from(">II",b,i)
            i+=8
            name=b[s+k:b.index(0,s+k)].decode()
            props=nodes["/".join(stack) or "/"]
            check(name not in props and i+size<=n,"property")
            props[name]=b[i:i+size]
            i+=size
        elif tag==9 and not stack:
            return nodes
        else:
            check(tag==4,"token")
        i=(i+3)&~3
    raise ValueError("missing end")

def diff(a,b):
    result={}
    for path in sorted(a.keys()|b.keys()):
        if path not in a or path not in b:
            result[path]=["added node" if path in b else "removed node"]
            continue
        x,y=a[path],b[path]
        changes=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k))
        if changes:
            result[path]=changes
    return result

def describe(data,name):
    (D/(name+".dtb")).write_bytes(data)
    board.CACHE=D
    board.tool("dtc","-q","-I","dtb","-O","dts","-o",name+".dts",name+".dtb")
    text=(D/(name+".dts")).read_text(encoding="utf8")
    p=build.profile(text)
    p["compatible"]=re.search(r'(?m)^\tcompatible = "([^"]+)"',text)[1]
    p["panels"]=sorted(set(re.findall(r'dsi-panel-name = "([^"]+)"',text)))
    p["touch"]=sorted(set(re.findall(r'touch,name = "([^"]+)"',text)))
    p["dpu"]=build.regions(build.one(text,r"dpu@\w+"))
    return p

def main():
    m=load(D/"manifest.json")
    a=load(R/"research/board.json")
    check((D/"o3.dtb").read_bytes()==(pad/"o3.dtb").read_bytes() and
          sha((D/"o3.dtb").read_bytes())==a["vendor_boot"]["dtb_sha256"],"base")
    tables=[]
    for root,meta,record in [(pad,a,load(R/"research/ota.json")),(D,m,m)]:
        raw=(root/"dtbo.img").read_bytes()
        check(sha(raw)==record["partitions"]["dtbo"]["sha256"],"table hash")
        entries={}
        for row in meta["dtbo"]["entries"]:
            pos=row["offset"]
            blob=raw[pos:pos+row["size"]]
            check(sha(blob)==row["sha256"],"entry hash")
            key=(row["id"],row["rev"],row["model"])
            check(key not in entries,"duplicate identity")
            entries[key]=blob
        tables.append(entries)
    x,y=tables
    check(x.keys()==y.keys() and len(x)==11,"overlay keys")
    changed=[k for k in x if x[k]!=y[k]]
    check(len(changed)==1 and changed[0][2]=="XiaoMi Xring_o3 Q18 PHONE","overlay set")
    q=(D/"q18.dtb").read_bytes()
    p=(pad/"q81a.dtb").read_bytes()
    proxy=(old/"work/Q18.dtb").read_bytes()
    check(sha(q)==m["merged_sha256"] and sha(proxy)==load(old/"matrix.json")["boards"]["Q18"]["sha256"]
          and sha(p)==load(R/"research/uefi.json")["images"]["replay-q81a"]["embedded_dtb_sha256"],"merged pins")
    a1,b1=tree(p),tree(q)
    delta=diff(tree(proxy),b1)
    check(len(delta)==1 and list(delta.values())==[["preset"]],"unexpected proxy delta")
    path=next(iter(delta))
    check("preset" not in tree(proxy)[path] and b1[path]["preset"]==bytes.fromhex("00000004"),"preset")
    pp,qq=describe(p,"pad"),describe(q,"fold")
    fields=[k for k in pp if pp[k]!=qq[k]]
    check(set(fields)=={"model","compatible","touch","panels"},"cross-device fields")
    changes=diff(a1,b1)
    groups={}
    for name in ["cpus","psci","timer","reserved-memory","interrupt-controller@DDC00000",
                 "dwc_ufs@CC340000","xr_usb@CC2B0000","dwc3@CC500000","gpu@D2000000","dpu@D0000000"]:
        matches=[k for k in a1 if k.split("/")[-1]==name]
        check(len(matches)==1 and matches[0] in b1,name)
        prefix=matches[0]
        paths=[k for k in a1.keys()|b1.keys() if k==prefix or k.startswith(prefix+"/")]
        groups[prefix]=dict(nodes=len(paths),delta={k:changes[k] for k in sorted(paths) if k in changes})
    report=dict(scope="static only",hardware_tested=[],base_sha256=m["vendor_boot"]["dtb_sha256"],
                overlay_count=len(x),changed_overlay=changed,proxy_delta=delta,added_preset=4,
                pad=pp,fold=qq,profile_differences=fields,subtrees=groups,changed_paths=len(changes),
                input_sha256=dict(pad=sha(p),fold=sha(q),proxy=sha(proxy)))
    (D/"comparison.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    (D/"changed-paths.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf8")
    print(delta,fields,len(changes))
    for k,v in groups.items():
        print(k,v["nodes"],len(v["delta"]),str(v["delta"])[:115])
    shutil.copyfile(R/"uefi/platform.zig",D/"platform.zig")
    zig=R/"local/stage2/zig-x86_64-windows-0.14.1/zig.exe"
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(R/"local/stage2/zig-cache"),ZIG_LOCAL_CACHE_DIR=str(D/"zig-cache"))
    run=subprocess.run([str(zig),"test","boundary.zig","-j1","--test-filter","lhasa:"],cwd=D,env=env,
                       capture_output=True,text=True,timeout=60)
    log=run.stdout+run.stderr
    print(log)
    check(run.returncode==0 and "1 tests passed" in log,"Q18 negative")
    (D/"test.txt").write_text("PASS: base equality, 11 keyed overlays, one proxy delta, profile boundary\n"+log,encoding="utf8")

if __name__=="__main__":
    main()
