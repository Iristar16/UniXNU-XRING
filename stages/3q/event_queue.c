/* Isolated synthetic two-class userspace queue. No OS or hardware integration. */
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#define MAX_CAP 64
struct ring { uint64_t items[MAX_CAP]; unsigned head, n; };
static struct ring h,l;
static unsigned cap,burst,run;
static void push(struct ring *q,uint64_t id) {
    q->items[(q->head+q->n)%MAX_CAP]=id; q->n++;
}
static uint64_t pop(struct ring *q) {
    uint64_t id=q->items[q->head]; q->head=(q->head+1)%MAX_CAP; q->n--; return id;
}
int main(void) {
    char op;
    uint64_t a,b;
    while(scanf(" %c %" SCNu64 " %" SCNu64,&op,&a,&b)==3) {
        if(op=='R') {
            if(a<1||a>MAX_CAP||b<1||b>MAX_CAP) {puts("INVALID");continue;}
            cap=(unsigned)a;burst=(unsigned)b;run=0;h=(struct ring){0};l=(struct ring){0};puts("OK");
        } else if(op=='H'||op=='L') {
            if(!cap){puts("INVALID");continue;}
            if(h.n+l.n>=cap) puts("FULL");
            else {push(op=='H'?&h:&l,a);puts("A");}
        } else if(op=='P') {
            if(!cap){puts("INVALID");continue;}
            if(!l.n&&!h.n){run=0;puts("EMPTY");continue;}
            if(l.n&&(!h.n||run>=burst)) {printf("L %" PRIu64 "\n",pop(&l));run=0;}
            else {printf("H %" PRIu64 "\n",pop(&h));if(l.n)run++;else run=0;}
        } else puts("INVALID");
    }
    return ferror(stdin)||ferror(stdout)?1:0;
}
