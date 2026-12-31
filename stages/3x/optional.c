/* Separately compiled generic optional LSE userspace arithmetic. */
#include <stdatomic.h>
#include <stdint.h>
uint64_t optional_add(_Atomic uint64_t *p,uint64_t value){
 return atomic_fetch_add_explicit(p,value,memory_order_acq_rel);
}
