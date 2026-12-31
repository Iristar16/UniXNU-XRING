"""Ordinary arithmetic cross-architecture verification; private extracted toolchain only."""
import hashlib,json,os,pathlib,struct,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]).resolve(); source=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def run(args,environment=None):
 return subprocess.run([str(x) for x in args],capture_output=True,text=True,timeout=45,env=environment)
def check(args,environment=None):
 p=run(args,environment);assert p.returncode==0,p.stderr;return p.stdout
def elf(p):
 b=p.read_bytes();assert b[:6]==b'\x7fELF\x02\x01'
 _,machine=struct.unpack_from('<HH',b,16)
 return {"machine":machine,"size":len(b),"sha256":hashlib.sha256(b).hexdigest()}
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);host=d/'host';static=d/'static';dynamic=d/'dynamic';bad=d/'not_elf'
 common=['-std=c11','-Wall','-Wextra','-Werror','-O2',source]
 check(['gcc',*common,'-o',host])
 check([cc,'--sysroot='+str(root),*common,'-static','-o',static],env)
 check([cc,'--sysroot='+str(root),*common,'-o',dynamic],env)
 result=check([host]).strip()
 a=check([qemu,static]).strip()
 b=check([qemu,'-L',root/'usr/aarch64-linux-gnu',dynamic]).strip()
 expected=f"{(0x123456789abcdef0^0x1122334455667788)+17:016x}"
 assert result==a==b==expected
 assert elf(host)['machine']==62 and elf(static)['machine']==elf(dynamic)['machine']==183
 bad.write_bytes(b'not a valid executable')
 negatives={
  "wrong_machine":run([qemu,host]).returncode!=0,
  "malformed_file":run([qemu,bad]).returncode!=0,
  "invalid_arch_option":run([cc,'--sysroot='+str(root),'-march=invalid-arch',*common,'-o',d/'bad'],env).returncode!=0}
 assert all(negatives.values())
 print(json.dumps({"compiler_target":check([cc,'-dumpmachine'],env).strip(),
 "compiler_version":check([cc,'-dumpfullversion'],env).strip(),
 "emulator_version":check([qemu,'--version']).splitlines()[0],
 "elf":{name:elf(p) for name,p in [('host',host),('aarch64_static',static),('aarch64_dynamic',dynamic)]},
 "outputs":{"host":result,"static":a,"dynamic":b,"independent":expected},
 "negatives":negatives,"hardware_tested":False,"system_build":False,"root_install":False},indent=2,sort_keys=True))
