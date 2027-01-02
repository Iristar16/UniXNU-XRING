"""Replay pinned window selection and both XNU range filters on synthetic maps only."""
import ctypes as ct
import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path

M, G = 1 << 20, 1 << 30
BLOCK = 32*M
IMAGE = 128*M
U = ct.c_uint64
PTR = ct.POINTER(U)
O_BLOB = '5e5c1cb77991ade82f84fa32271a3ccac7e6a631'
COMMON = 'e1e907c56786ae945e314daee7e87394ef54d481'
DRIVER = '7cee41fb439d14a3fcd8bfacfd1725aab8d0d812'
EXCLUDE = 'window-memory-excluded-ranges.patch'
EX_BLOB = '9c62e90d503f183e67b7613509344add97c3445a'
XRING = '7f84c746914b64aabf86a6bbfb566e23e1be1d3a'

# Use the 4O host ABI and replace only the device-tree mock. No firmware pointers.
SHIM = r"""
static const uint64_t *holes;
static unsigned hole_bytes;
static int lookup(DTEntry entry, const char *name, const void **p, unsigned *n) {
    if (entry == 1 && !strcmp(name, "darwinboot-memory-excluded")) {
        *p = holes; *n = hole_bytes;
        return kSuccess;
    }
    return SecureDTGetProperty(entry, name, p, n);
}
#define SecureDTGetProperty lookup
#define SECURITY_READ_ONLY_LATE(decl) decl
typedef struct { uint64_t topOfKernelData; } boot_args;
static uint64_t avail_start, mem_size;
static int failed;
#define panic(...) do { failed=1; return; } while(0)
#include "types.inc"
static arm_vm_excluded_range_t arena[64];
#define phystokv(pa) ((void *)arena)
#include "inside.inc"
#include "consumer.inc"

#define MAP d, n*sizeof(*d), sizeof(*d)
#define BLOCK (32*M)
static EFI_MEMORY_DESCRIPTOR d[128];
static unsigned n;
uint64_t setup(uint64_t *pairs, unsigned count, uint64_t *out) {
    if (!count || count>128) return 0;
    n=count;
    memset(d,0,sizeof(d));
    for (unsigned i=0;i<n;i++) {
        d[i].Type=EfiConventionalMemory;
        d[i].PhysicalStart=pairs[2*i];
        d[i].NumberOfPages=pairs[2*i+1]/EFI_PAGE_SIZE;
    }
    return DarwinDynamicHighWindowSize(MAP,BLOCK,256*M,16384*M,4096*M,out,out+1,out+2);
}
int valid(uint64_t size) { return DarwinWindowSizeValid(size); }

uint64_t choose(uint64_t size, uint64_t offset, uint64_t floor, uint64_t image, uint64_t *out) {
    uint64_t head=(image + DARWIN_WINDOW_RESERVE(size) + 16383) & ~16383ULL;
    out[1]=head;
    return DarwinWindowStart(MAP,BLOCK,offset,head,size,floor,MAX_UINT64,0,out);
}

// out[0..8] are counters and bounds. Two arrays of up to 64 half-open ranges follow.
int score(uint64_t *a, uint64_t *out, uint64_t *reserved, unsigned nr) {
    uint64_t ht[128]={0}, rt[128]={0};
    uint64_t base=a[0], size=a[1], head=a[2], slots=a[3];
    if (!slots || slots>64 || !base || !valid(size) || head>size ||
        DarwinRunEnd(MAP,TRUE,base,base+head)!=base+head) return 1;
    DarwinWindowExclusions(MAP,base,size,(UINT8 *)ht,slots,out);
    if (a[9]) {
        DarwinOutsideRangesEx(MAP,base,size,4096,4096,TRUE,NULL,0,(UINT8 *)rt,slots,out+1);
    } else {
        DarwinOutsideRanges(MAP,base,size,65536,M,(UINT8 *)rt,slots,out+1);
    }
    holes=ht; runs=rt; kept=reserved;
    hole_bytes=run_bytes=16*slots; kept_bytes=16*nr;
    PAGE_MASK=a[4]-1; ARM_TT_TWIG_OFFMASK=a[5]-1;
    gPhysBase=base; mem_size=size; gDramBase=a[6]; gDramSize=a[7]; enabled=1;
    boot_args args={.topOfKernelData=base+a[8]};
    avail_start=args.topOfKernelData;
    failed=0;
    arm_vm_excluded_size=arm_vm_excluded_table_pa=arm_vm_excluded_count=0;
    arm_vm_excluded_table=NULL;
    arm_vm_outside_base=arm_vm_outside_end=arm_vm_outside_count=0;
    arm_vm_excluded_init(&args);
    if (failed) return 2;
    arm_vm_outside_init();
    out[2]=arm_vm_excluded_size;
    out[3]=arm_vm_excluded_count; out[4]=arm_vm_outside_count;
    out[5]=arm_vm_outside_base; out[6]=arm_vm_outside_end;
    out[7]=DarwinWindowUsable(MAP,base,size);
    out[8]=arm_vm_excluded_table_pa;
    for (unsigned i=0;i<arm_vm_excluded_count;i++) {
        out[9+2*i]=arm_vm_excluded_table[i].base;
        out[10+2*i]=arm_vm_excluded_table[i].end;
    }
    for (unsigned i=0;i<arm_vm_outside_count;i++) {
        out[137+2*i]=arm_vm_outside_table[i].base;
        out[138+2*i]=arm_vm_outside_table[i].end;
    }
    return 0;
}

unsigned listed(uint64_t base, uint64_t size, unsigned cap, uint64_t *out) {
    if (!cap || cap>64) return 0;
    return DarwinOutsideRanges(MAP,base,size,65536,M,(UINT8 *)(out+1),cap,out);
}
"""


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def pinned(path, sha):
    data = path.read_bytes()
    require(hashlib.sha1(b'blob %d\0' % len(data)+data).hexdigest() == sha, 'wrong blob '+path.name)
    return data


