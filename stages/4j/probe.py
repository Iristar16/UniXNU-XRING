"""Independent ordinary x86_64 Linux user-space coverage experiment."""
import argparse, json, os, pathlib, subprocess, tempfile
p=argparse.ArgumentParser()
p.add_argument('--clang-root',type=pathlib.Path,required=True)
p.add_argument('--tools-root',type=pathlib.Path,required=True)
p.add_argument('--runtime-root',type=pathlib.Path,required=True)
a=p.parse_args()
cl,t,rt=[q.resolve() for q in (a.clang_root,a.tools_root,a.runtime_root)]
env=dict(os.environ)
env['LD_LIBRARY_PATH']=':'.join(str(q/d) for q in (cl,t) for d in ('usr/lib/x86_64-linux-gnu','usr/lib/llvm-19/lib'))
clang=cl/'usr/bin/clang-19'; prof=t/'usr/bin/llvm-profdata-19'; cov=t/'usr/bin/llvm-cov-19'
source=pathlib.Path(__file__).with_name('branch.c').resolve()
archive=rt/'usr/lib/llvm-19/lib/clang/19/lib/linux/libclang_rt.profile-x86_64.a'
assert archive.is_file()
def run(*args, check=True, extra=None):
    return subprocess.run([str(x) for x in args],cwd=w,env=env| (extra or {}),capture_output=True,text=True,check=check)
with tempfile.TemporaryDirectory() as d:
    w=pathlib.Path(d)
    flags=['-Wall','-Wextra','-Werror','-fprofile-instr-generate','-fcoverage-mapping',source]
    fail=run(clang,*flags,'-o','before',check=False)
    assert fail.returncode and 'libclang_rt.profile' in fail.stderr and 'cannot find' in fail.stderr
    r=w/'resource'; (r/'lib/x86_64-pc-linux-gnu').mkdir(parents=True)
    (r/'include').symlink_to(cl/'usr/lib/llvm-19/lib/clang/19/include')
    (r/'lib/x86_64-pc-linux-gnu/libclang_rt.profile.a').symlink_to(archive)
    run(clang,'-resource-dir',r,*flags,'-o','branch')
    for name in ('a','b'):
        result=run('./branch',extra={'LLVM_PROFILE_FILE':name+'.profraw'})
        assert result.stdout=='63\n' and (w/(name+'.profraw')).stat().st_size>0
    run(prof,'merge','-sparse','a.profraw','b.profraw','-o','merged')
    x=json.loads(run(cov,'export','./branch','-instr-profile=merged').stdout)['data'][0]
    functions={f['name'].split(':')[-1]:{'count':f['count'],'branches':[b[4:6] for b in f['branches']]} for f in x['functions']}
    assert functions=={'main':{'count':2,'branches':[[14,2],[2,0]]},'evaluate':{'count':14,'branches':[[4,10],[2,8],[4,4]]}}
    assert (x['totals']['branches']['count'],x['totals']['branches']['covered'])==(10,9)
    (w/'bad.profraw').write_bytes(b'invalid')
    bad=run(prof,'merge','bad.profraw','-o','bad',check=False)
    assert bad.returncode and 'truncated profile data' in bad.stderr
    missing=run(prof,'merge','absent.profraw','-o','absent',check=False)
    assert missing.returncode
    print(json.dumps({'scope':'ordinary native x86_64 Linux user-space only','baseline_missing_runtime_rejected':True,'runtime_source':'Debian libclang-rt-19-dev','program_runs':2,'sum_each':63,'functions':functions,'totals':x['totals'],'corrupt_profile_rejected':True,'missing_profile_rejected':True,'target_kernel_built':False,'apple_target_executed':False,'physical_devices_tested':False},indent=2))
