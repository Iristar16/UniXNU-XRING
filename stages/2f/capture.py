"""Optional one-shot virtual capture. Never connected to physical devices."""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess, time
D=Path(__file__).resolve().parent
tools=D.parent/"stage2"
zig=tools/"zig-x86_64-windows-0.14.1/zig.exe"
qemu=tools/"qemu/qemu-system-aarch64.exe"
bios=tools/"qemu/share/edk2-aarch64-code.fd"
run=D/("capture-"+str(time.time_ns()))
boot=run/"esp/EFI/BOOT"
boot.mkdir(parents=True)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def journal(cmd,code,**kw):
    with (run/"commands.jsonl").open("a",encoding="utf8") as f:
        print(json.dumps(dict(argv=[Path(cmd[0]).name,*map(str,cmd[1:])],exit=code,**kw)),file=f)
if sha(bios)!="67b319d14dc0d20333950b22df5732c8f1a5d39de22208783341be2f9052d3c0":
    raise ValueError("different BIOS")
shutil.copyfile(bios,run/"firmware.fd")
shutil.copyfile(D/"snapshot.zig",run/"snapshot.zig")
cmd=[zig,"build-exe","snapshot.zig","-target","aarch64-uefi","-O","ReleaseSmall","-j1","-femit-bin=esp/EFI/BOOT/BOOTAA64.EFI"]
env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(D/"global-cache"),ZIG_LOCAL_CACHE_DIR=str(D/"build-cache"))
p=subprocess.run(cmd,cwd=run,env=env,timeout=65,capture_output=True)
journal(cmd,p.returncode)
print(run.name,"Zig",p.returncode,p.stderr[:440])
p.check_returncode()
cmd=[qemu,"-machine","virt,gic-version=3,acpi=off","-cpu","cortex-a72","-smp","2","-accel","tcg",
     "-m","512M","-nodefaults","-display","none","-monitor","stdio","-serial","file:serial.log",
     "-nic","none","-bios","firmware.fd","-drive","if=none,id=esp,format=raw,readonly=on,file=fat:esp",
     "-device","virtio-blk-device,drive=esp","-device","virtio-gpu-pci"]
marker=rb'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"'
serial=run/"serial.log"
with (run/"monitor.log").open("wb") as log:
    p=subprocess.Popen(cmd,cwd=run,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
    reason="unexpected"
    try:
        stop=time.monotonic()+40
        while p.poll() is None:
            if serial.exists() and re.search(marker,serial.read_bytes()):
                reason="BootManagerMenuApp"
            elif time.monotonic()>stop:
                reason="timeout"
            else:
                time.sleep(0.2)
                continue
            p.communicate(input=b"quit\n",timeout=5)
            break
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
        journal(cmd,p.returncode,stop=reason)
print("QEMU",p.returncode,reason)
if p.returncode!=0 or reason!="BootManagerMenuApp" or not re.search(marker,serial.read_bytes().partition(b"XR2F no-handoff return")[2]):
    raise ValueError("no normal diagnostic return")
print(re.findall(rb"XR2F [^\r\n]+",serial.read_bytes())[:4])
(run/"capture.json").write_text(json.dumps({k:sha(run/k) for k in ("snapshot.zig","esp/EFI/BOOT/BOOTAA64.EFI","serial.log","firmware.fd","commands.jsonl")},indent=2))
