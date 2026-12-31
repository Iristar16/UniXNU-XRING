"""Static generic compiler layout experiments; no SDK, link or target execution."""
import json,pathlib,re,struct,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]).resolve();source=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/clang-19'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')+':'+str(root/'usr/lib/llvm-19/lib')}
fields="char short int long long_long pointer float double long_double long_double_align long_double_mantissa long_double_max_exp int128 int128_align enum sample_size sample_align sample_value_offset sample_id_offset sample_ptr_offset small_size small_align small_count_offset small_tail_offset bitfield_size bitfield_align biggest_align".split()
def run(args):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=env,timeout=30)
def check(args):
 p=run(args);assert p.returncode==0,p.stderr[:1000];return p.stdout
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);out={}
 for target in ('x86_64-linux-gnu','aarch64-linux-gnu','arm64-apple-macos13.0'):
  common=[cc,'-target',target,'-std=c11','-Wall','-Wextra','-Werror','-ffreestanding','-nostdinc','-fno-stack-protector']
  ir=check([*common,'-S','-emit-llvm',source,'-o','-'])
  line=next(l for l in ir.splitlines() if '@layout =' in l)
  values=list(map(int,re.findall(r'i32 (\d+)',line)));assert len(values)==len(fields)
  obj=d/(target+'.o');check([*common,'-c',source,'-o',obj]);b=obj.read_bytes()
  if b[:4]==b'\x7fELF':
   kind,machine=struct.unpack_from('<HH',b,16);assert kind==1
   fmt={'format':'ELF','machine':machine,'type':kind}
  else:
   magic,cpu,subtype,kind=struct.unpack_from('<IIII',b,0)
   assert magic==0xfeedfacf and cpu==0x0100000c and kind==1
   fmt={'format':'Mach-O','cpu_type':cpu,'type':kind}
  # Explicit independent rejection: 32-bit pointer and both long-double sizes.
  def assertion(code):
   p=d/'assert.c';p.write_text(code)
   return run([*common,'-c',p,'-o',d/'assert.o']).returncode==0
  ptr32=assertion('_Static_assert(sizeof(void*)==4, "wrong pointer width");')
  ld8=assertion('_Static_assert(sizeof(long double)==8, "expected eight");')
  ld16=assertion('_Static_assert(sizeof(long double)==16, "expected sixteen");')
  assert not ptr32 and ld8!=ld16
  out[target]={"data_layout":next(l.split('"')[1] for l in ir.splitlines() if l.startswith('target datalayout')),
    "layout":dict(zip(fields,values)),"object":fmt,"object_bytes":len(b),"assertions":{"pointer32":ptr32,"long_double8":ld8,"long_double16":ld16}}
 assert out['x86_64-linux-gnu']['object']['machine']==62
 assert out['aarch64-linux-gnu']['object']['machine']==183
 print(json.dumps({"compiler":check([cc,'--version']).splitlines()[0],"target_results":out,"sdk_used":False,"target_linked":False,"target_executed":False,"physical_device_tested":False},sort_keys=True,indent=2))