def additions(data, start, end):
    require(data.count(start) == data.count(end) == 1, 'ambiguous region')
    lines = data[data.index(start):data.index(end)+len(end)].splitlines(keepends=True)
    require(lines and all(line.startswith(b'+') for line in lines), 'unexpected diff')
    return b''.join(line[1:] for line in lines)


def prepare(repo, driver, patches, root):
    mod = types.ModuleType('stage4o')
    exec(compile(pinned(repo/'stages/4o/check.py', O_BLOB), '4o/check.py', 'exec'), mod.__dict__)
    # Pin the call sites behind the size limit, block, and outside thresholds.
    pinned(driver/'DarwinBoot.c', DRIVER)
    for header in ['MemoryWindow.h', 'WindowSize.h']:
        (root/header).write_bytes(pinned(driver/header, mod.PINS[header]))
    (root/'consumer.inc').write_bytes(mod.extract(pinned(patches/mod.PATCH, mod.PINS[mod.PATCH])))
    raw = pinned(patches/EXCLUDE, EX_BLOB)
    (root/'types.inc').write_bytes(additions(raw, b'+#define ARM_VM_EXCLUDED_RESERVE(span)',
                                             b'arm_vm_excluded_size;\n+\n'))
    (root/'inside.inc').write_bytes(additions(raw, b'+uint64_t\n+arm_vm_excluded_bytes(',
                                              b'arm_vm_excluded_bytes(gPhysBase, span_end);\n+}\n'))
    prefix = mod.C.split('#include "consumer.inc"')[0]
    (root/'host.c').write_text(prefix+SHIM)
    return dict(xring=XRING, darwinboot=mod.REV, unixnu=mod.XNU,
                blobs={**mod.PINS, 'DarwinBoot.c': DRIVER, EXCLUDE: EX_BLOB, '4o/check.py': O_BLOB, 'common.json': COMMON})


