"""End-to-end experiment reusing three pinned, standalone host C programs."""
import collections, hashlib, json, pathlib, random, struct, subprocess, sys, tempfile
MAX=(1<<64)-1; NS=10**9; rng=random.Random(320)
paths=[pathlib.Path(p).resolve() for p in sys.argv[1:4]]
hashes=["9eeca6218632732d95d8054e68d2139d657b8ce6",
        "6f45e9cfdd9a4226a1b0dbf2dbcdcac756ae2b3d",
        "2a5ad337a9c0b74b1599afc78e39213e0b3f7912"]
for p,sha in zip(paths,hashes):
    data=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sha,p.name
def invoke(exe,lines):
    inp='\n'.join(lines)+'\n'
    result=subprocess.run([str(exe)],input=inp,text=True,capture_output=True,check=True,timeout=60)
    return result.stdout.splitlines()
def pack(records,order):
    e='>' if order==2 else '<'
    body=b''.join(struct.pack(e+'III',i,len(v),0)+v+b'\0'*((-len(v))%4) for i,v in records)
    return b'SR01'+bytes([order,0])+struct.pack(e+'HI',len(records),12+len(body))+body
def digest(records):
    canonical=b''.join(struct.pack('<II',ident,len(v))+v for ident,v in records)
    h=14695981039346656037
    for x in canonical:h=((h^x)*1099511628211)&MAX
    return f"{h:016x}"
def experiment(exes):
    events=[];ticks=[]; byid={}; counters=collections.Counter()
    for scenario in range(96):
        batch=[]
        rate=[1,3,1000003,1000000000,4000000000,0,4000000001][scenario%7]
        for j in range(256):
            i=scenario*256+j+1;q=rng.getrandbits(64) if j%11==0 else rng.randrange(0,10**8)
            priority='H' if rng.randrange(5)<3 else 'L'
            item=(i,q,rate,priority,rng.randrange(3)==0)
            batch.append(item);ticks.append(f"f {q} {rate} 0"); byid[i]=item
        events.append(batch)
    converted=invoke(exes[0],ticks);assert len(converted)==len(ticks)
    time_by_id={}
    for i,v in enumerate(converted,1):
        _,q,r,_,_=byid[i];oracle=q*NS//r if 0<r<=4*10**9 else MAX+1
        expected=str(oracle) if oracle<=MAX else "REJECT"
        assert v==expected
        if v=="REJECT":counters["clock_rejected"]+=1
        else:time_by_id[i]=int(v);counters["clock_valid"]+=1
    commands=[];expected=[];waiting=[];accepted=set();rejected=set();delivered=[]
    cap=burst=run=0
    def emit(op,i=0):
        nonlocal run
        commands.append(f"{op} {i} 0")
        if op in "HL":
            if len(waiting)>=cap:expected.append("FULL");rejected.add(i)
            else:waiting.append((op,i));accepted.add(i);expected.append("A")
        elif op=='P':
            if not waiting:expected.append("EMPTY");run=0;return
            low=any(k=='L' for k,_ in waiting);high=any(k=='H' for k,_ in waiting)
            kind='L' if low and (not high or run>=burst) else 'H'
            idx=next(k for k,x in enumerate(waiting) if x[0]==kind)
            k,id=waiting.pop(idx);delivered.append(id);expected.append(f"{k} {id}")
            run=run+1 if k=='H' and low else 0
    for scenario,batch in enumerate(events):
        cap=[1,4,16,64][scenario%4];burst=[1,3,8][scenario%3];run=0
        assert not waiting
        commands.append(f"R {cap} {burst}");expected.append("OK")
        for i,q,r,priority,service in batch:
            if i not in time_by_id:continue
            emit(priority,i)
            if service:emit("P")
        while waiting:emit("P")
    actual=invoke(exes[1],commands)
    assert actual==expected
    actual_delivered=[int(x.split()[1]) for x in actual if x.startswith(("H ","L "))]
    assert actual_delivered==delivered and len(set(delivered))==len(delivered)
    assert set(delivered)==accepted and not (accepted&rejected)
    assert accepted|rejected==set(time_by_id)
    counters["queue_operations"]=len(actual);counters["queue_accepted"]=len(accepted);counters["queue_backpressure"]=len(rejected)
    counters["delivered"]=len(delivered)
    packets=[];want=[];cases=collections.Counter()
    def add(name,raw,expected):
        packets.append(raw.hex());want.append(expected);cases[name]+=1
    for j in range(0,len(actual_delivered),31):
        ids=actual_delivered[j:j+31]
        records=[(i,struct.pack('<QB',time_by_id[i],int(byid[i][3]=='H'))) for i in ids]
        for order in [1,2]:
            raw=pack(records,order);add("end_to_end_valid",raw,digest(records))
            add("truncation",raw[:-1],"REJECT")
            dup=records+[records[0]];add("duplicate",pack(dup,order),"REJECT")
            # Valid content mutation must change independently computed content digest.
            corrupt=list(records);ident,payload=corrupt[0];corrupt[0]=(ident,bytes([payload[0]^1])+payload[1:])
            mutated=pack(corrupt,order);assert hashlib.sha256(raw).digest()!=hashlib.sha256(mutated).digest()
            assert digest(corrupt)!=digest(records);add("valid_mutation",mutated,digest(corrupt))
    results=invoke(exes[2],packets);assert results==want
    counters["record_cases"]=len(packets);counters["record_rejected"]=sum(x=="REJECT" for x in results)
    counters["record_accepted"]=len(results)-counters["record_rejected"]
    assert counters["clock_rejected"]+counters["queue_backpressure"]+counters["delivered"]==len(ticks)
    return {"seed":320,"scenarios":len(events),"input_events":len(ticks),"counts":dict(counters),
            "record_cases":dict(cases),"mismatches":0,"delivery_order_sha256":hashlib.sha256(
                ','.join(map(str,actual_delivered)).encode()).hexdigest(),
            "record_output_sha256":hashlib.sha256('\n'.join(results).encode()).hexdigest(),
            "source_blobs":dict(zip(["tick_math.c","event_queue.c","record.c"],hashes)),
            "device_tested":False,"actual_hardware_format":False}
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td); results=[]; initial=rng.getstate()
    for variant,flags in [("optimized",["-O2"]),("ubsan",["-O0","-fsanitize=undefined","-fno-sanitize-recover=all"])]:
        rng.setstate(initial);exes=[]
        for i,p in enumerate(paths):
            exe=root/f"{variant}-{i}";subprocess.run(["gcc","-std=c11","-Wall","-Wextra","-Werror",*flags,str(p),"-o",str(exe)],check=True)
            exes.append(exe)
        results.append(experiment(exes))
    assert results[0]==results[1]
print(json.dumps(results[0],sort_keys=True,indent=2))
