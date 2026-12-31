/* Synthetic application record parser; unrelated to any existing OS/hardware format. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#define LIMIT 4096u
static uint32_t get(const uint8_t *p,unsigned n,int big) {
    uint32_t v=0;
    for(unsigned i=0;i<n;i++) v=(v<<8)|p[big?i:n-1-i];
    return v;
}
static uint64_t hash_byte(uint64_t h,uint8_t v){return (h^v)*UINT64_C(1099511628211);}
static uint64_t hash_num(uint64_t h,uint32_t v){
    for(unsigned i=0;i<4;i++){h=hash_byte(h,(uint8_t)v);v>>=8;}return h;
}
static int parse(const uint8_t *p,size_t n,uint64_t *out) {
    if(n<12||n>LIMIT||memcmp(p,"SR01",4)!=0||(p[4]!=1&&p[4]!=2)||p[5]!=0)return 0;
    int big=p[4]==2;
    uint32_t count=get(p+6,2,big),declared=get(p+8,4,big);
    if(count>64||declared!=n)return 0;
    uint32_t ids[64];size_t offset=12;
    uint64_t h=UINT64_C(14695981039346656037);
    for(uint32_t i=0;i<count;i++) {
        if(n-offset<12)return 0;
        uint32_t id=get(p+offset,4,big),len=get(p+offset+4,4,big),reserved=get(p+offset+8,4,big);
        if(!id||len>128||reserved)return 0;
        for(uint32_t j=0;j<i;j++)if(ids[j]==id)return 0;
        ids[i]=id;offset+=12;
        size_t padded=((size_t)len+3u)&~(size_t)3u;
        if(padded>n-offset)return 0;
        h=hash_num(hash_num(h,id),len);
        for(size_t j=0;j<len;j++)h=hash_byte(h,p[offset+j]);
        for(size_t j=len;j<padded;j++)if(p[offset+j])return 0;
        offset+=padded;
    }
    if(offset!=n)return 0;
    *out=h;return 1;
}
static int hex(int ch){
    if(ch>='0'&&ch<='9')return ch-'0';
    if(ch>='a'&&ch<='f')return ch-'a'+10;
    return -1;
}
int main(void) {
    char line[2*LIMIT+3];uint8_t buf[LIMIT];uint64_t digest;
    while(fgets(line,sizeof line,stdin)){
        size_t length=strlen(line);
        if(!length||line[length-1]!='\n'){
            int ch;while((ch=getchar())!=EOF&&ch!='\n'){}puts("REJECT");continue;
        }
        length--;if(length%2||length/2>LIMIT){puts("REJECT");continue;}
        int valid=1;for(size_t i=0;i<length/2;i++){
            int a=hex(line[2*i]),b=hex(line[2*i+1]);
            if(a<0||b<0){valid=0;break;}buf[i]=(uint8_t)((a<<4)|b);
        }
        if(valid&&parse(buf,length/2,&digest))printf("%016" PRIx64 "\n",digest);
        else puts("REJECT");
    }
    return ferror(stdin)||ferror(stdout)?1:0;
}
