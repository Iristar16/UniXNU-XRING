from lab import *
work=D/("guest-"+str(time.time_ns()))
esp=work/"esp/EFI/BOOT"
esp.mkdir(parents=True)
image=D/"diagnostic.efi"
info=json.loads((D/"image.json").read_bytes())
check(digest(image)==info["sha256"] and digest(BIOS)==info["bios"],"image changed")
shutil.copyfile(image,esp/"BOOTAA64.EFI")
shutil.copyfile(BIOS,work/"firmware.fd")
run(QEMU,"--version")
cmd=[QEMU,"-machine","virt,gic-version=3,acpi=off","-cpu","cortex-a72","-smp","2","-accel","tcg",
     "-m","512M","-nodefaults","-display","none","-monitor","stdio","-serial","file:serial.log",
     "-nic","none","-bios","firmware.fd","-drive","if=none,id=esp,format=raw,readonly=on,file=fat:esp",
     "-device","virtio-blk-device,drive=esp","-device","virtio-gpu-pci"]
serial=work/"serial.log"
marker=rb'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"'
with (work/"monitor.log").open("wb") as log:
    p=subprocess.Popen(cmd,cwd=work,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
    deadline=time.monotonic()+40
    why="unexpected exit"
    while p.poll() is None:
        if serial.exists() and re.search(marker,serial.read_bytes()):
            why="monitor quit after boot manager"
        elif time.monotonic()>deadline:
            why="timeout"
        else:
            time.sleep(0.2)
            continue
        try:
            p.communicate(input=b"quit\n",timeout=5)
        except subprocess.TimeoutExpired:
            why="forced stop"
            p.kill()
            p.wait()
        break
record(cmd,p.returncode,work.name+" "+why)
data=serial.read_bytes() if serial.exists() else b""
print(re.findall(rb'XR2E [^\r\n]+',data)[:24])
check(p.returncode==0 and why.startswith("monitor quit") and re.search(marker,data.partition(b"XR2E handoff=disabled exit=return")[2]),"missing diagnostic return")
(D/"guest.json").write_text(json.dumps(dict(folder=work.name,sha256=digest(serial),image=digest(image),exit=p.returncode,stop=why),indent=2))
