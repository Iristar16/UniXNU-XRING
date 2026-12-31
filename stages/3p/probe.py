"""Deterministic independent integer-oracle experiment. Host executable only."""
import collections, hashlib, json, random, subprocess, sys
MAX=(1<<64)-1; NS=10**9; RATE=4*10**9
rng=random.Random(317)
rows=[]
def add(op,a,b,c=0):
    if op=='f':
        ans=a*NS//b if 0<b<=RATE else MAX+1
    elif op=='c':
        ans=(a*b+NS-1)//NS if 0<b<=RATE else MAX+1
    elif 2<=c<=64 and max(a,b)<1<<c:
        mod=1<<c; ans=(b-a)%mod
        if ans>=mod//2: ans=MAX+1
    else: ans=MAX+1
    rows.append((op,a,b,c,str(ans) if ans<=MAX else "REJECT"))
rates=[0,1,3,7,1000,1000003,10**9,RATE,RATE+1,MAX]
for rate in rates:
    values={0,1,2,MAX-1,MAX,MAX//NS,MAX//NS+1}
    if 0<rate<=RATE:
        for base in [MAX*rate//NS,MAX*NS//rate,rate,NS]:
            values.update(x for x in range(max(0,base-2),min(MAX,base+2)+1))
    for x in sorted(values):
        add('f',x,rate); add('c',x,rate)
for _ in range(25000):
    a=rng.getrandbits(64); rate=rng.randrange(0,RATE+2)
    add('f',a,rate); add('c',a,rate)
for bits in range(2,9):
    for a in range(1<<bits):
        for b in range(1<<bits): add('d',a,b,bits)
for bits in (16,32,48,56,64):
    mod=1<<bits
    for a in (0,1,mod-2,mod-1):
        for delta in (0,1,mod//2-1,mod//2,mod//2+1,mod-1):
            add('d',a,(a+delta)%mod,bits)
    for _ in range(5000):
        a=rng.randrange(mod); d=rng.randrange(mod); add('d',a,(a+d)%mod,bits)
for bits in (0,1,2,32,65):
    add('d',MAX,1,bits)
payload="".join(f"{o} {a} {b} {c}\n" for o,a,b,c,_ in rows)
expected=[row[4] for row in rows]
proc=subprocess.run([sys.argv[1]],input=payload,text=True,capture_output=True,check=True,timeout=40)
actual=proc.stdout.splitlines()
assert len(actual)==len(expected)
mismatches=[i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
assert not mismatches, mismatches[:10]
stats=collections.defaultdict(collections.Counter)
for row,answer in zip(rows,actual):
    stats[row[0]]["cases"]+=1
    stats[row[0]]["rejected" if answer=="REJECT" else "accepted"]+=1
result={"seed":317,"cases":len(rows),"mismatches":len(mismatches),"stats":stats,
        "input_sha256":hashlib.sha256(payload.encode()).hexdigest(),
        "output_sha256":hashlib.sha256(proc.stdout.encode()).hexdigest(),
        "device_tested":False,"clock_rate_measured":False,"system_code":False}
print(json.dumps(result,indent=2,sort_keys=True))
