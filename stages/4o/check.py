"""Isolated DarwinBoot and XNU functions on a little-endian 64-bit host. All addresses are synthetic byte offsets."""
import ctypes as ct
import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REV = 'e27fa7b0708023282b7bc9850e2b913efe96b51c'
PINS = {'MemoryWindow.h': '160d7fd2b77a52a2e1324d9bec0241f9c1e657e7',
        'WindowSize.h': '7e722e333f83acf1e9c2ebcc0648f2dea81c718c'}
PATCH = 'window-outside-memory-adoption.patch'
XNU = 'c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c'
PINS[PATCH] = '4839d70767387f2bf211ef26ea28ca0f34d2e0ba'
BASELINE = 'f20780005608637001cc4ff7a534ca2c377666a3'
M = 1 << 20
G = 1024 * M
U = ct.c_uint64
PTR = ct.POINTER(U)

C = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t UINT64;
typedef uint32_t UINT32;
typedef uint8_t UINT8;
typedef size_t UINTN;
typedef int BOOLEAN;
#define VOID void
#define CONST const
#define STATIC static
#define TRUE 1
#define FALSE 0
#define MAX_UINT64 UINT64_MAX
#define EFI_PAGE_SIZE 4096ULL
enum { EfiLoaderCode=1, EfiLoaderData, EfiBootServicesCode, EfiBootServicesData,
       EfiConventionalMemory=7 };
typedef struct {
    UINT32 Type, Pad;
    UINT64 PhysicalStart, VirtualStart, NumberOfPages, Attribute;
} EFI_MEMORY_DESCRIPTOR;
static UINT64 ReadUnaligned64(const UINT64 *p) {
    UINT64 x; memcpy(&x,p,8); return x;
}
static void WriteUnaligned64(UINT64 *p, UINT64 x) { memcpy(p,&x,8); }
#include "MemoryWindow.h"
#include "WindowSize.h"

#define M (1ULL<<20)
#include <stdbool.h>
typedef uint64_t pmap_paddr_t;
typedef int DTEntry;
#define kSuccess 0
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
#define ARM_VM_OUTSIDE_RANGES 64
static uint64_t gDramBase, gDramSize, gPhysBase, PAGE_MASK, ARM_TT_TWIG_OFFMASK;
static uint64_t arm_vm_outside_base, arm_vm_outside_end;
static unsigned int arm_vm_outside_count;
static struct { uint64_t base, end; } arm_vm_outside_table[ARM_VM_OUTSIDE_RANGES];
static const uint64_t *runs, *kept;
static unsigned run_bytes, kept_bytes;
static uint32_t enabled;

static void PE_parse_boot_argn(const char *name, uint32_t *value, size_t n) {
    if (!strcmp(name,"memory-outside") && n==sizeof(*value)) *value=enabled;
}
static int SecureDTLookupEntry(const void *root, const char *path, DTEntry *entry) {
    if (root || strcmp(path,"/chosen")) return 1;
    *entry=1;
    return kSuccess;
}
static int SecureDTGetProperty(DTEntry entry, const char *name, const void **p, unsigned *n) {
    if (entry!=1) return 1;
    if (!strcmp(name,"darwinboot-memory-outside")) {
        *p=runs; *n=run_bytes;
    } else if (!strcmp(name,"darwinboot-memory-outside-kept") && kept_bytes) {
        *p=kept; *n=kept_bytes;
    } else return 1;
    return kSuccess;
}
#include "consumer.inc"

uint64_t produce(uint64_t *order, uint64_t start, uint64_t length, unsigned cap, uint64_t *out) {
    const UINT64 starts[]={0,4096,65536}, lengths[]={2560,4096,1536};
    EFI_MEMORY_DESCRIPTOR d[3]={0};
    if (cap<1 || cap>2 || !DarwinWindowSizeValid(length)) return 0;
    for (unsigned i=0;i<3;i++) {
        unsigned j=order[i];
        if (j>2) return 0;
        d[i].Type=EfiConventionalMemory;
        d[i].PhysicalStart=starts[j]*M;
        d[i].NumberOfPages=lengths[j]*M/EFI_PAGE_SIZE;
    }
    UINT64 bytes=0;
    UINTN n=DarwinOutsideRanges(d,sizeof d,sizeof d[0],start,length,65536,M,
                                (UINT8 *)out,cap,&bytes);
    return n==cap ? bytes : 0;
}

