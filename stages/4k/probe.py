"""Ordinary cross-architecture Linux source-coverage comparison."""
import argparse,json,os,pathlib,subprocess,tempfile
p=argparse.ArgumentParser()
for name in ('clang','tools','cross','arm-runtime','host-runtime'):
    p.add_argument('--'+name+'-root',type=pathlib.Path,required=True)
p.add_argument('--source',type=pathlib.Path,required=True)
a=p.parse_args()
cl,t,g,arm,host=[getattr(a,k+'_root').resolve() for k in ('clang','tools','cross','arm_runtime','host_runtime')]
source=a.source.resolve()
env=dict(os.environ)
env['LD_LIBRARY_PATH']=':'.join(str(q/d) for q in (cl,t,g) for d in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))
clang=cl/'usr/bin/clang-19'; gcc=g/'usr/bin/aarch64-linux-gnu-gcc-14'; qemu=g/'usr/bin/qemu-aarch64'
prof=t/'usr/bin/llvm-profdata-19';cov=t/'usr/bin/llvm-cov-19';readobj=t/'usr/bin/llvm-readobj-19'
suffix='usr/lib/llvm-19/lib/clang/19/lib/linux'
ar=arm/suffix/'libclang_rt.profile-aarch64.a'; hr=host/suffix/'libclang_rt.profile-x86_64.a'
def run(*args,check=True,extra=None):
    return subprocess.run([str(x) for x in args],cwd=w,env=env|(extra or {}),capture_output=True,text=True,check=check)
def coverage(exe,profiles,n):
    run(prof,'merge','-sparse',*profiles,'-o','merged')
    d=json.loads(run(cov,'export',exe,'-instr-profile=merged').stdout)['data'][0]
    counts={f['name'].split(':')[-1]:{'count':f['count'],'branches':[b[4:6] for b in f['branches']]} for f in d['functions']}
    assert counts=={'main':{'count':n,'branches':[[7*n,n],[n,0]]},'evaluate':{'count':7*n,'branches':[[2*n,5*n],[n,4*n],[2*n,2*n]]}}
    assert (d['totals']['branches']['count'],d['totals']['branches']['covered'])==(10,9)
    return {'runs':n,'functions':counts,'totals':d['totals']}
with tempfile.TemporaryDirectory() as d:
    w=pathlib.Path(d)
    metadata=run(readobj,'--file-headers',ar).stdout
    assert metadata.count('Machine: EM_AARCH64 (0xB7)')==19 and metadata.count('Format: elf64-littleaarch64')==19
    flags=['-Wall','-Wextra','-Werror','-fprofile-instr-generate','-fcoverage-mapping']
    run(clang,'-target','aarch64-linux-gnu','--sysroot='+str(g),'-isystem',g/'usr/aarch64-linux-gnu/include',*flags,'-c',source,'-o','arm.o')
    link=[gcc,'--sysroot='+str(g),'arm.o','-Wl,-u,__llvm_profile_runtime']
    bad=run(*link,hr,'-o','wrong',check=False)
    assert bad.returncode and 'file in wrong format' in bad.stderr
    run(*link,ar,'-o','arm-dynamic')
    run(*link,ar,'-static','-o','arm-static')
    r=w/'resource';(r/'lib/x86_64-pc-linux-gnu').mkdir(parents=True)
    (r/'include').symlink_to(cl/'usr/lib/llvm-19/lib/clang/19/include')
    (r/'lib/x86_64-pc-linux-gnu/libclang_rt.profile.a').symlink_to(hr)
    run(clang,'-resource-dir',r,*flags,source,'-o','host')
    runs=[('arm1',[qemu,'-L',g/'usr/aarch64-linux-gnu','./arm-dynamic']),('arm2',[qemu,'-L',g/'usr/aarch64-linux-gnu','./arm-dynamic']),('arm3',[qemu,'./arm-static']),('host1',['./host']),('host2',['./host'])]
    for name,cmd in runs:
        filename=name+'.profraw'
        assert run(*cmd,extra={'LLVM_PROFILE_FILE':filename}).stdout=='63\n'
        assert (w/filename).stat().st_size>0
    result={'scope':'ordinary x86_64 Linux and emulated AArch64 Linux user-space only','archive_elf_aarch64_members':19,'wrong_architecture_archive_rejected':True,'sum_each':63,
        'arm_dynamic':coverage('./arm-dynamic',['arm1.profraw','arm2.profraw'],2),
        'arm_static':coverage('./arm-static',['arm3.profraw'],1),
        'native_host':coverage('./host',['host1.profraw','host2.profraw'],2),
        'cross_architecture':coverage('./arm-dynamic',[name+'.profraw' for name,_ in runs],5),
        'target_kernel_built':False,'apple_target_executed':False,'physical_devices_tested':False}
    assert result['arm_dynamic']==result['native_host']
    print(json.dumps(result,indent=2))
