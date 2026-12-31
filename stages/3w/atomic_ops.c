/* Independent C11 ordinary userspace atomic operations; no hardware access. */
#include <stdatomic.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#define NOINLINE __attribute__((noinline))
NOINLINE uint64_t relax_load(_Atomic uint64_t *p){return atomic_load_explicit(p,memory_order_relaxed);}
NOINLINE uint64_t acq_load(_Atomic uint64_t *p){return atomic_load_explicit(p,memory_order_acquire);}
NOINLINE void relax_store(_Atomic uint64_t *p,uint64_t v){atomic_store_explicit(p,v,memory_order_relaxed);}
NOINLINE void rel_store(_Atomic uint64_t *p,uint64_t v){atomic_store_explicit(p,v,memory_order_release);}
NOINLINE uint64_t relax_add(_Atomic uint64_t *p,uint64_t v){return atomic_fetch_add_explicit(p,v,memory_order_relaxed);}
NOINLINE uint64_t ar_add(_Atomic uint64_t *p,uint64_t v){return atomic_fetch_add_explicit(p,v,memory_order_acq_rel);}
NOINLINE uint64_t seq_exchange(_Atomic uint64_t *p,uint64_t v){return atomic_exchange_explicit(p,v,memory_order_seq_cst);}
NOINLINE int ar_cas(_Atomic uint64_t *p,uint64_t *expected,uint64_t desired){
    return atomic_compare_exchange_strong_explicit(p,expected,desired,memory_order_acq_rel,memory_order_acquire);
}
int main(void){
    _Atomic uint64_t a=0;
    uint64_t want=UINT64_C(7);
    relax_store(&a,UINT64_MAX-2);
    uint64_t r1=relax_load(&a),r2=relax_add(&a,5),r3=acq_load(&a);
    rel_store(&a,7);
    int yes=ar_cas(&a,&want,11);
    want=7;
    int no=ar_cas(&a,&want,17);
    uint64_t miss=want,r4=ar_add(&a,6),r5=seq_exchange(&a,19),r6=acq_load(&a);
    printf("%" PRIu64 " %" PRIu64 " %" PRIu64 " %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
        r1,r2,r3,yes,no,miss,r4,r5,r6);
    return 0;
}
