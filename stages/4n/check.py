"""Offline DarwinBoot host checks. All addresses are synthetic byte offsets."""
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
static void report(UINT8 *t, UINTN n, UINT64 bytes) {
    printf("%zu %llu",n,(unsigned long long)bytes);
    for (UINTN j=0;j<2;j++) {
        printf(" %llu %llu",(unsigned long long)DarwinRangeBase(t,j),
               (unsigned long long)DarwinRangeSize(t,j));
    }
    putchar('\n');
}
int main(void) {
    unsigned order[3], start, length, cap;
    const UINT64 starts[] = {0,4096,65536}, lengths[] = {2560,4096,1536};
    _Alignas(8) UINT8 table[32];
    if (DarwinWindowSizeValid(67072*M) || !DarwinWindowSizeValid(16384*M)) return 1;
    while (scanf("%u%u%u%u%u%u",&order[0],&order[1],&order[2],&start,&length,&cap)==6) {
        if (cap<1 || cap>2 || !DarwinWindowSizeValid(length*M)) return 2;
        EFI_MEMORY_DESCRIPTOR d[3]={0};
        for (int k=0;k<3;k++) {
            unsigned i=order[k];
            if (i>2) return 3;
            d[k].Type=EfiConventionalMemory;
            d[k].PhysicalStart=starts[i]*M;
            d[k].NumberOfPages=lengths[i]*M/EFI_PAGE_SIZE;
        }
        UINT64 bytes=0;
        memset(table,0,sizeof table);
        UINTN n=DarwinOutsideRanges(d,sizeof d,sizeof d[0],start*M,length*M,
                                    65536,M,table,cap,&bytes);
        report(table,n,bytes);
    }
    return 0;
}
"""


def require(ok, why):
    if not ok:
        raise ValueError(why)


def probe(folder):
    cases = list(itertools.product(itertools.permutations(range(3)), [(4096,4096),(65536,1536)], [1,2]))
    stdin = ''.join(' '.join(map(str, (*order, *window, cap)))+'\n' for order,window,cap in cases)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, expected in PINS.items():
            data = (folder/name).read_bytes()
            require(hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==expected, 'wrong header '+name)
            (root/name).write_bytes(data)
        (root/'host.c').write_text(C)
        outputs = []
        for opt in ['-O0','-O2']:
            subprocess.run(['cc','-std=c11',opt,'-Wall','-Wextra','-Werror','-Wno-unused-function',
                            'host.c','-o','host'],cwd=root,check=True)
            outputs.append(subprocess.run(['./host'],cwd=root,input=stdin,text=True,
                                          capture_output=True,check=True,timeout=10).stdout)
        require(outputs[0]==outputs[1], 'optimization-dependent output')
    lines = outputs[0].splitlines()
    require(len(lines)==len(cases),'record count')
    summary = {}
    m = 1 << 20
    for (_, (base, length), cap), line in zip(cases,lines):
        n, total, *pairs = map(int,line.split())
        require(len(pairs)==4 and 0<n<=cap and not any(pairs[2*n:]), 'table format')
        require(all(v%m==0 for v in pairs),'alignment')
        runs = [(a//m,s//m) for a,s in zip(pairs[:2*n:2],pairs[1:2*n:2])]
        expected = [(0,2560),(65536,1536)] if base==4096 else [(0,2560),(4096,4096)]
        if cap==1:
            expected = [max(expected,key=lambda pair: pair[1])]
        require(runs==expected and total==sum(s*m for _,s in expected),'unexpected loader result')
        # Model only the two stated tests of the pinned XNU patch. In this fixture all
        # boundaries already align to both 2 and 32 MiB. No additional reservations.
        lower = [(a,s) for a,s in runs if a+s<=base and a+s<=8192]
        span = max(a+s for a,s in lower)-min(a for a,s in lower) if lower else 0
        kept = sum(s for _,s in lower) if span<=4096 else 0
        require(kept=={(4096,1):2560,(4096,2):2560,(65536,1):4096,(65536,2):0}[base,cap],
                'consumer model changed')
        key = f'window_{base}_MiB_slots_{cap}'
        summary[key] = dict(loader_runs_MiB=runs, lower_span_MiB=span, model_retained_MiB=kept)
    return dict(darwinboot=REV, git_blobs=PINS, synthetic_only=True,
                modeled_xnu_revision='c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c',
                cases=len(cases), builds=['-O0','-O2'], results=summary,
                device_tested=False, usable_dram_bytes=None)


if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('usage: check.py DARWINBOOT_DRIVER_DIR')
    print(json.dumps(probe(Path(sys.argv[1])),indent=2,sort_keys=True))
