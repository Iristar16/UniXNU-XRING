"""Inspect independent ordinary relocatable objects; no linker or execution."""
import json,pathlib,re,subprocess,sys,tempfile
cr=pathlib.Path(sys.argv[1]).resolve();tr=pathlib.Path(sys.argv[2]).resolve();src=pathlib.Path(sys.argv[3]).resolve()
cc=cr/'usr/bin/clang-19';reader=tr/'usr/bin/llvm-readobj-19'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":':'.join(str(r/p) for r in (cr,tr) for p in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))}
def run(args):return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=env,timeout=30)
def check(args):
 p=run(args);assert p.returncode==0,p.stderr[:800];return p.stdout
names={'public_value','public_pointer','public_add','local_value','local_address','external_pointer','bias','calc','bias_address'}
def inspect(obj,macho):
 text=check([reader,'--file-headers','--symbols','--relocations',obj])
 syms={}
 for block in re.findall(r'\n\s*Symbol \{(.*?)\n\s*\}',text,re.S):
  m=re.search(r'Name: (.+?) \(',block)
  if not m:continue
  raw=m.group(1);name=raw.removeprefix('_') if macho else raw
  if name not in names:continue
  undef='Type: Undef (' in block if macho else 'Section: Undefined (' in block
  ext=bool(re.search(r'^\s*Extern\s*$',block,re.M)) if macho else 'Binding: Global (' in block
  section=re.search(r'Section: (.*?) \(',block).group(1)
  syms[name]={"raw":raw,"external":ext,"undefined":undef,"section":section}
 relocs=[];section=None
 rel=text.split('Relocations [',1)[1].split('Symbols [',1)[0]
 for line in rel.splitlines():
  x=line.strip()
  if x.startswith('Section '):section=x.removeprefix('Section ').removesuffix(' {');continue
  if not x.startswith('0x'):continue
  p=x.split()
  if macho:
   relocs.append({'section':section,'offset':p[0],'kind':p[4],'symbol':p[6],'pcrel':bool(int(p[1])),'width_bytes':1<<int(p[2])})
  else:
   relocs.append({'section':section,'offset':p[0],'kind':p[1],'symbol':p[2],'addend':p[3]})
 return {'symbols':syms,'relocations':relocs,'bytes':obj.stat().st_size}
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);results={};objects={}
 for target in ('aarch64-linux-gnu','arm64-apple-macos13.0'):
  macho='apple' in target
  for mode in ('pic','nonpic'):
   key=target+'/'+mode;row={}
   for name in ('provider','consumer'):
    obj=d/(target+'-'+mode+'-'+name+'.o')
    check([cc,'-target',target,'-std=c11','-Wall','-Wextra','-Werror','-O1','-ffreestanding','-nostdinc',
       '-fPIC' if mode=='pic' else '-fno-pic','-c',src/(name+'.c'),'-o',obj])
    objects[(target,mode,name)]=obj
    row[name]=inspect(obj,macho)
   needed={n for n,v in row['consumer']['symbols'].items() if v['external'] and v['undefined']}
   providers={n for n,v in row['provider']['symbols'].items() if v['external'] and not v['undefined']}
   assert needed=={'public_add','public_pointer','public_value'} and needed<=providers
   assert not row['consumer']['symbols']['bias']['external'] and not row['provider']['symbols']['local_value']['external']
   assert needed-(providers-{'public_value'})=={'public_value'}  # abstract missing-provider control
   rel=row['consumer']['relocations'];kinds={r['kind'] for r in rel}
   if macho:
    assert {'ARM64_RELOC_BRANCH26','ARM64_RELOC_UNSIGNED','ARM64_RELOC_GOT_LOAD_PAGE21','ARM64_RELOC_PAGE21'}<=kinds
    assert any(r['kind']=='ARM64_RELOC_UNSIGNED' and r['width_bytes']==8 for r in rel)
   else:
    assert {'R_AARCH64_CALL26','R_AARCH64_ABS64','R_AARCH64_ADR_PREL_PG_HI21'}<=kinds
    assert ('R_AARCH64_ADR_GOT_PAGE' in kinds)==(mode=='pic')
   row['unresolved_names']=sorted(needed);row['provider_names']=sorted(providers)
   row['abstract_missing_provider_control']=['public_value'];results[key]=row
 a=results['arm64-apple-macos13.0/pic']['consumer']['relocations'];b=results['arm64-apple-macos13.0/nonpic']['consumer']['relocations'];assert a==b
 invalid=d/'truncated.o';invalid.write_bytes(b'\xcf\xfa\xed\xfe')
 negatives={'truncated_object':run([reader,'--file-headers',invalid]).returncode!=0,
  'elf_reader_rejects_macho':run(['readelf','-h',objects[('arm64-apple-macos13.0','pic','consumer')]]).returncode!=0}
 assert all(negatives.values())
 print(json.dumps({'compiler':check([cc,'--version']).splitlines()[0],'reader':check([reader,'--version']).splitlines()[0],
 'objects':results,'negative_controls':negatives,'apple_consumer_pic_modes_identical_relocations':True,
 'sdk_used':False,'linked':False,'executed':False,'physical_device_tested':False},indent=2,sort_keys=True))
