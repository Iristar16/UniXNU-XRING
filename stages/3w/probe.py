"""Generic compiler and user-mode emulator observations, not physical ARM proof."""
import json, pathlib, re, resource, struct, subprocess, sys, tempfile
root=pathlib.Path(sys.argv[1]).resolve();source=pathlib.Path(sys.argv[2]).resolve()
cc=root/'usr/bin/aarch64-linux-gnu-gcc-14'; qemu=root/'usr/bin/qemu-aarch64'
objdump=root/'usr/bin/aarch64-linux-gnu-objdump'
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":str(root/'usr/lib/x86_64-linux-gnu')}
def no_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(args,environment=None):
    return subprocess.run([str(x) for x in args],text=True,capture_output=True,timeout=45,env=environment,preexec_fn=no_core)
def check(args,environment=None):
    p=run(args,environment);assert p.returncode==0,p.stderr[:800];return p.stdout
funcs=['relax_load','acq_load','relax_store','rel_store','relax_add','ar_add','seq_exchange','ar_cas']
def disasm(tool,obj,environment=None):
    text=check([tool,'-d',obj],environment);out={}
    for name in funcs:
        m=re.search(r'^[0-9a-f]+ <'+name+r'>:\n(.*?)(?=\n\s*\n|\Z)',text,re.M|re.S)
        assert m,name
        lines=[]
        for line in m.group(1).splitlines():
            if ':' in line:
                rest=line.split(':',1)[1].strip()
                fields=re.split(r'\s+',rest)
                # Skip machine words/bytes, then retain opcode (and lock prefix).
                while fields and re.fullmatch(r'[0-9a-f]{2}|[0-9a-f]{8}',fields[0]):fields.pop(0)
                if fields:lines.append(' '.join(fields[:2]) if fields[0]=='lock' else fields[0])
        assert lines,name;out[name]=lines
    return out
with tempfile.TemporaryDirectory() as td:
    d=pathlib.Path(td);out={};expected=f"{(1<<64)-3} {(1<<64)-3} 2 1 0 11 11 17 19"
    for name,compiler,flags,dis in [
        ("host","gcc",[],"objdump"),
        ("armv8a",cc,["--sysroot="+str(root),"-march=armv8-a","-mno-outline-atomics"],objdump),
        ("armv81_lse",cc,["--sysroot="+str(root),"-march=armv8.1-a+lse","-mno-outline-atomics"],objdump)]:
        ex=d/name;obj=d/(name+'.o');ee=None if name=='host' else env
        common=['-std=c11','-Wall','-Wextra','-Werror','-O2',*flags,source]
        check([compiler,*common,'-c','-o',obj],ee)
        check([compiler,*common,*(['-static'] if name!='host' else []),'-o',ex],ee)
        data=ex.read_bytes();assert data[:6]==b'\x7fELF\x02\x01';machine=struct.unpack_from('<H',data,18)[0]
        assert machine==(62 if name=='host' else 183)
        op=disasm(dis,obj,ee)
        if name=='host':
            result=check([ex]).strip();assert result==expected
            executions={"native":{"pass":True,"output":result}}
        else:
            result=check([qemu,'-cpu','max',ex]).strip();assert result==expected
            low=run([qemu,'-cpu','cortex-a53',ex])
            executions={"generic_max":{"pass":True,"output":result},"generic_baseline_model":{"returncode":low.returncode,
              "pass":low.returncode==0 and low.stdout.strip()==expected}}
            if name=='armv8a':assert executions["generic_baseline_model"]["pass"]
            else:assert low.returncode==-4 or low.returncode==132
            assert 'ldr' in op['relax_load'] and 'ldar' in op['acq_load']
            assert 'str' in op['relax_store'] and 'stlr' in op['rel_store']
            if name=='armv8a':
                assert 'ldxr' in op['relax_add'] and 'stxr' in op['relax_add']
                assert 'ldaxr' in op['ar_add'] and 'stlxr' in op['ar_add']
            else:
                assert 'ldadd' in op['relax_add'] and 'ldaddal' in op['ar_add']
                assert 'swpal' in op['seq_exchange'] and 'casal' in op['ar_cas']
        out[name]={"machine":machine,"opcodes":op,"executions":executions}
print(json.dumps({"variants":out,"independent_expected":expected,"physical_device_tested":False,
"memory_model_proof":False},indent=2,sort_keys=True))
