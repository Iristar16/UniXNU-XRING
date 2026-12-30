"""Offline inspection of the pinned yingtian images from ota.py. No flashing."""
import ctypes
import hashlib
import json
import re
import shutil
import struct
import subprocess

from ota import CACHE, ROOT, PIN

TOOLS = ROOT / "local/mingw64/bin"
REPORT = ROOT / "research"


def check(condition, why):
    if not condition:
        raise ValueError(why)


def tool(name, *args):
    exe = TOOLS / (name+".exe")
    if not exe.exists():
        exe = shutil.which(name)
    if not exe:
        raise FileNotFoundError(name)
    return subprocess.check_output([str(exe), *args], cwd=CACHE).decode().strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_image(name, manifest):
    b = (CACHE / (name+".img")).read_bytes()
    check(sha(b) == manifest["partitions"][name]["sha256"], f"{name} hash")
    return b


def pe_info(data):
    check(data[:2] == b'MZ', "DOS header")
    ptr = struct.unpack_from("<I", data, 60)[0]
    sig, machine = struct.unpack_from("<4sH", data, ptr)
    sub = struct.unpack_from("<H", data, ptr+24+68)[0]
    check((sig, machine, sub) == (b'PE\0\0', 0xaa64, 10), "AArch64 EFI application")
    return {"machine": hex(machine), "subsystem": sub, "bytes": len(data)}


