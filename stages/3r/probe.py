"""Independent struct-based parser for an invented ordinary record format."""
import collections, hashlib, json, random, struct, subprocess, sys
rng=random.Random(319)
def pack(records, endian):
    enc='>' if endian==2 else '<'
    body=b''.join(struct.pack(enc+'III',ident,len(data),0)+data+b'\0'*((-len(data))%4) for ident,data in records)
    return b'SR01'+bytes([endian,0])+struct.pack(enc+'HI',len(records),12+len(body))+body
def oracle(raw):
    try:
        assert 12<=len(raw)<=4096 and raw[:4]==b'SR01'
        assert raw[4] in (1,2) and raw[5]==0
        end='>' if raw[4]==2 else '<'
        count,length=struct.unpack_from(end+'HI',raw,6)
        assert 0<=count<=64 and length==len(raw)
        tail=raw[12:];seen=set();canonical=bytearray()
        for _ in range(count):
            ident,n,res=struct.unpack_from(end+'III',tail)
            assert ident and ident not in seen and n<=128 and res==0
            seen.add(ident)
            padding=(-n)%4
            assert len(tail)>=12+n+padding and tail[12+n:12+n+padding]==b'\0'*padding
            canonical+=struct.pack('<II',ident,n)+tail[12:12+n]
            tail=tail[12+n+padding:]
        assert not tail
    except (AssertionError,struct.error):return "REJECT"
    h=14695981039346656037
    for x in canonical:h=((h^x)*1099511628211)&((1<<64)-1)
    return f"{h:016x}"
rows=[];categories=collections.Counter()
def add(kind,raw,wanted=None):
    result=oracle(raw)
    if wanted is not None:assert result==wanted,(kind,result,wanted)
    rows.append((raw,result));categories[kind]+=1
for rep in range(6000):
    count=rng.randrange(0,13)
    if rep%100==0:count=64
    ids=rng.sample(range(1,2**32),count)
    records=[(ident,rng.randbytes(rng.randrange(0,65))) for ident in ids]
    if len(pack(records,1))>4096:records=[(ident,data[:24]) for ident,data in records]
    little,big=pack(records,1),pack(records,2)
    result=oracle(little);assert result!="REJECT" and oracle(big)==result
    add("valid_little",little,result);add("valid_big",big,result)
    for raw in (little,big):
        end='>' if raw[4]==2 else '<'
        trunc=raw[:rng.randrange(len(raw))];add("truncated",trunc,"REJECT")
        corrupt=bytearray(raw);corrupt[0]^=1;add("magic",bytes(corrupt),"REJECT")
        corrupt=bytearray(raw);corrupt[4]=3;add("bad_endian",bytes(corrupt),"REJECT")
        corrupt=bytearray(raw);corrupt[5]=1;add("header_reserved",bytes(corrupt),"REJECT")
        corrupt=bytearray(raw);struct.pack_into(end+'I',corrupt,8,0xffffffff);add("length_overflow",bytes(corrupt),"REJECT")
        corrupt=bytearray(raw);struct.pack_into(end+'H',corrupt,6,65);add("count_overflow",bytes(corrupt),"REJECT")
        if len(raw)>12:
            corrupt=bytearray(raw);struct.pack_into(end+'I',corrupt,16,0xffffffff);add("record_length",bytes(corrupt),"REJECT")
            corrupt=bytearray(raw);struct.pack_into(end+'I',corrupt,12,0);add("zero_id",bytes(corrupt),"REJECT")
        corrupt=bytearray(raw);which=rng.randrange(len(raw));corrupt[which]^=1<<rng.randrange(8)
        add("random_bitflip",bytes(corrupt))
for endian in (1,2):
    add("duplicate_id",pack([(4,b'a'),(4,b'b')],endian),"REJECT")
    bad=bytearray(pack([(5,b'a')],endian));bad[-1]=1;add("bad_padding",bytes(bad),"REJECT")
    good=pack([(0xffffffff,bytes(range(128)))],endian);add("max_payload",good,oracle(good))
    add("payload_oversize",pack([(1,b'x'*129)],endian),"REJECT")
    add("trailing",pack([],endian)+b'\0',"REJECT")
    add("oversized_packet",pack([(k+1,b'x'*128) for k in range(64)],endian),"REJECT")
for _ in range(3000):
    add("random_bytes",rng.randbytes(rng.randrange(0,257)))
payload=''.join(raw.hex()+'\n' for raw,_ in rows)
p=subprocess.run([sys.argv[1]],input=payload,text=True,capture_output=True,check=True,timeout=75)
actual=p.stdout.splitlines();assert len(rows)==len(actual)
mismatch=sum(want!=got for (_,want),got in zip(rows,actual));assert mismatch==0,mismatch
accept=sum(x!="REJECT" for x in actual)
print(json.dumps({"seed":319,"cases":len(rows),"accepted":accept,"rejected":len(rows)-accept,
"mismatches":mismatch,"categories":dict(categories),"endian_pair_count":6000,
"input_sha256":hashlib.sha256(payload.encode()).hexdigest(),
"output_sha256":hashlib.sha256(p.stdout.encode()).hexdigest(),"device_tested":False,
"system_format":False},sort_keys=True,indent=2))
