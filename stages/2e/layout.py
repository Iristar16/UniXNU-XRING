"""Read the QEMU-generated reference DTB without booting a guest."""
import json, sys, struct, subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"lhasa"))
from compare import tree
from efi_lab import QEMU
cmd=[str(QEMU),"-machine","virt,gic-version=3,acpi=off,dumpdtb=virt.dtb","-cpu","cortex-a72","-smp","2","-accel","tcg","-m","512M","-nodefaults","-display","none","-nic","none","-device","virtio-gpu-pci"]
p=subprocess.run(cmd,cwd=D,capture_output=True,timeout=15)
(D/"layout.json").write_text(json.dumps(dict(tool=QEMU.name,exit=p.returncode),indent=2),encoding='utf8')
print(p.returncode,p.stderr[:100])
p.check_returncode()
b=(D/"virt.dtb").read_bytes()
print(struct.unpack_from(">10I",b))
for k,v in tree(b).items():
    if k in ["/","/cpus","/psci","/timer"] or k.startswith(("/memory","/cpus/","/reserved-memory","/intc@")) and k.count("/")<5:
        print(k,{a:str(w)[:66] if a in ("compatible","model","method") else w.hex()[:90] for a,w in v.items() if a in ("phandle","cpu","reg","compatible","model","method","interrupts","interrupt-parent")})
