"""Ordinary fixed-byte interface validation across three compiler targets."""
import collections,hashlib,json,pathlib,random,re,struct,subprocess,sys,tempfile
cl=pathlib.Path(sys.argv[1]).resolve();root=pathlib.Path(sys.argv[2]).resolve();src=pathlib.Path(sys.argv[3]).resolve()
cc=cl/'usr/bin/clang-19';gcc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
ce={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(cl/'usr/lib/x86_64-linux-gnu')+':'+str(cl/'usr/lib/llvm-19/lib')}
ge={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def check(args,e=None,inp=None):
 p=subprocess.run([str(x) for x in args],text=True,capture_output=True,env=e,input=inp,timeout=60)
 assert p.returncode==0,p.stderr[:800];return p.stdout
def oracle(raw,cap,mode):
 if mode in (1,2) or len(raw)!=12:return 'E1 1'
 if raw[:3]!=b'QR\1' or raw[3] not in (1,2):return 'E2 1'
 if cap<8:return 'E3 1'
 a,b=struct.unpack(('>' if raw[3]==2 else '<')+'II',raw[4:])
 return 'OK '+struct.pack('<II',(a+b)&0xffffffff,a^b).hex()+' 1'
rng=random.Random(406);rows=[];stats=collections.Counter()
def add(raw,cap=16,mode=0):
 e=oracle(raw,cap,mode);rows.append((raw,cap,mode,e));stats[e.split()[0]]+=1
for k in range(12000):
 a,b=rng.getrandbits(32),rng.getrandbits(32)
 if k==0:a=b=0xffffffff
 le=b'QR\1\1'+struct.pack('<II',a,b);be=b'QR\1\2'+struct.pack('>II',a,b);assert oracle(le,16,0)==oracle(be,16,0)
 add(le);add(be)
 if k%2==0:
  add(le[:rng.randrange(12)]);add(le[:2]+b'\2'+le[3:]);add(le[:3]+b'\3'+le[4:]);add(le,rng.randrange(8))
  if k%4==0:add(le,16,1);add(le,16,2)
for _ in range(2000):add(rng.randbytes(rng.randrange(0,41)),rng.randrange(17))
payload=''.join(f'{cap} {mode} {raw.hex() or "-"}\n' for raw,cap,mode,_ in rows)
expected=''.join(e+'\n' for _,_,_,e in rows)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);layouts={};objs={}
 for target in ('x86_64-linux-gnu','aarch64-linux-gnu','arm64-apple-macos13.0'):
  common=[cc,'-target',target,'-x','c++','-std=c++17','-Wall','-Wextra','-Werror','-O2','-ffreestanding','-nostdinc','-fno-rtti','-fno-exceptions']
  ir=check([*common,'-S','-emit-llvm',src/'contract.cpp','-o','-'],ce)
  l=next(l for l in ir.splitlines() if l.startswith('@implementation_layout'))
  vals=list(map(int,re.findall(r'i32 (\d+)',l)));assert len(vals)==2
  s=next(l for l in ir.splitlines() if l.startswith('define ') and '@process_bytes(' in l)
  params=s.split('@process_bytes(',1)[1].split(')',1)[0].split(',')
  sig=[p.strip().split()[0] for p in params]
  assert sig==['ptr','i32','ptr','i32'] and 'i32 @process_bytes' in s
  obj=d/(target+'.o');check([*common,'-c',src/'contract.cpp','-o',obj],ce);objs[target]=obj
  layouts[target]={'internal_class_size_align':vals,'external_parameter_types':sig,'external_return_type':'i32'}
 assert layouts['aarch64-linux-gnu']['internal_class_size_align']!=layouts['arm64-apple-macos13.0']['internal_class_size_align']
 host=d/'host';check(['gcc','-std=c11','-Wall','-Wextra','-Werror','-O2',src/'driver.c',objs['x86_64-linux-gnu'],'-o',host])
 assert check([host],inp=payload)==expected
 results={}
 for link in ('static','dynamic'):
  exe=d/link
  check([gcc,'--sysroot='+str(root),'-std=c11','-Wall','-Wextra','-Werror','-O2',*(['-static'] if link=='static' else []),src/'driver.c',
         objs['aarch64-linux-gnu'],'-o',exe],ge)
  assert struct.unpack_from('<H',exe.read_bytes(),18)[0]==183
  output=check([qemu,*(['-L',root/'usr/aarch64-linux-gnu'] if link=='dynamic' else []),exe],inp=payload)
  assert output==expected
  results[link]={'cases':len(rows),'sha256':hashlib.sha256(output.encode()).hexdigest()}
 print(json.dumps({'static_layouts':layouts,'cases_per_configuration':len(rows),'expected_counts':dict(stats),
  'aarch64':results,'native_reference_match':True,'endian_pairs':12000,'input_sha256':hashlib.sha256(payload.encode()).hexdigest(),
  'mismatches':0,'apple_linked_or_executed':False,'sdk_used':False,'physical_device_tested':False},sort_keys=True,indent=2))