def esp_info(b):
    # FAT12, 8.3 directory records. Read just the EFI/BOOT/BOOTAA64.EFI entry.
    sector, spc, reserved, fats, num_root = struct.unpack_from("<HBHBH", b, 11)
    fat_sectors = struct.unpack_from("<H", b, 22)[0]
    root = (reserved+fats*fat_sectors)*sector
    data = root + ((num_root*32+sector-1)//sector)*sector
    check(b[54:62] == b'FAT12   ' and spc == 1, "unexpected ESP layout")
    directory, length = root, num_root*32
    for label in (b'EFI        ', b'BOOT       ', b'BOOTAA64EFI'):
        idx = next(i for i in range(directory, directory+length, 32) if b[i:i+11] == label)
        cluster, size = struct.unpack_from("<HI", b, idx+26)
        directory, length = data + (cluster-2)*sector, sector
    check(size > 0 and directory+size <= len(b), "EFI size")
    for n in range(cluster, cluster + (size-1)//sector):
        val = struct.unpack_from("<H", b, reserved*sector+n*3//2)[0]
        check((val >> 4 if n%2 else val & 4095) == n+1, "fragmented EFI file")
    app = b[directory:directory+size]
    return dict(path="EFI/BOOT/BOOTAA64.EFI", gbl_string=b'GBL Fastboot' in app,
                sha256=sha(app), **pe_info(app))


def boot_info(b):
    magic, size = struct.unpack_from("<8sI", b)
    version = struct.unpack_from("<I", b, 40)[0]
    check(magic == b'ANDROID!' and version == 4, "boot header")
    kernel = b[4096:4096+size]
    check(kernel[56:60] == b'ARMd', "Linux arm64 image")
    linux = re.search(rb"Linux version ([^ ]+)", kernel)[1].decode()
    return dict(header_version=version, linux=linux, kernel=pe_info(kernel))


def vendor_info(b):
    magic, version, page, _, _, ram = struct.unpack_from("<8s5I", b)
    check(magic == b'VNDRBOOT' and version == 4, "vendor boot v4")
    header, size, addr, table, count, stride, config = struct.unpack_from("<IIQIIII", b, 2096)
    def align(n):
        return (n+page-1)//page*page
    start = align(header)+align(ram)
    dtb = b[start:start+size]
    check(struct.unpack_from(">II", dtb) == (0xd00dfeed, size), "base DTB")
    (CACHE/"o3.dtb").write_bytes(dtb)
    index = start+align(size)
    labels = [b[i+12:i+44].split(b'\0')[0].decode() for i in range(index,index+table,stride)]
    check(len(labels) == count, "ramdisk table")
    cfg = index+align(table)
    return dict(header_version=version, page_size=page, dtb_offset=start, dtb_bytes=size,
                dtb_header_address=hex(addr), dtb_sha256=sha(dtb), ramdisk_labels=labels,
                cmdline=b[28:2076].split(b'\0')[0].decode(), bootconfig=b[cfg:cfg+config].decode().splitlines())


def overlays(b):
    magic, total, header, stride, n, first, page, ver = struct.unpack_from(">8I", b)
    check((magic, header, stride, ver) == (0xd7b7ab1e,32,32,0) and total <= len(b), "DT table")
    found, rows = [], []
    for i in range(n):
        size, start, uid, rev = struct.unpack_from(">4I", b, first+i*stride)
        blob = b[start:start+size]
        check(start+size <= total and struct.unpack_from(">II", blob) == (0xd00dfeed,size), "overlay")
        model = re.search(rb"XiaoMi Xring_o3 [A-Za-z0-9 ]+\x00", blob)
        rows.append(dict(index=i, id=hex(uid), rev=rev, size=size, offset=start, sha256=sha(blob),
                         model=model[0][:-1].decode() if model else None))
        if b"xiaomi-touch-yingtian\0" in blob and rows[-1]["model"] == "XiaoMi Xring_o3 Q81A PAD":
            found.append(i)
            (CACHE/"q81a.dtbo").write_bytes(blob)
    check(len(found) == 1, "ambiguous yingtian overlay")
    return dict(selected=found[0], entries=rows)


def merge():
    # Our Windows CLI truncated the base tree. Pass binary buffers to libfdt.
    dll = TOOLS / "libfdt-1.dll"
    if not dll.exists():
        tool("fdtoverlay", "-i", "o3.dtb", "-o", "q81a.dtb", "q81a.dtbo")
        return
    lib = ctypes.CDLL(str(dll))
    base = (CACHE/"o3.dtb").read_bytes()
    overlay = ctypes.create_string_buffer((CACHE/"q81a.dtbo").read_bytes())
    tree = ctypes.create_string_buffer(2*(len(base)+len(overlay)))
    check(lib.fdt_open_into(base, tree, len(tree)) == 0, "open DTB")
    check(lib.fdt_overlay_apply(tree, overlay) == 0, "apply overlay")
    check(lib.fdt_pack(tree) == 0, "pack DTB")
    size = struct.unpack_from(">I", tree, 4)[0]
    (CACHE/"q81a.dtb").write_bytes(tree.raw[:size])


def main():
    meta = json.loads((REPORT/"ota.json").read_bytes())
    check(meta["metadata_sha256"] == PIN, "wrong metadata")
    result = {"boot": boot_info(read_image("boot", meta)),
              "android_esp": esp_info(read_image("android_esp", meta)),
              "vendor_boot": vendor_info(read_image("vendor_boot", meta)),
              "dtbo": overlays(read_image("dtbo", meta))}
    modules = read_image("vendor_dlkm", meta)
    result["module_name_strings"] = sorted({s.decode() for s in
        re.findall(rb'(?m)^[a-zA-Z0-9_.-]+\.ko$', modules)
        if re.search(rb'yingtian|wlan|mali|nanosic|touch|btmtk', s)})
    result["tool"] = tool("dtc", "--version")
    merge()
    tool("dtc", "-q", "-I", "dtb", "-O", "dts", "-o", "q81a.dts", "q81a.dtb")
    dts = (CACHE/"q81a.dts").read_text(encoding="utf8")
    model = re.search(r'(?m)^\s*model = "([^"]+)";', dts)[1]
    check(model == "XiaoMi Xring_o3 Q81A PAD", "merged model")
    result["merged"] = dict(model=model, sha256=sha((CACHE/"q81a.dtb").read_bytes()))
    (REPORT/"board.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8", newline="\n")
    print(result["merged"], result["module_name_strings"])


if __name__ == "__main__":
    main()