unsigned consume(uint64_t *data, unsigned count, uint64_t *reserved, unsigned nr,
                 uint64_t *args, uint64_t *out) {
    runs=data; run_bytes=count*16; kept=reserved; kept_bytes=nr*16;
    gDramBase=0; gDramSize=args[0]; gPhysBase=args[1];
    PAGE_MASK=args[2]-1; ARM_TT_TWIG_OFFMASK=args[3]-1; enabled=args[4];
    arm_vm_outside_count=0;
    arm_vm_outside_base=arm_vm_outside_end=0;
    memset(arm_vm_outside_table,0,sizeof arm_vm_outside_table);
    arm_vm_outside_init();
    out[0]=arm_vm_outside_base;
    out[1]=arm_vm_outside_end;
    for (unsigned i=0;i<arm_vm_outside_count;i++) {
        out[2*i+2]=arm_vm_outside_table[i].base;
        out[2*i+3]=arm_vm_outside_table[i].end;
    }
    return arm_vm_outside_count;
}
"""


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def checked(path, pin):
    data = path.read_bytes()
    require(hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() == pin,
            'wrong Git blob for ' + path.name)
    return data


def extract(data):
    start = b'+static bool\n+arm_vm_outside_pair('
    end = b'+\tarm_vm_outside_end = high;\n+}\n'
    require(data.count(start) == data.count(end) == 1, 'patch delimiters')
    lines = data[data.index(start):data.index(end)+len(end)].splitlines(keepends=True)
    require(all(line.startswith(b'+') for line in lines), 'non-addition in function block')
    return b''.join(line[1:] for line in lines)


def words(values):
    return (U * len(values))(*values)


def exercise(lib, baseline):
    lib.produce.argtypes = [PTR, U, U, ct.c_uint, PTR]
    lib.produce.restype = U
    lib.consume.argtypes = [PTR, ct.c_uint, PTR, ct.c_uint, PTR, PTR]
    lib.consume.restype = ct.c_uint
    rows, controls = {}, {}
    comparisons = 0
    for page, twig in [(4096, 2*M), (16384, 32*M)]:
        def run(buf, expected, base=64*G, dram=8*G, reserved=(), enabled=1):
            args = words([dram, base, page, twig, enabled])
            out = (U * 130)()
            n = lib.consume(buf, len(buf)//2, words(reserved), len(reserved)//2, args, out)
            got = list(zip(out[2:2+2*n:2], out[3:2+2*n:2]))
            require(got == expected, f'page={page} input={list(buf)} got={got} expected={expected}')
            bounds = [0, 0]
            if got:
                bounds = [min(a for a,b in got)//twig*twig,
                          (max(b for a,b in got)+twig-1)//twig*twig]
            require(out[:2] == bounds, 'unexpected aperture')
            return dict(ranges_bytes=got, aperture_bytes=bounds,
                        retained_bytes=sum(b-a for a,b in got))

        for order, (start, length), cap in itertools.product(
                itertools.permutations(range(3)), [(4096,4096), (65536,1536)], [1,2]):
            key = f'window_{start}_MiB_slots_{cap}'
            ref = baseline['results'][key]
            table = (U * (2*cap))()
            total = lib.produce(words(order), start*M, length*M, cap, table)
            require(list(table) == [x*M for pair in ref['loader_runs_MiB'] for x in pair]
                    and total == sum(table[1::2]), 'loader mismatch ' + key)
            expected = [(0,2560*M)] if start == 4096 else ([(4*G,8*G)] if cap == 1 else [])
            row = run(table, expected, base=start*M)
            require(row['retained_bytes'] == ref['model_retained_MiB']*M, '4N mismatch ' + key)
            require(rows.setdefault(key, row) == row, 'page or order dependence')
            comparisons += 1

        def control(name, data, expected, **kw):
            controls[f'{name}_page_{page}'] = run(words(data), expected, **kw)

        pair = [0, 2560*M, 4*G, 4*G]
        control('exact_limit', [0,4*G], [(0,4*G)])
        control('extra_page', [0,4*G+page], [])
        control('shift_2MiB', [2*M,4*G], [(2*M,2*M+4*G)] if twig == 2*M else [])
        control('small_runs_wide_gap', [0,page,4*G,page], [])
        control('wider_dram', pair, [], dram=67072*M)
        control('reserve_first', pair, [(4*G,8*G)], reserved=[0,2560*M])
        control('reserve_all_but_page', pair, [], reserved=[0,2560*M-page])
        control('partial_page_kept', [0,4*page], [(0,page),(2*page,4*page)],
                reserved=[page+1,1])
        control('cross_window', [4*G-page,2*page], [], base=4*G)
        control('cross_dram', [8*G-page,2*page], [])
        control('disabled', [0,4*G], [], enabled=0)
    return dict(comparisons=comparisons, results=rows, controls=controls,
                control_count=len(controls))


def probe(driver, patch, ref):
    require(sys.byteorder == 'little' and ct.sizeof(ct.c_void_p) == 8, 'need LE64 host')
    baseline = json.loads(checked(ref, BASELINE))
    builds = ['-O0', '-O2']
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ['MemoryWindow.h', 'WindowSize.h']:
            (root/name).write_bytes(checked(driver/name, PINS[name]))
        (root/'consumer.inc').write_bytes(extract(checked(patch, PINS[PATCH])))
        (root/'host.c').write_text(C)
        outputs = []
        for opt in builds:
            so = root / ('probe' + opt + '.so')
            subprocess.run(['cc', '-std=c11', opt, '-Wall', '-Wextra', '-Werror',
                            '-Wno-unused-function', '-shared', '-fPIC', 'host.c', '-o', str(so)],
                           cwd=root, check=True)
            outputs.append(exercise(ct.CDLL(str(so)), baseline))
        require(outputs[0] == outputs[1], 'optimization-dependent result')
    return dict(darwinboot=REV, unixnu=XNU, git_blobs=PINS, baseline_blob=BASELINE,
                builds=builds, synthetic_only=True, device_tested=False,
                kernel_booted=False, usable_dram_bytes=None, **outputs[0])


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('usage: check.py DRIVER_DIR PATCH_FILE STAGE_4N_RESULTS_JSON')
    print(json.dumps(probe(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
