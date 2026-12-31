"""Offline comparison of separately acquired public tree metadata only."""
import json, pathlib, re, sys
root=pathlib.Path(sys.argv[1])
load=lambda name: json.loads((root/name).read_text())
manifest=load("manifest.json")
new,old=load("new.json"),load("old.json")
a={entry["path"]:entry["sha"] for entry in new["entries"]}
b={entry["path"]:entry["sha"] for entry in old["entries"]}
gitlinks={entry["path"]:entry["sha"] for entry in manifest if entry["mode"]=="160000"}
changes=[k for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
pattern=re.compile(r"DriverKit|OSMetaClass|OSObjectRef|IORPC|OSObject\.|\.iig$",re.I)
tests={}
def check(name,condition):
    tests[name]=bool(condition)
    assert condition,name
check("exact release pair",gitlinks["IOKitUser"]==new["commit"]=="23a611d9d194b63465f6df2abfdda63d71c87e97"
      and gitlinks["xnu"]=="ac9718fb1af618d5ce8678d0dc6e8a58f252216f")
check("manifest count",len(gitlinks)==171)
check("no DriverKit-named gitlink",not any("driverkit" in p.lower() for p in gitlinks))
check("both untruncated",not new["truncated"] and not old["truncated"])
check("blob counts",len(a)==len(b)==334)
check("same path set",a.keys()==b.keys())
check("two changes",len(changes)==2)
check("only power-management changes",all(p.startswith("pwr_mgt.subproj/") for p in changes))
check("no matching filenames",not any(pattern.search(p) for p in a.keys()|b.keys()))
check("same license blob",a["APPLE_LICENSE"]==b["APPLE_LICENSE"]=="71fe6fd79ce1fcf95157b4627fd864de0ae17897")
print(json.dumps({"scope":"public metadata only","count":len(tests),"checks":tests,
                  "unchanged_blobs":len(a)-len(changes),
                  "changes":[{"path":p,"before":b[p],"after":a[p]} for p in changes]},indent=2))
