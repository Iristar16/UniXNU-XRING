/* Ordinary caller; explicit version contract before invoking the API. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
extern uint32_t toy_abi_version(void);
extern uint32_t toy_mix(uint32_t,uint32_t);
int main(void){
 if(toy_abi_version()!=1){puts("ABI_VERSION_MISMATCH");return 3;}
 uint32_t a,b;
 while(scanf("%" SCNu32 " %" SCNu32,&a,&b)==2)printf("%" PRIu32 "\n",toy_mix(a,b));
 return ferror(stdin)||ferror(stdout)?1:0;
}