def library(root, opt):
    path = root/('probe'+opt+'.so')
    subprocess.run(['cc','-std=c11',opt,'-Wall','-Wextra','-Werror','-Wno-unused-function',
                    '-fPIC','-shared','host.c','-o',str(path)], cwd=root, check=True)
    lib = ct.CDLL(str(path))
    lib.setup.argtypes, lib.setup.restype = [PTR,ct.c_uint,PTR], U
    lib.choose.argtypes, lib.choose.restype = [U,U,U,U,PTR], U
    lib.score.argtypes, lib.score.restype = [PTR,PTR,PTR,ct.c_uint], ct.c_int
    lib.valid.argtypes, lib.valid.restype = [U], ct.c_int
    lib.listed.argtypes, lib.listed.restype = [U,U,ct.c_uint,PTR], ct.c_uint
    return lib


def union(rows):
    out = []
    for a,b in sorted(rows):
        require(0 <= a < b <= 1 << 64, 'interval')
        if out and out[-1][1] >= a:
            out[-1] = (out[-1][0], max(b,out[-1][1]))
        else:
            out.append((a,b))
    return out


def minus(rows, drops):
    rows = union(rows)
    for a,b in union(drops):
        rows = [(x,y) for u,v in rows for x,y in [(u,min(v,a)), (max(b,u),v)] if x < y]
    return rows


def length(rows):
    return sum(b-a for a,b in rows)


def pairs(rows):
    data = [x for a,b in rows for x in (a,b-a)]
    return (U * len(data))(*data)


def fixture(repo):
    src = json.loads(pinned(repo/'stages/evidence/common.json', COMMON))
    require(not src['hardware_tested'] and not src['boot_tests'], 'unexpected evidence')
    def interval(r):
        a = int(r['start'],0)
        return a, a+int(r['size'],0)
    banks = [interval(x) for x in src['common']['memory']]
    active = {k:v for k,v in src['common']['reserved'].items() if not v['disabled']}
    fixed = [interval(r) for v in active.values() if v['kind']=='fixed' for r in v['regions']]
    unknown = sorted(k for k,v in active.items() if v['kind']!='fixed')
    free = minus(banks, fixed)
    require(not minus(fixed,banks) and length(banks)==8*G and len(fixed)==30 and
            length(free)==8*G-0x2f430000 and len(unknown)==8, 'static geometry')
    require(all(a%16384 == b%16384 == 0 for a,b in free), 'unaligned fixture')
    return free, dict(static_banks=banks, fixed_regions=len(fixed), fixed_union_bytes=length(union(fixed)),
                      unplaced_or_unknown=unknown, synthetic_descriptors=free)


def setup(lib, rows):
    desc, stats = pairs(rows), (U*3)()
    dyn = lib.setup(desc,len(rows),stats)
    require(dyn and lib.valid(dyn), 'invalid auto size')
    return dict(auto_bytes=dyn, high_min=stats[0], high_end=stats[1], high_bytes=stats[2])


