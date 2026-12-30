"""Offline-only matrix experiment from existing 2A artifacts, Windows x64."""
import hashlib, json, os, re, shutil, subprocess, sys, tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import board
import build

def read(name):
    return json.loads((ROOT / "research" / name).read_bytes())

def verify(cond, msg):
    if not cond:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run():
    old = ROOT/"local/firmware"
    work = HERE/"work"
    work.mkdir(exist_ok=True)
    base = (old/"o3.dtb").read_bytes()
    table = (old/"dtbo.img").read_bytes()
    meta = read("board.json")
    verify(sha(base)==meta["vendor_boot"]["dtb_sha256"],"base mismatch")
    verify(sha(table)==read("ota.json")["partitions"]["dtbo"]["sha256"],"dtbo mismatch")
    merge_dir=work/"merge"
    merge_dir.mkdir(exist_ok=True)
    (merge_dir/"o3.dtb").write_bytes(base)
    board.CACHE = merge_dir
    rows = {}
    for k,s in [("Q81A","yingtian"),("O81A","violin"),("O80","jinghu")]:
        data=(old/("q81a.dtb" if k=="Q81A" else s+".dtb")).read_bytes()
        verify(sha(data)==read("uefi.json")["images"]["replay-"+("q81a" if k=="Q81A" else s)]["embedded_dtb_sha256"],k)
        (work/(k+".dtb")).write_bytes(data)
    for i,k in [(6,"Q18"),(7,"Q1")]:
        item=meta["dtbo"]["entries"][i]
        start=item["offset"]
        blob=table[start:start+item["size"]]
        verify(sha(blob)==item["sha256"] and item["model"]==f"XiaoMi Xring_o3 {k} PHONE",k)
        (merge_dir/"q81a.dtbo").write_bytes(blob)
        board.merge()
        (merge_dir/"q81a.dtb").replace(work/(k+".dtb"))
    board.CACHE=work
    for k in ("Q81A","O81A","O80","Q18","Q1"):
        board.tool("dtc","-q","-I","dtb","-O","dts","-o",k+".dts",k+".dtb")
        text=(work/(k+".dts")).read_text(encoding="utf8")
        row=build.profile(text)
        row["compatible"]=re.search(r'(?m)^\tcompatible = "([^"]+)"',text)[1]
        row["sha256"]=sha((work/(k+".dtb")).read_bytes())
        row["panels"]=re.findall(r'(?m)^\s*dsi-panel-name = "([^"]+)"',text)
        row["source"]="O1 upstream DTS" if k.startswith("O") else "yingtian OTA shared base + "+k+" overlay"
        verify(k in row["model"].split(),k)
        rows[k]=row
    for k,row in rows.items():
        row["different_from_Q81A"]=[f for f in ("model","compatible","cpu_reg","psci_method","timer_ppi","gic","dwc3","ufs","gpu","gpu_irq_names","memory","panels") if row[f]!=rows["Q81A"][f]]
    # One property exchanged at a time, preserving layout, lengths and NULs.
    for field in ("model","compatible"):
        b=(work/"Q81A.dtb").read_bytes()
        key=rows["Q81A"][field].encode()+b"\0"
        verify(b.count(key)==1,field)
        (work/(field+".dtb")).write_bytes(b.replace(key,key.replace(b"81",b"80")))
    catalog=ROOT/"local/refs/UniXNU/devices.toml"
    verify(sha(catalog.read_bytes())==read("sources.json")["UniXNU"]["files"]["devices.toml"],"catalog")
    devices=tomllib.loads(catalog.read_text(encoding="utf8"))["device"]
    matches={name:[d["repository"] for d in devices if d.get("board")==name or d["name"]==name] for name in ("yingtian","lhasa","shuntian","violin","jinghu","dijun")}
    result={"basis":"4769345","boards":rows,"unixnu_catalog":matches,"hardware_tested":[]}
    (HERE/"matrix.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    for k,row in rows.items():
        print(k,row["compatible"],row["different_from_Q81A"],row["panels"][:3])
    print(matches)
    shutil.copyfile(ROOT/"uefi/platform.zig",work/"platform.zig")
    shutil.copyfile(HERE/"boundary.zig",work/"boundary.zig")
    zig=ROOT/"local/stage2/zig-x86_64-windows-0.14.1/zig.exe"
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(ROOT/"local/stage2/zig-cache"),ZIG_LOCAL_CACHE_DIR=str(work/"zig-cache"))
    cmd=[os.environ.get("ZIG",str(zig)),"test","boundary.zig","-j1","--test-filter","matrix:"]
    test=subprocess.run(cmd,cwd=work,env=env,capture_output=True,text=True,timeout=60)
    log=test.stdout+test.stderr
    print(test.returncode,log)
    verify(test.returncode==0 and "1 tests passed" in log,"new matrix test failed")
    (HERE/"test.txt").write_text(log,encoding="utf8")

if __name__=="__main__":
    run()
