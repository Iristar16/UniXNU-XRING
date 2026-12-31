/* Standalone synthetic counter arithmetic. No device, kernel or register access. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#define NS UINT64_C(1000000000)
#define MAX_RATE UINT64_C(4000000000)
static int muldiv(uint64_t x, uint64_t mul, uint64_t div, int ceil, uint64_t *out) {
    if (!div || !mul || div > MAX_RATE || mul > MAX_RATE) return 0;
    uint64_t q=x/div, rem=x%div;
    if (q>UINT64_MAX/mul) return 0;
    uint64_t whole=q*mul, prod=rem*mul, fraction=prod/div;
    if (ceil && prod%div) fraction++;
    if (whole>UINT64_MAX-fraction) return 0;
    *out=whole+fraction;
    return 1;
}
static int cyclic_delta(uint64_t prev,uint64_t now,uint64_t bits,uint64_t *out) {
    if (bits<2 || bits>64) return 0;
    uint64_t mask=bits==64?UINT64_MAX:(UINT64_C(1)<<bits)-1;
    if (prev>mask || now>mask) return 0;
    uint64_t d=(now-prev)&mask, half=UINT64_C(1)<<(bits-1);
    if (d>=half) return 0;
    *out=d; return 1;
}
int main(void) {
    char op;
    uint64_t a,b,c,out;
    while (scanf(" %c %" SCNu64 " %" SCNu64 " %" SCNu64,&op,&a,&b,&c)==4) {
        int ok=op=='f'?muldiv(a,NS,b,0,&out):
               op=='c'?muldiv(a,b,NS,1,&out):
               op=='d'?cyclic_delta(a,b,c,&out):0;
        if(ok) printf("%" PRIu64 "\n",out); else puts("REJECT");
    }
    return ferror(stdin)||ferror(stdout)?1:0;
}
