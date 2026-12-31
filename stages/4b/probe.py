"""Actual independent ordinary Linux linkage and user-mode execution controls."""
import hashlib,json,pathlib,random,struct,subprocess,sys,tempfile
cl=pathlib.Path(sys.argv[1]).resolve();root=pathlib.Path(sys.argv[2]).resolve()
prior=pathlib.Path(sys.argv[3]).resolve();driver=pathlib.Path(sys.argv[4]).resolve()
pins=json.loads("[{\"name\":\"provider.c\",\"sha\":\"dcff9f65937c6d51016b6328b8d88445144b85eb\"},{\"name\":\"consumer.c\",\"sha\":\"217abd70eee2ee3300071eae29e9ed4915df5efd\"}]")
for pin in pins:
 raw=(prior/pin['name']).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin['sha']
clang=cl/'usr/bin/clang-19';gcc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64'
clenv={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(cl/'usr/lib/x86_64-linux-gnu')+':'+str(cl/'usr/lib/llvm-19/lib')}
gcenv={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def run(args,environment=None,inp=None):
 return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=environment,input=inp,timeout=60)
def check(args,environment=None,inp=None):
 p=run(args,environment,inp);assert p.returncode==0,p.stderr[:1000];return p.stdout
rng=random.Random(401)
M=(1<<32)-1
cases=[(0,0,0,0),(1,7,11,3),(M,M,M,M),(M,0,M,1)]
cases.extend(tuple(rng.getrandbits(32) for _ in range(4)) for i in range(20000))
payload=''.join(' '.join(map(str,x))+'\n' for x in cases)
expected=''.join(f'{(x+p+l)&M} {(x+3*p+l+b)&M} {p} {p} {p}\n' for x,p,l,b in cases)
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);combined={}
 host=d/'host';check(['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror',prior/'provider.c',prior/'consumer.c',driver,'-o',host])
 assert check([host],inp=payload)==expected
 mac=d/'provider_macho.o';check([clang,'-target','arm64-apple-macos13.0','-ffreestanding','-nostdinc','-O1','-c',prior/'provider.c','-o',mac],clenv)
 assert struct.unpack_from('<II',mac.read_bytes(),0)==(0xfeedfacf,0x0100000c)
 for mode in ('pic','nonpic'):
  objs=[]
  for name in ('provider','consumer'):
   obj=d/(mode+'-'+name+'.o')
   check([clang,'-target','aarch64-linux-gnu','-std=c11','-Wall','-Wextra','-Werror','-O1','-ffreestanding','-nostdinc',
          '-fPIC' if mode=='pic' else '-fno-pic','-c',prior/(name+'.c'),'-o',obj],clenv)
   raw=obj.read_bytes();assert raw[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',raw,16)==(1,183)
   objs.append(obj)
  for link in ('static','dynamic'):
   exe=d/(mode+'-'+link)
   flags=['-static'] if link=='static' else (['-pie'] if mode=='pic' else ['-no-pie'])
   cmd=[gcc,'--sysroot='+str(root),'-std=c11','-O2','-Wall','-Wextra','-Werror',*flags,driver,*objs,'-o',exe]
   check(cmd,gcenv)
   raw=exe.read_bytes();kind,machine=struct.unpack_from('<HH',raw,16);assert machine==183 and kind in (2,3)
   interpreter='INTERP' in check(['readelf','-l',exe]);assert interpreter==(link=='dynamic')
   qargs=[qemu,*(['-L',root/'usr/aarch64-linux-gnu'] if link=='dynamic' else []),exe]
   actual=check(qargs,inp=payload);assert actual==expected
   combined[mode+'/'+link]={'cases':len(cases),'machine':machine,'elf_type':kind,'interpreter':interpreter,
      'output_sha256':hashlib.sha256(actual.encode()).hexdigest()}
  if mode=='pic':
   negatives={}
   for label,objlist,pattern in [('missing_provider',[objs[1]],'undefined reference'),
      ('duplicate_provider',[objs[0],objs[0],objs[1]],'multiple definition'),
      ('wrong_object_format',[mac,objs[1]],'file format not recognized')]:
    dest=d/(label+'-bad')
    p=run([gcc,'--sysroot='+str(root),'-static',driver,*objlist,'-o',dest],gcenv)
    assert p.returncode!=0 and not dest.exists(),label
    assert pattern in p.stderr,(label,p.stderr[:1000])
    negatives[label]={'exit_nonzero':True,'expected_diagnostic':pattern}
 print(json.dumps({'source_blobs':pins,'cases_per_build':len(cases),'variants':combined,'native_expected_sha256':hashlib.sha256(expected.encode()).hexdigest(),
 'input_sha256':hashlib.sha256(payload.encode()).hexdigest(),'negative_links':negatives,'apple_linked_or_executed':False,
 'physical_device_tested':False,'target_os_tested':False},indent=2,sort_keys=True))
