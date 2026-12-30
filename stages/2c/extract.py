"""Offline: inspect the two pinned lhasa OTA ranges and merge Q18 only."""
import base64, json, re, struct, sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import ota, board
from board import sha, check
URL = "https://cdnorg.d.miui.com/OS4.0.100.1.XPNCNXM/lhasa-ota_full-OS4.0.100.1.XPNCNXM-user-17.0-778848b613.zip"
PIN = "d46ef62314cf98249ba1cccfe419d2c164778e9a843847f86a07604bcec3fdf6"

def load_parts():
    head = (D/"head.bin").read_bytes()
    props = dict(line.split("=",1) for line in (D/"props.range").read_text().splitlines())
    lines = head[69:793].decode().splitlines()
    check("pre-device=lhasa" in lines and any(s.startswith("post-build=Xiaomi/lhasa/lhasa:") for s in lines), "identity")
    check(lines[0].startswith("ota-property-files=payload_metadata.bin:5260:377315,payload.bin:5260:10626457709,payload_properties.txt:10626463027:157,"), "layout")
    start = 5260
    magic, version, n, sig = struct.unpack_from(">4sQQI",head,start)
    check((magic,version,n+24+sig)==(b"CrAU",2,377315), "payload")
    check(sha(head[start:start+24+n])==PIN==base64.b64decode(props["METADATA_HASH"]).hex()
          and int(props["METADATA_SIZE"])==n+24 and int(props["FILE_SIZE"])==10626457709, "manifest")
    pb = ota.fields(head[start+24:start+24+n])
    out = dict(url=URL, identity=["pre-device=lhasa"], metadata_sha256=PIN, partitions={})
    for p in map(ota.fields,pb[13]):
        name = p[1][0].decode()
        if name not in ("dtbo","vendor_boot"):
            continue
        info = ota.fields(p[7][0])
        ops = list(map(ota.fields,p[8]))
        size, digest = info[1][0], info[2][0].hex()
        data = (D/(name+".range")).read_bytes()
        check(len(data)==sum(o[3][0] for o in ops) and size<=256*1024**2, name)
        img = ota.unpack((size,digest,ops),pb.get(3,[4096])[0],data)
        (D/(name+".img")).write_bytes(img)
        out["partitions"][name] = dict(zip_offset=start+377315+ops[0][2][0],compressed_bytes=len(data),
                                        compressed_sha256=sha(data),operations=len(ops),size=size,sha256=digest)
    check(set(out["partitions"])=={"dtbo","vendor_boot"},"missing partition")
    return out

def select(data):
    magic,total,header,stride,count,first,page,ver=struct.unpack_from(">8I",data)
    check((magic,header,stride,ver)==(0xd7b7ab1e,32,32,0) and first+stride*count<=total<=len(data),"table")
    rows, matches = [], []
    for i in range(count):
        size,offset,uid,rev=struct.unpack_from(">4I",data,first+i*stride)
        blob = data[offset:offset+size]
        check(offset+size<=total and struct.unpack_from(">II",blob)==(0xd00dfeed,size),"FDT")
        m = re.search(rb"XiaoMi Xring_o3 [A-Za-z0-9 ]+\x00",blob)
        model = m[0][:-1].decode() if m else None
        rows.append(dict(index=i,offset=offset,size=size,id=hex(uid),rev=rev,model=model,sha256=sha(blob)))
        if model=="XiaoMi Xring_o3 Q18 PHONE" and b"xiaomi-touch-lhasa\0" in blob:
            matches.append((i,blob))
    check(len(matches)==1,"missing or ambiguous Q18")
    i,blob = matches[0]
    (D/"q18.dtbo").write_bytes(blob)
    return dict(selected=i,entries=rows)

def main():
    out=load_parts()
    board.CACHE=D
    vendor=board.vendor_info((D/"vendor_boot.img").read_bytes())
    out["vendor_boot"]={key:vendor[key] for key in ("dtb_sha256","dtb_bytes","dtb_offset")}
    out["dtbo"]=select((D/"dtbo.img").read_bytes())
    # Merge with Q18-specific filenames to prevent confusion with Q81A.
    import ctypes as c
    lib=c.CDLL(str(board.TOOLS/"libfdt-1.dll"))
    dtb=(D/"o3.dtb").read_bytes()
    overlay=c.create_string_buffer((D/"q18.dtbo").read_bytes())
    tree=c.create_string_buffer(2*(len(dtb)+len(overlay)))
    check(lib.fdt_open_into(dtb,tree,len(tree))==0 and lib.fdt_overlay_apply(tree,overlay)==0
          and lib.fdt_pack(tree)==0,"merge")
    merged=tree.raw[:struct.unpack_from(">I",tree,4)[0]]
    (D/"q18.dtb").write_bytes(merged)
    out["merged_sha256"]=sha(merged)
    board.tool("dtc","-q","-I","dtb","-O","dts","-o","q18.dts","q18.dtb")
    (D/"manifest.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
    print(out["partitions"],out["vendor_boot"]["dtb_sha256"],out["dtbo"]["entries"][out["dtbo"]["selected"]])

if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download four fixed public ranges")
    if parser.parse_args().fetch:
        ota.CACHE = D
        ota.URL = URL.replace("cdnorg.d.", "bn.d.")
        for file, offset, size in (("head.bin",0,1048576), ("props.range",10626463027,157),
                                   ("dtbo.range",36986298,208085), ("vendor_boot.range",10312347468,52673822)):
            ota.get_range(file,offset,size,True)
    main()
