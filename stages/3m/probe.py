"""Independent generator/metadata checks; no SDK or system integration."""
import sys, subprocess, pathlib, tempfile, hashlib, json, os
from collections import Counter

ROOT=pathlib.Path(sys.argv[1]).resolve()
EXPECTED={
"posix.sh":"ea2e46b0a8d29e1d5f265757f4c3b200eac0df1c",
"symbol.sh":"24fb244de83c454bf1a79602547a8a8b67d9b94b",
"makefile":"9dbbd6683d7721bcb128c0b3895722a629d30ef5",
"cdefs.h":"8b810050fab1aaf227de97edcfd0e55f6ae3fc2b",
"ptrcheck.h":"934f2050e76388313f29d53eac7fedb989ab3825",
"availability-CMakeLists.txt":"20ea2cda5cc959a4c7d038a0eac65861b5732127",
"availability.dsl":"385b9b453170fd68294044b133010e4143a5598b",
"availability":"1abd7116f72a0be9cb867d5c2a53661d2205a725",
"cf-target.h":"e9f4c6e5668450428cb86bf158df55d56809c352",
}
for name,wanted in EXPECTED.items():
    b=(ROOT/name).read_bytes()
    digest=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    assert digest==wanted, name
def run(args,text=None):
    return subprocess.run(args,input=text,text=True,capture_output=True,timeout=20,
                          env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
tests=[]
def check(name,passed):
    tests.append({"case":name,"pass":bool(passed)})
    assert passed,name
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)
    a,b=p/"first.h",p/"second.h"
    check("posix_generator_success",run(["/bin/sh",str(ROOT/"posix.sh"),str(a)]).returncode==0)
    check("deterministic_repeat",run(["/bin/sh",str(ROOT/"posix.sh"),str(b)]).returncode==0 and a.read_bytes()==b.read_bytes())
    def process(header,prelude):
        return run(["gcc","-E","-P","-x","c","-"],prelude+'\n#include "'+str(header)+'"\n')
    # Inspect expansion of an individual generated macro in an explicitly synthetic fixture.
    # We do not masquerade as a real operating-system header set.
    for threshold in (198808,199009,199209,199309,199506,200112,200809):
        macro=f"___POSIX_C_DEPRECATED_STARTING_{threshold}L"
        for kind,decl,wanted in (
            ("below",f"#define _POSIX_C_SOURCE {threshold-1}L",""),
            ("exact",f"#define _POSIX_C_SOURCE {threshold}L","DEPRECATED_MARK"),
            ("darwin",f"#define _POSIX_C_SOURCE {threshold}L\n#define _DARWIN_C_SOURCE 1",""),
            ("unset","","")):
            prefix="#define _CDEFS_H_ 1\n#define __deprecated DEPRECATED_MARK\n"+decl
            q=run(["gcc","-E","-P","-x","c","-"],prefix+'\n#include "'+str(a)+'"\n'+macro+"\n")
            check(f"posix_{threshold}_{kind}",q.returncode==0 and q.stdout.strip()==wanted)
    check("direct_include_rejected",process(a,"").returncode!=0)
    check("posix_usage_rejected",run(["/bin/sh",str(ROOT/"posix.sh")]).returncode!=0)
    missing=p/"empty-directory";missing.mkdir()
    alias=p/"alias.h"
    q=run(["/bin/bash",str(ROOT/"symbol.sh"),str(missing),str(alias)])
    check("missing_availability_dependency_rejected",q.returncode!=0 and not alias.exists())
    result={"schema":1,"verified_git_blobs":EXPECTED,"test_count":len(tests),
            "pass_count":sum(t["pass"] for t in tests),"tests":tests,
            "posix_output_bytes":a.stat().st_size,
            "posix_output_sha256":hashlib.sha256(a.read_bytes()).hexdigest(),
            "symbol_output_generated":False,"full_target_headers_verified":False,"sdk_assembled":False,
            "hardware_tested":False}
print(json.dumps(result,indent=2))
