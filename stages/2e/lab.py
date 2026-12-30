"""Local staging and command journal. Only local/o3-2e is writable by this runner."""
from pathlib import Path
import sys, os, json, hashlib, shutil, subprocess, time, re
D=Path(__file__).resolve().parent
L=D.parent
R=L.parent
sys.path.insert(0,str(R))
from efi_lab import ZIG, QEMU, BIOS, digest
from board import check, pe_info
env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(D/"global-cache"),ZIG_LOCAL_CACHE_DIR=str(D/"build-cache"))
def record(cmd,code,output):
    entry=dict(tool=Path(cmd[0]).name,step=cmd[1],exit=code)
    with (D/"journal.jsonl").open("a",encoding="utf8") as f:
        print(json.dumps(entry,ensure_ascii=False),file=f)
    print(code,cmd[1],output[:1050])
def run(*cmd):
    try:
        p=subprocess.run(cmd,cwd=D,capture_output=True,timeout=75,env=env)
    except subprocess.TimeoutExpired:
        record(cmd,None,"timeout")
        raise
    record(cmd,p.returncode,(p.stdout+p.stderr).decode(errors="replace"))
    p.check_returncode()
def stage():
    base=L/"o3-2d/common.json"
    check(digest(base)=="5f304535ccddc6325a73a39a0a572a8e0dd93a7f0596a05b84422f299a25e57b","2D")
    pins=json.loads(base.read_bytes())["inputs"]
    for dest,src,key in [("pad",L/"firmware/q81a.dtb","Q81A"),("fold",L/"lhasa/q18.dtb","Q18")]:
        check(digest(src)==pins[key],"source")
        shutil.copyfile(src,D/(dest+".dtb"))
    (D/"pins.zig").write_text('pub const pad="'+pins["Q81A"]+'";\npub const fold="'+pins["Q18"]+'";\n')
    for name in ["Q1","O81A","O80","model","compatible","Q18"]:
        shutil.copyfile(L/"xring-matrix/work"/(name+".dtb"),D/(("proxy" if name=="Q18" else name)+".dtb"))
    src=R/"uefi/main.zig"
    check(digest(src)=="e27778f4afe7f46bff93d9d9dab4a7b93e6726bc192adc3c3f57428034c9b815","2A main")
    check(digest(R/"uefi/platform.zig")=="be3e8ecabf27939a151b11e65433012ef5fc9e04957646bd1a305ab8cb2c60c5","2A reader")
    shutil.copyfile(R/"uefi/platform.zig",D/"platform.zig")
    # Copy only bounded UEFI table acquisition, memory map guard and console formatting.
    text=src.read_text()
    head=text[:text.index("fn locate")]+text[text.index("var storage"):text.index("fn report")]
    (D/"app.zig").write_text(head.replace("YT2 ","XR2E ")+(D/"probe.zig").read_text(),encoding="utf8")
if __name__=="__main__":
    stage()
    run(ZIG,"version")
    run(ZIG,"test","cases.zig","-j1")
