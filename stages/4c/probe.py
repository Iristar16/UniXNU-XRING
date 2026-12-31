"""Actual ordinary shared-library ABI/loading checks in isolated user-space directories."""
import hashlib,json,pathlib,random,re,shutil,struct,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]).resolve();src=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
runenv={"PATH":"/usr/bin:/bin","LC_ALL":"C"}
def run(args,e=None,inp=None):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=e,input=inp,timeout=45)
def check(args,e=None,inp=None):
 p=run(args,e,inp);assert p.returncode==0,p.stderr[:1000];return p.stdout
rng=random.Random(402);M=(1<<32)-1
cases=[(0,0),(M,M),(M,1),(1,M)]+[(rng.getrandbits(32),rng.getrandbits(32)) for _ in range(20000)]
payload=''.join(f'{a} {b}\n' for a,b in cases)
expected=''.join(f'{((a*33)&M)^((b+17)&M)}\n' for a,b in cases)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);lib='libarithfixture.so.1';results={}
 def build_lib(where,compiler,base,extra=()):
  where.mkdir(exist_ok=True);out=where/lib
  check([compiler,*base,'-std=c11','-Wall','-Wextra','-Werror','-O2','-fPIC','-fvisibility=hidden','-shared',
    '-Wl,-soname,'+lib,*extra,src/'library.c','-o',out],env if compiler==cc else runenv)
  return out
 def client(where,compiler,base):
  out=where/'client'
  check([compiler,*base,'-std=c11','-Wall','-Wextra','-Werror','-O2',src/'client.c',
     '-L'+str(where),'-Wl,-rpath,$ORIGIN','-Wl,-z,now','-l:'+lib,'-o',out],env if compiler==cc else runenv)
  return out
 host=d/'native';hostlib=build_lib(host,'gcc',[]);hostexe=client(host,'gcc',[])
 assert check([hostexe],runenv,payload)==expected
 base=['--sysroot='+str(root)]
 good=d/'arm';goodlib=build_lib(good,cc,base);goodexe=client(good,cc,base)
 def arm(exe,inp=payload):return run([qemu,'-L',root/'usr/aarch64-linux-gnu',exe],runenv,inp)
 def machine(p):return struct.unpack_from('<H',p.read_bytes(),18)[0]
 assert machine(goodlib)==machine(goodexe)==183 and machine(hostlib)==62
 dynlib=check(['readelf','-d',goodlib]);dynexe=check(['readelf','-d',goodexe])
 assert re.search(r'\(SONAME\).*\[libarithfixture\.so\.1\]',dynlib)
 assert re.search(r'\(NEEDED\).*\[libarithfixture\.so\.1\]',dynexe)
 assert re.search(r'\(RUNPATH\).*\[\$ORIGIN\]',dynexe)
 symbols=check(['readelf','--dyn-syms','-W',goodlib])
 export=set()
 for line in symbols.splitlines():
  p=line.split()
  if len(p)>=8 and p[4]=='GLOBAL' and p[6]!='UND': export.add(p[-1])
 assert 'toy_abi_version' in export and 'toy_mix' in export and 'internal_mix' not in export
 first=arm(goodexe);assert first.returncode==0 and first.stdout==expected
 moved=d/'moved';shutil.copytree(good,moved);second=arm(moved/'client');assert second.returncode==0 and second.stdout==expected
 def variant(name):
  where=d/name;where.mkdir();shutil.copy2(goodexe,where/'client');return where
 missing=variant('missing');p=arm(missing/'client','');assert p.returncode!=0 and lib in p.stderr
 missing_symbol=variant('missing-symbol');build_lib(missing_symbol,cc,base,['-DOMIT_MIX']);q=arm(missing_symbol/'client','');assert q.returncode!=0 and 'undefined symbol' in q.stderr and 'toy_mix' in q.stderr
 wrong_machine=variant('wrong-machine');shutil.copy2(hostlib,wrong_machine/lib);r=arm(wrong_machine/'client','');assert r.returncode!=0 and lib in r.stderr
 wrong_version=variant('wrong-version');build_lib(wrong_version,cc,base,['-DAPI_VERSION=2']);s=arm(wrong_version/'client','');assert s.returncode==3 and s.stdout.strip()=='ABI_VERSION_MISMATCH'
 hidden=d/'hidden.c';hidden.write_text('extern unsigned internal_mix(unsigned,unsigned); int main(void){return (int)internal_mix(1,2);}\n')
 h=run([cc,*base,hidden,'-L'+str(good),'-l:'+lib,'-o',d/'bad'],env);assert h.returncode!=0 and 'undefined reference' in h.stderr
 print(json.dumps({'cases_per_successful_run':len(cases),'positive':{'native':True,'aarch64_private':True,'aarch64_moved_directory':True},
 'output_sha256':hashlib.sha256(expected.encode()).hexdigest(),'input_sha256':hashlib.sha256(payload.encode()).hexdigest(),
 'elf_machines':{'native_library':62,'aarch64_library':183,'aarch64_client':183},
 'soname':lib,'needed':lib,'runpath':'$ORIGIN','exported_api':sorted(export&{'toy_abi_version','toy_mix','internal_mix'}),
 'negative':{'missing_library':True,'missing_symbol':True,'wrong_architecture_library':True,'interface_version_mismatch':True,'hidden_symbol_link_rejected':True},
 'system_installed':False,'physical_device_tested':False,'target_os_tested':False},sort_keys=True,indent=2))
