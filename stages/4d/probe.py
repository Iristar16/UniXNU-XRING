"""Independent optional ordinary symbol test, static Apple metadata only."""
import hashlib,json,pathlib,random,re,struct,subprocess,sys,tempfile
cl=pathlib.Path(sys.argv[1]).resolve();root=pathlib.Path(sys.argv[2]).resolve();tools=pathlib.Path(sys.argv[3]).resolve();src=pathlib.Path(sys.argv[4]).resolve()
cc=cl/'usr/bin/clang-19';gcc=root/'usr/bin/aarch64-linux-gnu-gcc-14';reader=tools/'usr/bin/llvm-readobj-19';qemu=root/'usr/bin/qemu-aarch64'
clenv={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":':'.join(str(r/p) for r in (cl,tools) for p in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))}
gcenv={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
runenv={"PATH":"/usr/bin:/bin","LC_ALL":"C"}
def run(args,e=None,inp=None):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=e,input=inp,timeout=60)
def check(args,e=None,inp=None):
 p=run(args,e,inp);assert p.returncode==0,p.stderr[:800];return p.stdout
def stat(obj,macho):
 text=check([reader,'--symbols','--relocations',obj],clenv);syms={}
 for block in re.findall(r'\n\s*Symbol \{(.*?)\n\s*\}',text,re.S):
  m=re.search(r'Name: (.+?) \(',block)
  if not m:continue
  name=m.group(1);normal=name.removeprefix('_') if macho else name
  if normal not in ('required_add','optional_add','calculate'):continue
  undefined=('Type: Undef (' if macho else 'Section: Undefined (') in block
  weak=('WeakRef (' in block or 'WeakDef (' in block) if macho else 'Binding: Weak (' in block
  syms[normal]={'name':name,'undefined':undefined,'weak':weak,
   'weak_reference':undefined and weak,'weak_definition':not undefined and weak}
 return syms
rng=random.Random(403);M=(1<<32)-1
cases=[0,1,M,M-1]+[rng.getrandbits(32) for _ in range(10000)]
payload=''.join(f'{x}\n' for x in cases)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);meta={};elf={}
 for target in ('aarch64-linux-gnu','arm64-apple-macos13.0'):
  row={}
  for name in ('consumer','required','optional_weak','optional_strong'):
   obj=d/(target+'-'+name+'.o')
   check([cc,'-target',target,'-std=c11','-Wall','-Wextra','-Werror','-O2','-ffreestanding','-nostdinc','-fPIC','-c',src/(name+'.c'),'-o',obj],clenv)
   row[name]=stat(obj,'apple' in target)
   if target=='aarch64-linux-gnu':elf[name]=obj
  assert row['consumer']['optional_add']['weak_reference']
  assert row['consumer']['required_add']['undefined'] and not row['consumer']['required_add']['weak']
  assert row['optional_weak']['optional_add']['weak_definition']
  assert not row['optional_strong']['optional_add']['weak'] and not row['optional_strong']['optional_add']['undefined']
  meta[target]=row
 variants={'missing_optional':([],8),'weak_only':(['optional_weak'],18),
   'weak_then_strong':(['optional_weak','optional_strong'],30),'strong_then_weak':(['optional_strong','optional_weak'],30)}
 observations={}
 for name,(optional,delta) in variants.items():
  expect=''.join(f'{(x+delta)&M}\n' for x in cases)
  for link in ('static','dynamic'):
   exe=d/(name+'-'+link)
   code=[elf['consumer'],elf['required'],*[elf[o] for o in optional]]
   check([gcc,'--sysroot='+str(root),'-O2',*(['-static'] if link=='static' else []),src/'driver.c',*code,'-o',exe],gcenv)
   raw=exe.read_bytes();assert struct.unpack_from('<H',raw,18)[0]==183
   actual=check([qemu,*(['-L',root/'usr/aarch64-linux-gnu'] if link=='dynamic' else []),exe],runenv,payload)
   assert actual==expect,(name,link)
   observations[name+'/'+link]={'cases':len(cases),'delta':delta,'sha256':hashlib.sha256(actual.encode()).hexdigest(),'machine':183}
 negatives={}
 for name,objs,diag in [('missing_required',[elf['consumer'],elf['optional_weak']],'undefined reference'),
 ('duplicate_strong',[elf['consumer'],elf['required'],elf['optional_strong'],elf['optional_strong']],'multiple definition')]:
  dest=d/(name+'-bad')
  p=run([gcc,'--sysroot='+str(root),'-static',src/'driver.c',*objs,'-o',dest],gcenv)
  assert p.returncode!=0 and diag in p.stderr and not dest.exists(),name;negatives[name]=True
 print(json.dumps({'static_symbols':meta,'cases_per_variant':len(cases),'linux_executions':observations,'negative_links':negatives,
  'total_linux_cases':len(cases)*len(observations),'apple_linked':False,'apple_executed':False,'physical_device_tested':False},sort_keys=True,indent=2))