def candidates(lib, free, size, offset):
    # One winner per floor, without simulating AllocatePages failure or SkipAddress retries.
    floors = {0}
    for a,b in free:
        floors.update(range((a+BLOCK-1)//BLOCK*BLOCK, b, BLOCK))
    seen = {}
    for floor in sorted(floors):
        counts = (U*2)()
        base = lib.choose(size,offset,floor,IMAGE,counts)
        if not base:
            continue
        raw,head = counts
        require(base>=floor and base%BLOCK==offset and head==IMAGE+max(32*M,size//64), 'layout')
        require(any(a<=base and base+head<=b for a,b in free), 'head crosses a hole')
        require(raw==sum(max(0,min(b,base+size)-max(a,base)) for a,b in free), 'raw inside')
        seen.setdefault(base, (floor,base,head,raw))
    require(seen and next(iter(seen.values()))[0]==0, 'no default selection')
    return list(seen.values())


def evaluate(lib, free, layout, size, slots, page, twig, dram=(0,8*G), kept=(), fine=False):
    floor,base,head,raw = layout
    args = (U*10)(base,size,head,slots,page,twig,*dram,IMAGE,fine)
    out = (U*265)()
    status = lib.score(args,out,pairs(kept),len(kept))
    require(status==0, f'head or allocation check failed {status}')
    excluded,exported,lost,n,m,lo,hi,inside_raw,table = out[:9]
    holes = list(zip(out[9:9+2*n:2],out[10:9+2*n:2]))
    outside = list(zip(out[137:137+2*m:2],out[138:138+2*m:2]))
    require(n<=slots and m<=64 and raw==inside_raw and size-raw<=excluded<=lost, 'counts')
    require(not n or table==base+IMAGE, 'mock arena')
    span = [(base,base+size)]
    inside = minus(span,holes)
    require(union(holes)==holes and length(holes)==lost and
            length(inside)==size-lost and not minus(inside,free), 'window leaks a gap')
    require(all(a%page==b%page==0 for a,b in holes+outside), 'partial page')
    require(not minus(outside, free) and length(union(outside))==length(outside)<=exported,
            'outside overlaps or leaves map')
    require(all(dram[0]<=a<b<=min(base,sum(dram)) for a,b in outside)
            and minus(outside,kept)==outside, 'outside violates policy')
    require(lo%twig==hi%twig==0 and 0<=hi-lo<=4*G, 'aperture geometry')
    contained = all(lo<=a<b<=hi for a,b in outside)
    require(contained or fine, 'unexpected containment failure in the main sweep')
    # Coverage is an interval metric. It includes the head, and precedes any VM adoption.
    total = length(inside)+length(outside)
    require(total==length(union(inside+outside))<=length(free), 'double counting')
    return dict(floor=floor,base=base,size=size,head=head,inside_raw=raw,inside=size-lost,
                excluded_ranges=n,outside_exported=exported,outside=length(outside),
                outside_ranges=m,aperture=hi-lo,coverage=total if contained else None,
                inside_beyond_adt=length(minus(inside,[(dram[0],sum(dram))])))


def rank(r):
    return (-r['coverage'],r['size'],r['floor'],r['base'])


def sweep(lib, free):
    auto = setup(lib,free)
    require(auto['auto_bytes']==16*G and not lib.valid(24*G), 'parser or clamp changed')
    sizes = sorted({2*G,4*G,6*G,8*G,auto['auto_bytes']})
    layouts = {(s,o):candidates(lib,free,s,o) for s,o in itertools.product(sizes,[0,16384])}
    rows, samples = [], 0
    trace = hashlib.sha256()
    for (page,twig),offset,slots in itertools.product([(4096,2*M),(16384,32*M)],[0,16384],[1,2,8,64]):
        choices = []
        for size in sizes:
            scores = [evaluate(lib,free,q,size,slots,page,twig) for q in layouts[size,offset]]
            samples += len(scores)
            trace.update(json.dumps(scores,sort_keys=True).encode())
            choices.append(dict(size=size,distinct=len(scores),default=scores[0],best=min(scores,key=rank)))
        best = min([c['best'] for c in choices],key=rank)
        default = choices[-1]['default']
        require(best['coverage']>=default['coverage'], 'ranking')
        rows.append(dict(page=page,twig=twig,offset=offset,slots=slots,choices=choices,
                         best=best,auto_default=default,gain=best['coverage']-default['coverage']))
    return dict(auto=auto,configurations=len(rows),layouts_scored=samples,
                trace_sha256=trace.hexdigest(),rows=rows)


def sensitivity(lib,free):
    # Repeat with 4 KiB alignment and minimum. There are still no boot services descriptors.
    # This isolates the thresholds in the two DarwinOutsideRangesEx branches.
    setup(lib,free)
    out = []
    for offset,fine in itertools.product([0,16384],[False,True]):
        row = dict(offset=offset,fine=fine)
        for size in [4*G,6*G,8*G,16*G]:
            values = [evaluate(lib,free,q,size,64,16384,32*M,fine=fine)
                      for q in candidates(lib,free,size,offset)]
            matched = [v for v in values if v['coverage'] is not None]
            winner = min(matched,key=rank) if matched else None
            row[str(size//G)] = dict(default=values[0]['coverage'],best=winner and winner['coverage'],
                                    distinct=len(values),unranked=len(values)-len(matched),
                                    winning_floor=winner and winner['floor'],winning_base=winner and winner['base'])
        if not (fine and offset):
            require(row['6']['best']-row['6']['default']==384*M-(0 if fine else offset),
                    '6 GiB relocation')
            require(row['8']['best']-row['16']['default']==(0 if fine else 384*1024),
                    'minimum outside range')
        out.append(row)
    require(sum(c['unranked'] for r in out for key,c in r.items() if key.isdigit()) == 66,
            'review threshold exclusions')
    return out


def table_check(lib):
    # Twelve ordinary, distinct free runs below the window. Compare to sorting by length.
    runs = [(G+i*32*M, G+i*32*M+(i+1)*M) for i in range(12)]
    rows = runs+[(4*G,6*G)]
    for order in (rows,rows[::-1]):
        setup(lib,order)
        for cap in (1,2,8,12,64):
            buf = (U*129)()
            n = lib.listed(4*G,2*G,cap,buf)
            actual = [(buf[1+2*i], buf[1+2*i]+buf[2+2*i]) for i in range(n)]
            require(actual==runs[-cap:] and buf[0]==length(actual) and not any(buf[1+n*2:1+cap*2]),
                    'capacity control')
    return dict(input_runs=12,capacities=[1,2,8,12,64],orders=2,
                eight_slots_MiB=[(b-a)//M for a,b in runs[-8:]])


def controls(lib):
    # Deliberately idealized two-bank 24 GiB input. No inferred SKU constants.
    banks = [(2*G,4*G),(35*G,57*G)]
    auto = setup(lib,banks)
    size = auto['auto_bytes']
    require(size==16*G and not lib.valid(22*G), 'window limit')
    layout = candidates(lib,banks,size,0)[0]
    base = evaluate(lib,banks,layout,size,64,16384,32*M,dram=(2*G,2*G))
    keep = [(0xd0000000,0xd0070000)]
    with_keep = evaluate(lib,banks,layout,size,64,16384,32*M,dram=(2*G,2*G),kept=keep)
    require(base['outside_exported']==8*G and base['coverage']==18*G and
            with_keep['coverage']==18*G-0x70000, '24 GiB control')
    # Equal in-window coverage. The lower-address tie break loses the earlier bank.
    tie = [(G,3*G),(4*G,6*G)]
    setup(lib,tie)
    scores = [evaluate(lib,tie,q,2*G,64,16384,32*M) for q in candidates(lib,tie,2*G,0)]
    winner = min(scores,key=rank)
    require(scores[0]['coverage']==2*G and winner['coverage']==4*G, 'tie control')
    return dict(capacity=table_check(lib),synthetic_24=dict(banks=banks,auto=auto,default=base,with_keep=with_keep),
                equal_inside=dict(banks=tie,default=scores[0],best=winner))


def main(repo,driver,patches):
    require(sys.byteorder=='little' and ct.sizeof(ct.c_void_p)==8,'need LE64')
    free,meta = fixture(repo)
    runs = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        pins = prepare(repo,driver,patches,root)
        for opt in ['-O0','-O2']:
            lib = library(root,opt)
            forward = sweep(lib,free)
            require(forward==sweep(lib,free[::-1]), 'descriptor order affected output')
            ref = next(r for r in forward['rows'] if r['page']==16384 and r['offset']==0 and r['slots']==64)
            six = next(i for i in ref['choices'] if i['size']==6*G)
            require(six['best']['inside']==six['default']['inside']==4608*M and
                    six['best']['outside']-six['default']['outside']==384*M and
                    six['best']['floor']==2*G, 'reference floor result')
            require(ref['best']['size']==8*G and ref['best']['coverage']==length(free)-1536*M,
                    'reference coverage')
            extra = sensitivity(lib,free)
            require(extra==sensitivity(lib,free[::-1]), 'order affected threshold comparison')
            runs.append(dict(sweep=forward,controls=controls(lib),thresholds=extra))
    require(runs[0]==runs[1], 'optimization affected output')
    return dict(pins=pins,fixture=meta,builds=['-O0','-O2'],orders=['ascending','descending'],
                image_bytes=IMAGE,block_bytes=BLOCK,synthetic_maps=True,device_tested=False,
                kernel_booted=False,usable_dram_bytes=None,**runs[0])


if __name__=='__main__':
    if len(sys.argv)!=4:
        sys.exit('usage: check.py XRING_ROOT DARWINBOOT_DRIVER_DIR XNU_PATCH_DIR')
    print(json.dumps(main(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))
