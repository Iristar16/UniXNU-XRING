"""Static comparison of ordinary function calls under three compiler targets."""
import json,pathlib,re,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]).resolve();source=pathlib.Path(sys.argv[2]).resolve();cc=root/'usr/bin/clang-19'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')+':'+str(root/'usr/lib/llvm-19/lib')}
targets=['x86_64-linux-gnu','aarch64-linux-gnu','arm64-apple-macos13.0']
def run(args):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=env,timeout=30)
def check(args):
 p=run(args);assert p.returncode==0,p.stderr[:800];return p.stdout
def block(text,name):
 pattern=r'^_?'+name+r':[^\n]*\n(.*?)(?=^\s*\S*End function|\Z)'
 m=re.search(pattern,text,re.M|re.S)
 assert m,name
 return m.group(1).split(' -- End function')[0]
def lines(text,predicate):
 return [' '.join(line.strip().split()) for line in text.splitlines() if predicate(line)]
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);results={}
 for target in targets:
  common=[cc,'-target',target,'-ffreestanding','-nostdinc','-std=c11','-Wall','-Wextra','-Werror','-O1','-fno-optimize-sibling-calls']
  ir=check([*common,'-S','-emit-llvm',source,'-o','-'])
  asm=check([*common,'-S',source,'-o','-'])
  val=next(x for x in ir.splitlines() if x.startswith('@va_layout ='))
  va=list(map(int,re.findall(r'i32 (\d+)',val)));assert len(va)==2
  signatures={}
  for name in ['call_narrow','call_variadic','call_triple','call_wide','call_spill','read_variadic']:
   signatures[name]=next(x for x in ir.splitlines() if x.startswith('define ') and ('@'+name+'(') in x).split(' local_unnamed_addr')[0]
  var=block(asm,'call_variadic');spill=block(asm,'call_spill')
  checks={}
  var_lines=lines(var,lambda l:bool(re.search(r'\b(?:str|movb|bl|callq)\b',l)))
  spill_lines=lines(spill,lambda l:bool(re.search(r'\b(?:strb|movl|bl|callq)\b',l)))
  assert ('signext' in signatures['call_narrow'])==(target!='aarch64-linux-gnu')
  assert ('zeroext' in signatures['call_narrow'])==(target!='aarch64-linux-gnu')
  assert ('sret' in signatures['call_wide'])
  assert ('byval' in signatures['call_wide'])==(target=='x86_64-linux-gnu')
  if target=='x86_64-linux-gnu':
   assert re.search(r'movb\s+\$1, %al',var) and '<2 x float>' in signatures['call_triple']
  else:
   assert '[3 x float]' in signatures['call_triple']
   assert bool(re.search(r'str\s+d0, \[sp, #8\]',var))==('apple' in target)
   assert bool(re.search(r'str\s+x1, \[sp\]',var))==('apple' in target)
   assert re.search(r'strb\s+w\d+, \[sp, #'+('1' if 'apple' in target else '8')+r'\]',spill)
  for size in (8,24,32):
   p=d/'assert.c';p.write_text(f'_Static_assert(sizeof(__builtin_va_list)=={size}, "test layout");')
   ok=run([*common,'-c',p,'-o',d/'assert.o']).returncode==0
   assert ok==(size==va[0]);checks[str(size)]=ok
  results[target]={'va_list_size':va[0],'va_list_alignment':va[1],'signatures':signatures,
    'variadic_caller_instructions':var_lines,'spill_caller_instructions':spill_lines,'size_assertions':checks}
 assert [results[t]['va_list_size'] for t in targets]==[24,32,8]
 print(json.dumps({'compiler':check([cc,'--version']).splitlines()[0],'targets':results,
   'sdk_used':False,'target_linked':False,'target_executed':False,'physical_device_tested':False},sort_keys=True,indent=2))
