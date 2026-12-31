#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
extern unsigned calculate_classes(unsigned,unsigned,unsigned,unsigned);
int main(void){uint32_t x,a,b,c;while(scanf("%" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32,&x,&a,&b,&c)==4){
 printf("%" PRIu32 "\n",calculate_classes(x,a,b,c));}
 return ferror(stdin)||ferror(stdout)?1:0;}
