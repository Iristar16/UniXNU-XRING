"""Resolve board references in the differing controller properties."""
from compare import D, load, tree, sha, check, json
m=load(D/"comparison.json")
out={}
for name in ("pad","fold"):
    data=(D/(name+".dtb")).read_bytes()
    check(sha(data)==m["input_sha256"][name],name)
    t=tree(data)
    refs={v["phandle"]:k for k,v in t.items() if "phandle" in v}
    result={}
    for path,info in m["subtrees"].items():
        for key in info["delta"].get(path,[]):
            v=t[path].get(key)
            if v is None:
                value=None
            elif key in ("pinctrl-0","pinctrl-1","components","ssusb_redriver"):
                value=[refs[v[i:i+4]] for i in range(0,len(v),4)]
            elif key=="pinctrl-names":
                value=v.rstrip(b"\0").decode().split("\0")
            else:
                value=v.hex() if v else True
            result[key]=value
    out[name]=result
p,q=out["pad"],out["fold"]
check(p["pinctrl-0"][0].endswith("gpio_066_init") and q["pinctrl-0"] is None,"UFS")
check(p["ssusb_redriver"] and q["ssusb_redriver"] is None and p["u3-eye-param-host"]!=q["u3-eye-param-host"],"USB")
check(set(q["components"])-set(p["components"])=={"/soc/dsi_display1"},"DSI")
(D/"wiring.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
print("PASS: UFS pinctrl, USB redriver and tuning, additional DSI path")
