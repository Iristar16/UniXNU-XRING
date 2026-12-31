"""Independent ordinary C++ layout and optional runtime dependency experiments."""
import hashlib,json,pathlib,random,re,subprocess,sys,tempfile
cl=pathlib.Path(sys.argv[1]).resolve();root=pathlib.Path(sys.argv[2]).resolve();tools=pathlib.Path(sys.argv[3]).resolve();src=pathlib.Path(sys.argv[4]).resolve()
cc=cl/'usr/bin/clang-19';gcc=root/'usr/bin/aarch64-linux-gnu-gcc-14';nm=tools/'usr/bin/llvm-nm-19';qemu=root/'usr/bin/qemu-aarch64'
ce={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":':'.join(str(r/p) for r in (cl,tools) for p in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))}
ge={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def run(args,e=None,inp=None):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=e,input=inp,timeout=60)
def check(args,e=None,inp=None):
 p=run(args,e,inp);assert p.returncode==0,p.stderr[:1000];return p.stdout
rng=random.Random(405);M=(1<<32)-1
cases=[(0,0,0,0),(1,2,3,4),(M,M,M,M),(0,M,0,M)]
# independently generated scalar tuples
cases=cases[:4]+[tuple(rng.getrandbits(32) for _ in range(4)) for _ in range(10000)]
payload=''.join(' '.join(map(str,x))+'\n' for x in cases)
expected=''.join(f'{(x+a+c+(x^b)+c)&M}\n' for x,a,b,c in cases)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);layouts={};objs={}
 for target in ('x86_64-linux-gnu','aarch64-linux-gnu','arm64-apple-macos13.0'):
  common=[cc,'-target',target,'-x','c++','-std=c++17','-Wall','-Wextra','-Werror','-O2','-ffreestanding','-nostdinc','-fno-rtti','-fno-exceptions']
  obj=d/(target+'.o');check([*common,'-c',src/'classes.cpp','-o',obj],ce);objs[target]=obj
  ir=check([*common,'-S','-emit-llvm',src/'classes.cpp','-o','-'],ce)
  layout=next(l for l in ir.splitlines() if l.startswith('@class_layout'))
  nums=list(map(int,re.findall(r'i32 (\d+)',layout)));assert len(nums)==6
  symbols=check([nm,obj],ce)
  thunk=re.search(r'(_+ZThn(\d+)_N7Derived5rightEj)',symbols);assert thunk
  vtable=next(l for l in ir.splitlines() if l.startswith('@_ZTV7Derived ='))
  assert f'i64 -{thunk.group(2)} to ptr' in vtable
  rtti=d/'rtti.cpp';rtti.write_text('struct B{virtual int f();}; struct D:B{}; D* down(B* p){return dynamic_cast<D*>(p);}\n')
  throwing=d/'throw.cpp';throwing.write_text('void give(){throw 7;}\n')
  neg1=run([*common,'-c',rtti,'-o',d/'rtti_bad.o'],ce);neg2=run([*common,'-c',throwing,'-o',d/'throw_bad.o'],ce)
  assert neg1.returncode!=0 and 'requires -frtti' in neg1.stderr
  assert neg2.returncode!=0 and 'exceptions' in neg2.stderr
  # Separate static-only probes establish actual generic runtime symbol dependencies.
  check([*common,'-frtti','-c',rtti,'-o',d/'rtti_ok.o'],ce)
  check([*common,'-fexceptions','-c',throwing,'-o',d/'throw_ok.o'],ce)
  rtti_syms=check([nm,'--undefined-only',d/'rtti_ok.o'],ce);throw_syms=check([nm,'--undefined-only',d/'throw_ok.o'],ce)
  assert '__dynamic_cast' in rtti_syms and '__cxa_throw' in throw_syms
  layouts[target]={'left_size_align':nums[:2],'right_size_align':nums[2:4],'derived_size_align':nums[4:],
   'right_thunk_symbol':thunk.group(1),'this_adjust_bytes':int(thunk.group(2)),
   'rtti_disabled_rejection':True,'exceptions_disabled_rejection':True,
   'enabled_rtti_has_undefined_dynamic_cast':True,'enabled_exceptions_has_undefined_cxa_throw':True}
 assert layouts['aarch64-linux-gnu']['this_adjust_bytes']==40 and layouts['arm64-apple-macos13.0']['this_adjust_bytes']==24
 host=d/'host';check(['gcc','-O2',src/'driver.c',objs['x86_64-linux-gnu'],'-o',host]);assert check([host],inp=payload)==expected
 results={}
 for link in ('static','dynamic'):
  exe=d/link
  check([gcc,'--sysroot='+str(root),'-O2',*(['-static'] if link=='static' else []),src/'driver.c',objs['aarch64-linux-gnu'],'-o',exe],ge)
  actual=check([qemu,*(['-L',root/'usr/aarch64-linux-gnu'] if link=='dynamic' else []),exe],inp=payload);assert actual==expected
  results[link]={'cases':len(cases),'output_sha256':hashlib.sha256(actual.encode()).hexdigest()}
 print(json.dumps({'layouts':layouts,'linux_execution':results,'cases_per_run':len(cases),'native_reference_match':True,
 'sdk_used':False,'apple_linked_or_executed':False,'actual_device_tested':False},sort_keys=True,indent=2))
