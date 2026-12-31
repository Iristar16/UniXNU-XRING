/* Independent ordinary arithmetic shared library, no system APIs. */
#include <stdint.h>
#ifndef API_VERSION
#define API_VERSION 1
#endif
#define PUBLIC __attribute__((visibility("default")))
__attribute__((noinline)) uint32_t internal_mix(uint32_t a,uint32_t b){
 return (a*UINT32_C(33))^(b+UINT32_C(17));
}
PUBLIC uint32_t toy_abi_version(void){return API_VERSION;}
#ifndef OMIT_MIX
PUBLIC uint32_t toy_mix(uint32_t a,uint32_t b){return internal_mix(a,b);}
#endif
