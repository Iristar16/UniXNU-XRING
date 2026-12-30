"""Build the Q81A UEFI diagnostic and optionally replay local DTBs in QEMU."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import time

import board

ROOT = Path(__file__).resolve().parent
LAB = ROOT / "local/stage2"
OUT = LAB / "out"
ZIG = LAB / "zig-x86_64-windows-0.14.1/zig.exe"
QEMU = LAB / "qemu/qemu-system-aarch64.exe"
BIOS = LAB / "qemu/share/edk2-aarch64-code.fd"


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def executable(key, default, program):
    name = os.getenv(key) or (str(default) if default.is_file() else program)
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"Set {key} to the path of {program}")
    return str(Path(path).resolve())


def compile_app(zig, src, name):
    target = OUT / (name + ".efi")
    subprocess.run([zig, "build-exe", str(src), "-target", "aarch64-uefi",
                    "-O", "ReleaseSmall", "-j2", "-femit-bin=" + str(target)], check=True)
    data = target.read_bytes()
    record = board.pe_info(data)
    pe = struct.unpack_from("<I", data, 60)[0]
    board.check(struct.unpack_from("<H", data, pe + 24)[0] == 0x20B, "expected PE32+")
    if name == "yingtian-probe":
        board.check(b"embedded-test-only" not in data, "unexpected replay build")
    return {**record, "sha256": digest(target)}


def stage_samples():
    cache = ROOT / "local/firmware"
    report = json.loads((ROOT / "research/board.json").read_bytes())
    board.check(digest(cache / "q81a.dtb") == report["merged"]["sha256"], "wrong Q81A sample")
    for name in ("o3", "q81a", "q81a-rebuilt", "violin", "jinghu"):
        shutil.copyfile(cache / (name + ".dtb"), OUT / (name + ".dtb"))
    for name in ("platform.zig", "main.zig", "fixtures.zig", "replay.zig"):
        shutil.copyfile(ROOT / "uefi" / name, OUT / name)


def check_serial(text, expected, embedded):
    lines = re.findall(r"(?m)^YT2 ([^\r\n]+)", text)
    source = "source=embedded-test-only" if embedded else "source=firmware-table"
    board.check(source in lines and all(line in lines for line in expected), str(lines))
    board.check(any(re.fullmatch(r"entry=aarch64 EL=[12] timer_hz=[1-9]\d*", s) for s in lines), "entry")
    board.check(any(re.fullmatch(r"map_count=[1-9]\d* stride=\d+", s) for s in lines), "memory map")
    board.check("filesystem=true block_io=true" in lines, "boot media")
    marker = "YT2 handoff=disabled exit=return"
    tail = text.partition(marker)[2]
    board.check(re.search(r'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"', tail), "missing return to EDK II")
    return lines


def emulate(qemu, bios, case, image, expected, acpi=True):
    machine = "virt,gic-version=3" + ("" if acpi else ",acpi=off")
    # Each guest receives a new, read-only FAT directory with one EFI application.
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        boot = Path(tmp) / "esp/EFI/BOOT"
        boot.mkdir(parents=True)
        shutil.copyfile(OUT / (image + ".efi"), boot / "BOOTAA64.EFI")
        # Keep QEMU's ROM path ASCII even in a non-ASCII checkout.
        shutil.copyfile(bios, Path(tmp) / "firmware.fd")
        cmd = [qemu, "-machine", machine, "-cpu", "cortex-a72", "-accel", "tcg",
               "-m", "512M", "-nodefaults", "-display", "none", "-monitor", "none",
               "-serial", "stdio", "-nic", "none", "-bios", "firmware.fd",
               "-drive", "if=none,id=esp,format=raw,readonly=on,file=fat:esp",
               "-device", "virtio-blk-device,drive=esp"]
        if not acpi:
            cmd.extend(["-device", "virtio-gpu-pci"])
        log = OUT / (case + ".log")
        with log.open("wb") as output:
            proc = subprocess.Popen(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=output,
                                    stderr=subprocess.STDOUT)
            try:
                deadline = time.monotonic() + 45
                while proc.poll() is None and time.monotonic() < deadline:
                    data = log.read_bytes()
                    tail = data.partition(b"YT2 handoff=disabled exit=return")[2]
                    if re.search(rb'BdsDxe: starting Boot[0-9A-Fa-f]+ "BootManagerMenuApp"', tail):
                        break
                    time.sleep(0.2)
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.wait()
        text = log.read_text(encoding="utf8", errors="replace")
        lines = check_serial(text, expected, image != "yingtian-probe")
        print(case, *lines, sep="\n  ")
        return {"case": case, "image": image, "machine": machine, "serial": lines,
                "return_to_boot_manager": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", action="store_true", help="test five local DTBs and build replay binaries")
    parser.add_argument("--qemu", action="store_true", help="run QEMU with matching EDK II")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    os.environ["ZIG_GLOBAL_CACHE_DIR"] = str(LAB / "zig-cache")
    os.environ["ZIG_LOCAL_CACHE_DIR"] = str(LAB / "build-cache")
    zig = executable("ZIG", ZIG, "zig")
    version = subprocess.check_output([zig, "version"], text=True).strip()
    board.check(version == "0.14.1", "use Zig 0.14.1")
    report = {"scope": "simulator-and-host-only", "physical_devices_tested": [],
              "zig": version, "images": {}, "cases": []}
    subprocess.run([zig, "fmt", "--check", str(ROOT / "uefi")], check=True)
    if args.samples:
        stage_samples()
    tests = OUT / "fixtures.zig" if args.samples else ROOT / "uefi/platform.zig"
    subprocess.run([zig, "test", str(tests), "-j2"], check=True)
    images = report["images"]
    images["yingtian-probe"] = compile_app(zig, ROOT / "uefi/main.zig", "yingtian-probe")
    if args.samples:
        for name in ("q81a", "violin", "jinghu"):
            blob = OUT / (name + ".dtb")
            shutil.copyfile(blob, OUT / "fixture.dtb")
            image = "replay-" + name
            images[image] = compile_app(zig, OUT / "replay.zig", image)
            images[image]["embedded_dtb_sha256"] = digest(blob)
    if args.qemu:
        qemu = executable("QEMU", QEMU, "qemu-system-aarch64")
        bios = Path(os.environ.get("QEMU_EFI", BIOS)).resolve(strict=True)
        report["qemu"] = subprocess.check_output([qemu, "--version"], text=True).splitlines()[0]
        report["edk2_sha256"] = digest(bios)
        other = ["board=unconfirmed reason=OtherBoard"]
        cases = report["cases"]
        cases.append(emulate(qemu, bios, "acpi", "yingtian-probe",
                             ["board=unconfirmed reason=NoTable", "gop=absent"]))
        cases.append(emulate(qemu, bios, "virt-dt", "yingtian-probe", other, acpi=False))
        if args.samples:
            cases.append(emulate(qemu, bios, "q81a", "replay-q81a",
                                 ["board=Q81A banks=3 fixed=31 gic=match",
                                  "o1_entry=reserved mailbox=outside initrd=missing"]))
            for name in ("violin", "jinghu"):
                cases.append(emulate(qemu, bios, name, "replay-" + name, other))
    (OUT / "run.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8", newline="\n")
    print("Results in local/stage2/out/run.json")


if __name__ == "__main__":
    main()
