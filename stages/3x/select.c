/* Select an ordinary alternate userspace function using emulated Linux auxv. */
#include <asm/hwcap.h>
#include <sys/auxv.h>
#include <stdatomic.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
extern uint64_t baseline_add(_Atomic uint64_t *,uint64_t);
extern uint64_t optional_add(_Atomic uint64_t *,uint64_t);
int main(int argc,char **argv){
 if(argc!=2|| (strcmp(argv[1],"auto")&&strcmp(argv[1],"baseline")&&strcmp(argv[1],"optional")))return 2;
 int has_lse=(getauxval(AT_HWCAP)&HWCAP_ATOMICS)!=0;
 if(!strcmp(argv[1],"optional")&&!has_lse){puts("UNSUPPORTED");return 3;}
 int use_lse=has_lse&&strcmp(argv[1],"baseline")!=0;
 uint64_t (*op)(_Atomic uint64_t *,uint64_t)=use_lse?optional_add:baseline_add;
 _Atomic uint64_t n=UINT64_MAX-3;uint64_t sum=0;
 for(uint64_t i=1;i<=10000;i++)sum+=op(&n,i);
 printf("%s %d %016" PRIx64 " %016" PRIx64 "\n",use_lse?"optional":"baseline",has_lse,sum,atomic_load(&n));
 return 0;
}
