/* Ordinary userspace input/output for the independent 4A arithmetic objects. */
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
extern unsigned public_value;
extern const unsigned *const public_pointer;
extern unsigned *external_pointer;
extern unsigned public_add(unsigned);
extern unsigned calc(unsigned);
extern unsigned *local_address(void);
extern unsigned *bias_address(void);
int main(void) {
 if(public_pointer!=&public_value || external_pointer!=&public_value || !local_address() || !bias_address())return 3;
 uint32_t x,p,l,b;
 while(scanf("%" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32,&x,&p,&l,&b)==4){
  *external_pointer=p;*local_address()=l;*bias_address()=b;
  printf("%" PRIu32 " %" PRIu32 " %" PRIu32 " %" PRIu32 " %" PRIu32 "\n",
   public_add(x),calc(x),public_value,*public_pointer,*external_pointer);
 }
 return ferror(stdin)||ferror(stdout)?1:0;
}
