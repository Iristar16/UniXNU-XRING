"""Cross-architecture differential verification of exact prior generic experiments."""
import contextlib, hashlib, io, json, os, pathlib, runpy, shlex, struct, subprocess, sys, tempfile
root=pathlib.Path(sys.argv[1]).resolve()
dirs={key:pathlib.Path(path).resolve() for key,path in zip(("3p","3q","3r","3s"),sys.argv[2:6])}
rows=json.loads("[{\"stage\":\"3p\",\"file\":\"tick_math.c\",\"sha\":\"9eeca6218632732d95d8054e68d2139d657b8ce6\"},{\"stage\":\"3p\",\"file\":\"probe.py\",\"sha\":\"1e2e6d777a89a16210f0a88f1b850674b8ec87b8\"},{\"stage\":\"3p\",\"file\":\"checks.json\",\"sha\":\"d1180baa379d4564137a7cb28c5f635f6d28c91e\"},{\"stage\":\"3q\",\"file\":\"event_queue.c\",\"sha\":\"6f45e9cfdd9a4226a1b0dbf2dbcdcac756ae2b3d\"},{\"stage\":\"3q\",\"file\":\"probe.py\",\"sha\":\"3f54b6477986115134bcf5324714854784d90281\"},{\"stage\":\"3q\",\"file\":\"checks.json\",\"sha\":\"f7a1da7b29098c179a73c3ca1808333c3c2f03de\"},{\"stage\":\"3r\",\"file\":\"record.c\",\"sha\":\"2a5ad337a9c0b74b1599afc78e39213e0b3f7912\"},{\"stage\":\"3r\",\"file\":\"probe.py\",\"sha\":\"16555bc8dd34a1b26d43b823c90eda4abe71f0f7\"},{\"stage\":\"3r\",\"file\":\"checks.json\",\"sha\":\"536d42e22519acd2fa360c9c4575e26bfa8505fd\"},{\"stage\":\"3s\",\"file\":\"probe.py\",\"sha\":\"f9e8ae9da12834f661685104bfc937bf84aacdb3\"},{\"stage\":\"3s\",\"file\":\"checks.json\",\"sha\":\"14e3bf133f9f09f5a21bb06cb6de98bcda0f3316\"}]")
for row in rows:
    p=dirs[row["stage"]]/row["file"];b=p.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row["sha"],p.name
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
sources=[dirs[k]/name for k,name in zip(("3p","3q","3r"),("tick_math.c","event_queue.c","record.c"))]
def check(args,environment=None):
    p=subprocess.run([str(x) for x in args],capture_output=True,text=True,timeout=180,env=environment)
    assert p.returncode==0,(p.returncode,p.stderr[:800])
    return p.stdout
def json_digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def elf(exe,static):
    data=exe.read_bytes();assert data[:6]==b'\x7fELF\x02\x01'
    kind,machine=struct.unpack_from('<HH',data,16);assert machine==183 and kind in (2,3)
    read=check(['readelf','-l',exe]);assert ("INTERP" in read)==(not static)
    return {"machine":machine,"type":kind,"interpreter":not static,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
with tempfile.TemporaryDirectory() as td:
    work=pathlib.Path(td);results={};wrappers={}
    for variant in ("static","dynamic"):
        exes=[];r={}
        for stage,source in zip(("3p","3q","3r"),sources):
            exe=work/f"{variant}-{stage}"
            flags=['-static'] if variant=='static' else []
            check([cc,'--sysroot='+str(root),'-std=c11','-Wall','-Wextra','-Werror','-O2',*flags,source,'-o',exe],env)
            metadata=elf(exe,variant=='static')
            wrapper=work/f"run-{variant}-{stage}"
            args=[str(qemu)]+([] if variant=='static' else ['-L',str(root/'usr/aarch64-linux-gnu')])+[str(exe)]
            wrapper.write_text("#!/bin/sh\nexec "+' '.join(shlex.quote(x) for x in args)+' "$@"\n');wrapper.chmod(0o700)
            exes.append(wrapper)
            actual=json.loads(check([sys.executable,dirs[stage]/'probe.py',wrapper]))
            expected=json.loads((dirs[stage]/'checks.json').read_text())
            assert actual==expected,stage
            r[stage]={"matching_published_json":True,"cases":actual.get("cases",actual.get("operations")),"input_sha256":actual["input_sha256"],"output_sha256":actual["output_sha256"],"elf":metadata}
        wrappers[variant]=exes;results[variant]=r
    # Run the exact published 3S probe as written, retain its experiment function
    # and original reference, then pass the already-compiled AArch64 wrappers.
    argv=sys.argv
    try:
        sys.argv=[str(dirs['3s']/'probe.py'),*map(str,sources)]
        captured=io.StringIO()
        with contextlib.redirect_stdout(captured):ns=runpy.run_path(sys.argv[0])
    finally:sys.argv=argv
    expected=json.loads((dirs["3s"]/'checks.json').read_text());assert json.loads(captured.getvalue())==expected
    end_to_end={}
    for variant in ("static","dynamic"):
        ns["rng"].seed(320)
        actual=ns["experiment"](wrappers[variant])
        assert actual==expected,variant+" pipeline"
        end_to_end[variant]={"matching_published_json":True,"scenarios":actual["scenarios"],
        "input_events":actual["input_events"],"delivery_order_sha256":actual["delivery_order_sha256"],"record_output_sha256":actual["record_output_sha256"],"canonical_json_sha256":json_digest(actual)}
print(json.dumps({"verified_inputs":rows,"compiler_target":check([cc,'-dumpmachine'],env).strip(),
"compiler_version":check([cc,'-dumpfullversion'],env).strip(),"emulator":check([qemu,'--version']).splitlines()[0],
"individual":results,"end_to_end":end_to_end,"architecture_runs":2,
"per_architecture_individual_cases":sum(v["cases"] for v in results["static"].values()),
"physical_device_tested":False,"target_os_tested":False},sort_keys=True,indent=2))
