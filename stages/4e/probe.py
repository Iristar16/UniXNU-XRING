"""Independent static-archive extraction controls in ordinary Linux user space."""
import hashlib,json,pathlib,random,re,subprocess,sys,tempfile
cl=pathlib.Path(sys.argv[1]).resolve();root=pathlib.Path(sys.argv[2]).resolve();tools=pathlib.Path(sys.argv[3]).resolve();prior=pathlib.Path(sys.argv[4]).resolve();strong_driver=pathlib.Path(sys.argv[5]).resolve()
pins=json.loads("[{\"name\":\"consumer.c\",\"sha\":\"047ba0729280c40e31e319cb3e5e55f2d0788163\"},{\"name\":\"required.c\",\"sha\":\"b60d321b2f842b4196430abe6904cf0c6d3e66ff\"},{\"name\":\"optional_weak.c\",\"sha\":\"b61e362df0c9a9900adec65d9889a3327ab3f626\"},{\"name\":\"optional_strong.c\",\"sha\":\"ee9bb2b703bb27ad15c9bd324e5547aa49cac39c\"},{\"name\":\"driver.c\",\"sha\":\"76b787a838003555a21539d4b69e939a1d957bb1\"}]")
for pin in pins:
 b=(prior/pin['name']).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin['sha']
cc=cl/'usr/bin/clang-19';gcc=root/'usr/bin/aarch64-linux-gnu-gcc-14';ar=root/'usr/bin/aarch64-linux-gnu-ar';nm=root/'usr/bin/aarch64-linux-gnu-nm'
llvm_ar=tools/'usr/bin/llvm-ar-19';llvm_nm=tools/'usr/bin/llvm-nm-19';qemu=root/'usr/bin/qemu-aarch64'
ce={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":':'.join(str(r/p) for r in (cl,tools) for p in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))}
ge={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def run(args,e=None,inp=None):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=e,input=inp,timeout=60)
def check(args,e=None,inp=None):
 p=run(args,e,inp);assert p.returncode==0,p.stderr[:800];return p.stdout
rng=random.Random(404);M=(1<<32)-1;cases=[0,1,M,M-1]+[rng.getrandbits(32) for _ in range(10000)]
payload=''.join(f'{x}\n' for x in cases)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);linux={};mac={}
 for target,out in [('aarch64-linux-gnu',linux),('arm64-apple-macos13.0',mac)]:
  folder=d/target;folder.mkdir()
  for name in ('consumer','required','optional_weak','optional_strong'):
   obj=folder/(name+'.o')
   check([cc,'-target',target,'-O2','-std=c11','-ffreestanding','-nostdinc','-fPIC','-c',prior/(name+'.c'),'-o',obj],ce)
   out[name]=obj
 # Archive metadata: static Apple target only, no link or load.
 dar=d/'libdarwin_fixture.a'
 check([llvm_ar,'--format=darwin','rcs',dar,mac['required'],mac['optional_strong']],ce)
 dar_members=check([llvm_ar,'t',dar],ce).splitlines();assert dar_members==['required.o','optional_strong.o']
 dar_index=check([llvm_nm,'--print-armap',dar],ce);assert '_required_add' in dar_index and '_optional_add' in dar_index
 libs={}
 for name,members in [('required',['required']),('weak',['optional_weak']),('strong',['optional_strong']),('combined',['required','optional_strong'])]:
  path=d/('lib'+name+'.a');check([ar,'rcs',path,*[linux[m] for m in members]],ge);assert check([ar,'t',path],ge).splitlines()==[m+'.o' for m in members];libs[name]=path
 scenarios={
   'weak_reference_strong_archive':([linux['required'],libs['strong']],False,8,False),
   'weak_reference_weak_archive':([linux['required'],libs['weak']],False,8,False),
   'required_and_optional_same_archive':([libs['combined']],False,8,False),
   'explicit_strong_reference':([linux['required'],libs['strong']],True,30,True),
   'explicit_reference_to_weak_definition':([linux['required'],libs['weak']],True,18,True),
   'direct_strong_object':([linux['required'],linux['optional_strong']],False,30,True)}
 results={}
 for name,(items,strong,delta,selected) in scenarios.items():
  exe=d/name;driver=strong_driver if strong else prior/'driver.c'
  args=[gcc,'--sysroot='+str(root),'-static','-O2',driver,linux['consumer'],*items,'-o',exe]
  check(args,ge)
  defined=check([nm,'--defined-only',exe],ge)
  actual_selected=bool(re.search(r'^\S+\s+[TW]\s+optional_add$',defined,re.M));assert actual_selected==selected
  expected=''.join((f'{(x+delta)&M} {(x+delta-7)&M}\n' if strong else f'{(x+delta)&M}\n') for x in cases)
  actual=check([qemu,exe],inp=payload);assert actual==expected
  results[name]={'cases':len(cases),'optional_member_selected':actual_selected,'output_sha256':hashlib.sha256(actual.encode()).hexdigest()}
 # A traditional GNU archive before the required reference is not rescanned automatically.
 dest=d/'wrong-order'
 p=run([gcc,'--sysroot='+str(root),'-static',prior/'driver.c',libs['combined'],linux['consumer'],'-o',dest],ge)
 assert p.returncode!=0 and 'undefined reference' in p.stderr and not dest.exists()
 print(json.dumps({'original_sources':pins,'cases_per_linux_variant':len(cases),'linux_variants':results,
 'actual_wrong_order_rejected':True,'darwin_archive_static_members':dar_members,'darwin_archive_index_symbols':['required_add','optional_add'],
 'apple_linked_or_executed':False,'physical_device_tested':False},indent=2,sort_keys=True))
