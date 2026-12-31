"""Finite concurrent userspace experiment on host and generic AArch64 user emulation."""
import functools, json, operator, os, pathlib, struct, subprocess, sys, tempfile
root=pathlib.Path(sys.argv[1]).resolve();source=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
MAX=(1<<64)-1;K=11400714819323198485
def check(args,environment=None,timeout=40):
 p=subprocess.run([str(x) for x in args],text=True,capture_output=True,timeout=timeout,env=environment)
 assert p.returncode==0,(p.returncode,p.stderr[:800]);return p.stdout
def expected(n,wrap):
 vals=[((i*K)&MAX)^0x9e3779b97f4a7c15 for i in range(n)]
 final=((MAX-n//2 if wrap else 0)+n)&MAX
 return [str(n),f"{sum(vals)&MAX:016x}",f"{functools.reduce(operator.xor,vals,0):016x}",f"{final:016x}"]
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);variants={}
 for name,compiler,flags in [("host","gcc",[]),("aarch64_static",cc,["--sysroot="+str(root),"-static"]),("aarch64_dynamic",cc,["--sysroot="+str(root)])]:
  exe=d/name
  check([compiler,*flags,"-std=c11","-Wall","-Wextra","-Werror","-O2","-pthread",source,"-o",exe],env if name!="host" else None)
  raw=exe.read_bytes();assert raw[:6]==b'\x7fELF\x02\x01';machine=struct.unpack_from('<H',raw,18)[0]
  assert machine==(62 if name=="host" else 183)
  run=[exe] if name=="host" else [qemu,*(['-L',root/'usr/aarch64-linux-gnu'] if name.endswith("dynamic") else []),exe]
  cases=[];total=0;lockfree=set()
  for cap in (1,2,16,256,1024):
   for mode in (0,1,2):
    for wrap in (0,1):
     n=12000 if cap<16 else 30000
     out=check([*run,cap,n,mode,wrap]).strip().split()
     assert out[:4]==expected(n,wrap), (name,cap,n,mode,wrap,out)
     lockfree.add(out[4]);total+=n
     cases.append({"capacity":cap,"events":n,"mode":mode,"wrap":bool(wrap),"seen":int(out[0]),"sum":out[1],"xor":out[2],"final_index":out[3]})
  rejects=0
  for args in [(0,100,0,0),(3,100,0,0),(2048,5000,0,0),(16,2,0,0),(4,100,3,0),(4,100,0,2)]:
   p=subprocess.run([str(x) for x in [*run,*args]],capture_output=True,timeout=15);assert p.returncode==2;rejects+=1
  variants[name]={"machine":machine,"cases":cases,"events":total,"negative_cases":rejects,"reported_index_lockfree":sorted(lockfree)}
 assert variants["host"]["cases"]==variants["aarch64_static"]["cases"]==variants["aarch64_dynamic"]["cases"]
 print(json.dumps({"variants":variants,"per_variant_events":variants["host"]["events"],"per_variant_scenarios":30,
 "events_all_variants":sum(v["events"] for v in variants.values()),"mismatches":0,"physical_device_tested":False,
 "memory_model_proof":False},sort_keys=True,indent=2))
