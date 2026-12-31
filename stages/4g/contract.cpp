// Invented ordinary byte-record interface. No SDK, OS structures or device access.
static_assert(sizeof(unsigned)==4,"requires 32-bit unsigned");
struct Work {
    long double unused;
    unsigned a,b;
    unsigned sum()const{return a+b;}
    unsigned difference()const{return a^b;}
};
extern "C" const unsigned implementation_layout[]={sizeof(Work),alignof(Work)};
static unsigned read32(const unsigned char*p,bool big){
    unsigned v=0;for(unsigned i=0;i<4;i++)v=(v<<8)|p[big?i:3-i];return v;
}
static void write32(unsigned char*p,unsigned x){
    for(unsigned i=0;i<4;i++){p[i]=(unsigned char)x;x>>=8;}
}
extern "C" unsigned process_bytes(const unsigned char* in,unsigned n,unsigned char* out,unsigned cap){
    if(!in||!out||n!=12)return 1;
    if(in[0]!='Q'||in[1]!='R'||in[2]!=1||(in[3]!=1&&in[3]!=2))return 2;
    if(cap<8)return 3;
    Work w;w.unused=0;w.a=read32(in+4,in[3]==2);w.b=read32(in+8,in[3]==2);
    write32(out,w.sum());write32(out+4,w.difference());return 0;
}
