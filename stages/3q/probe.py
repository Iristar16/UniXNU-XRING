"""Independent list-based oracle and trace conservation checks."""
import collections, itertools, hashlib, json, random, subprocess, sys
rng=random.Random(318)
rows=[]; expected=[]; stats=collections.Counter(); max_high_while_low=0
cap=burst=run=0; backlog=[]; accepted=set(); delivered=set(); unique=0
def emit(op,a=0,b=0):
    global cap,burst,run,backlog,accepted,delivered,max_high_while_low,unique
    rows.append(f"{op} {a} {b}\n")
    if op=='R':
        if not 1<=a<=64 or not 1<=b<=64:
            ans="INVALID"
        else:
            assert not backlog and accepted==delivered
            cap,burst,run=a,b,0; backlog=[]; accepted=set(); delivered=set(); ans="OK"
    elif op in "HL":
        if len(backlog)>=cap: ans="FULL"
        else:
            assert a not in accepted
            accepted.add(a); backlog.append((op,a)); ans="A"
    elif op=='P':
        if not backlog: ans="EMPTY";run=0
        else:
            has_low=any(kind=='L' for kind,_ in backlog)
            has_high=any(kind=='H' for kind,_ in backlog)
            kind='L' if has_low and (not has_high or run>=burst) else 'H'
            i=next(i for i,x in enumerate(backlog) if x[0]==kind)
            k,n=backlog.pop(i);assert n in accepted and n not in delivered
            delivered.add(n);ans=f"{k} {n}"
            if k=='H' and has_low:
                run+=1;assert run<=burst
                max_high_while_low=max(max_high_while_low,run)
            else: run=0
    else: ans="INVALID"
    expected.append(ans)
    stats[ans.split()[0]]+=1
    if ans=="A": stats["accepted"]+=1
    if ans.startswith(("H ","L ")):stats["delivered"]+=1
    assert len(backlog)<=cap
def act(op):
    global unique
    if op in "HL":unique+=1;emit(op,unique)
    else:emit(op)
def drain():
    while backlog:emit('P')
    assert accepted==delivered
for capacity in (1,2,3):
    for fairness in (1,2,3):
        for seq in itertools.product("HLP",repeat=6):
            emit('R',capacity,fairness)
            for op in seq:act(op)
            drain()
for capacity,fairness in [(2,1),(5,2),(16,4),(64,8)]:
    emit('R',capacity,fairness)
    for _ in range(50000):act(rng.choices("HLP",weights=(4,3,6))[0])
    drain()
# Explicit strict-priority starvation comparator (model, not hardware).
# Under 100 high arrivals interleaved with service, a waiting low item
# is never serviced by strict priority. Bounded-burst actual model services it.
strict=collections.deque([('L',0)])
strict_delivered=[]
for i in range(100):
    strict.appendleft(('H',i+1))
    strict_delivered.append(strict.popleft())
strict_low_seen=any(kind=='L' for kind,_ in strict_delivered)
assert not strict_low_seen and list(strict)==[('L',0)]
emit('R',4,3);act('L')
low_id=unique;served_at=None
for i in range(100):
    act('H');emit('P')
    if expected[-1]==f"L {low_id}" and served_at is None: served_at=i+1
drain();assert served_at==4
emit('R',0,1);emit('R',65,1);emit('R',4,0);emit('X')
assert stats["accepted"]==stats["delivered"]
payload="".join(rows)
p=subprocess.run([sys.argv[1]],input=payload,text=True,capture_output=True,check=True,timeout=40)
actual=p.stdout.splitlines()
assert len(actual)==len(expected), (len(actual),len(expected))
n=sum(a!=b for a,b in zip(actual,expected));assert n==0,n
print(json.dumps({"seed":318,"operations":len(rows),"mismatches":n,"counts":dict(stats),
"max_consecutive_high_while_low_waits":max_high_while_low,
"strict_priority_counterexample":{"low_delivered_after_100_competing_services":strict_low_seen},
"bounded_burst_low_served_at":served_at,"device_tested":False,"concurrent_execution_tested":False,
"input_sha256":hashlib.sha256(payload.encode()).hexdigest(),
"output_sha256":hashlib.sha256(p.stdout.encode()).hexdigest()},sort_keys=True,indent=2))
