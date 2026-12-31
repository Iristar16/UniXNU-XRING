#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
extern unsigned calculate(unsigned);
int main(void){
 uint32_t x;while(scanf("%" SCNu32,&x)==1)printf("%" PRIu32 "\n",calculate(x));
 return ferror(stdin)||ferror(stdout)?1:0;
}
