"""Ordinary emulated Linux capability selection; never force unavailable features."""
import json,pathlib,resource,struct,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]).resolve();src=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14';qemu=root/'usr/bin/qemu-aarch64';objdump=root/'usr/bin/aarch64-linux-gnu-objdump'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def no_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(args,environment=None):
 return subprocess.run([str(x) for x in args],text=True,capture_output=True,env=environment,timeout=45,preexec_fn=no_core)
def check(args,environment=None):
 p=run(args,environment);assert p.returncode==0,p.stderr[:800];return p.stdout
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td);objects={}
 common=[cc,'--sysroot='+str(root),'-std=c11','-Wall','-Wextra','-Werror','-O2','-mno-outline-atomics']
 for name,march in [('baseline','armv8-a'),('optional','armv8.1-a+lse'),('select','armv8-a')]:
  obj=d/(name+'.o');check([*common,'-march='+march,'-c',src/(name+'.c'),'-o',obj],env);objects[name]=obj
 base=check([objdump,'-d',objects['baseline']],env)
 opt=check([objdump,'-d',objects['optional']],env)
 assert 'ldaxr' in base and 'stlxr' in base and 'ldaddal' not in base
 assert 'ldaddal' in opt
 n=(1<<64)-4;sumv=0;mask=(1<<64)-1
 for i in range(1,10001):sumv=(sumv+n)&mask;n=(n+i)&mask
 expected=f'{sumv:016x} {n:016x}'
 results=[]
 for variant in ('static','dynamic'):
  exe=d/variant;check([*common,'-march=armv8-a',*(['-static'] if variant=='static' else []),*objects.values(),'-o',exe],env)
  assert struct.unpack_from('<H',exe.read_bytes(),18)[0]==183
  for cpu,cap in [('cortex-a53',0),('max',1)]:
   args=[qemu,'-cpu',cpu,*(['-L',root/'usr/aarch64-linux-gnu'] if variant=='dynamic' else []),exe]
   for mode in ('auto','baseline','optional','unknown'):
    p=run([*args,mode]);out=p.stdout.strip()
    if mode=='unknown':assert p.returncode==2
    elif mode=='optional' and not cap:assert p.returncode==3 and out=='UNSUPPORTED'
    else:
     want=('optional' if cap and mode!='baseline' else 'baseline')+f' {cap} '+expected
     assert p.returncode==0 and out==want,(cpu,mode,p.returncode,out,want)
    results.append({'variant':variant,'emulator_model':cpu,'mode':mode,'returncode':p.returncode,'output':out})
 print(json.dumps({'baseline_instructions':['ldaxr','stlxr'],'optional_instructions':['ldaddal'],
 'cases':results,'successful_runs':sum(x['returncode']==0 for x in results),'guarded_rejections':sum(x['returncode']==3 for x in results),
 'invalid_mode_rejections':sum(x['returncode']==2 for x in results),'emulated_only':True,'physical_device_tested':False},indent=2,sort_keys=True))
