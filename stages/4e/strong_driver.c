/* An ordinary caller that explicitly requires the optional arithmetic API. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
extern unsigned calculate(unsigned);
extern unsigned optional_add(unsigned);
int main(void) {
 uint32_t x;while(scanf("%" SCNu32,&x)==1)printf("%" PRIu32 " %" PRIu32 "\n",calculate(x),optional_add(x));
 return ferror(stdin)||ferror(stdout)?1:0;
}
