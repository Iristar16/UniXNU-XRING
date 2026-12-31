/* Independent ordinary user-space SPSC message queue; no device or OS integration. */
#include <stdatomic.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <pthread.h>
#include <sched.h>
#define MAX_CAP 1024
#define K UINT64_C(11400714819323198485)
struct item { uint64_t id, value; };
struct state {
    _Atomic uint64_t head,tail;
    _Atomic int failed;
    uint64_t cap,total,mode,start,sum,xor_value,seen;
    struct item ring[MAX_CAP];
};
static uint64_t value(uint64_t id){return (id*K)^UINT64_C(0x9e3779b97f4a7c15);}
static int push(struct state *s,struct item v){
    uint64_t h=atomic_load_explicit(&s->head,memory_order_relaxed);
    uint64_t t=atomic_load_explicit(&s->tail,memory_order_acquire);
    if(h-t>=s->cap) return 0;
    s->ring[h&(s->cap-1)]=v;
    atomic_store_explicit(&s->head,h+1,memory_order_release);
    return 1;
}
static int pop(struct state *s,struct item *v){
    uint64_t t=atomic_load_explicit(&s->tail,memory_order_relaxed);
    uint64_t h=atomic_load_explicit(&s->head,memory_order_acquire);
    if(h==t)return 0;
    *v=s->ring[t&(s->cap-1)];
    atomic_store_explicit(&s->tail,t+1,memory_order_release);
    return 1;
}
static void *producer(void *arg){
    struct state *s=arg;
    for(uint64_t id=s->cap;id<s->total;id++){
        while(!push(s,(struct item){id,value(id)})){
            if(atomic_load(&s->failed))return NULL;
            sched_yield();
        }
        if(s->mode==1&&id%7==0)sched_yield();
    }
    return NULL;
}
static void *consumer(void *arg){
    struct state *s=arg;
    for(uint64_t id=0;id<s->total;id++){
        struct item v;
        while(!pop(s,&v)){
            if(atomic_load(&s->failed))return NULL;
            sched_yield();
        }
        if(v.id!=id||v.value!=value(id)){atomic_store(&s->failed,1);return NULL;}
        s->sum+=v.value;s->xor_value^=v.value;s->seen++;
        if(s->mode==2&&id%7==0)sched_yield();
    }
    return NULL;
}
static int parse(const char *text,uint64_t *v){
    char *end;errno=0;
    if(!text[0]||text[0]=='-')return 0;
    unsigned long long x=strtoull(text,&end,10);
    if(errno||*end)return 0;
    *v=(uint64_t)x;return 1;
}
int main(int argc,char **argv){
    uint64_t cap,n,mode,wrap;struct state *s=calloc(1,sizeof *s);
    if(!s)return 2;
    if(argc!=5||!parse(argv[1],&cap)||!parse(argv[2],&n)||!parse(argv[3],&mode)||!parse(argv[4],&wrap)||
       !cap||cap>MAX_CAP||(cap&(cap-1))||n<cap||n>1000000||mode>2||wrap>1){free(s);return 2;}
    s->cap=cap;s->total=n;s->mode=mode;s->start=wrap?UINT64_MAX-n/2:0;
    atomic_init(&s->head,s->start);atomic_init(&s->tail,s->start);atomic_init(&s->failed,0);
    struct item item;
    if(pop(s,&item)){free(s);return 3;}
    for(uint64_t i=0;i<cap;i++)if(!push(s,(struct item){i,value(i)})){free(s);return 3;}
    if(push(s,(struct item){UINT64_MAX,0})){free(s);return 3;}
    pthread_t a,b;
    if(pthread_create(&a,NULL,consumer,s)||pthread_create(&b,NULL,producer,s))return 4;
    if(pthread_join(a,NULL)||pthread_join(b,NULL))return 4;
    uint64_t h=atomic_load(&s->head),t=atomic_load(&s->tail);
    if(atomic_load(&s->failed)||s->seen!=n||h!=s->start+n||t!=h||pop(s,&item)){free(s);return 5;}
    printf("%" PRIu64 " %016" PRIx64 " %016" PRIx64 " %016" PRIx64 " %d\n",
           s->seen,s->sum,s->xor_value,h,atomic_is_lock_free(&s->head));
    free(s);return 0;
}
