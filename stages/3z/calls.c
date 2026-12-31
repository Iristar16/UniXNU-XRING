/* Independent ordinary function-call ABI fixtures. No system headers or calls. */
struct triple {float a,b,c;};
struct wide {unsigned long long a,b,c;};
extern int narrow_sink(signed char,unsigned char,short,unsigned short);
extern long long var_sink(int,...);
extern struct triple triple_sink(struct triple);
extern struct wide wide_sink(struct wide);
extern long long spill_sink(long long,long long,long long,long long,long long,long long,long long,long long,signed char,unsigned char);
int call_narrow(signed char a,unsigned char b,short c,unsigned short d){
 return narrow_sink(a,b,c,d);
}
long long call_variadic(int tag,long long v,double f){
 return var_sink(tag,v,f);
}
struct triple call_triple(struct triple v){return triple_sink(v);}
struct wide call_wide(struct wide v){return wide_sink(v);}
long long call_spill(long long a,long long b,long long c,long long d,long long e,long long f,long long g,long long h,signed char i,unsigned char j){
 return spill_sink(a,b,c,d,e,f,g,h,i,j);
}
long long read_variadic(int tag,...){
 __builtin_va_list args;__builtin_va_start(args,tag);
 long long value=__builtin_va_arg(args,long long);
 __builtin_va_end(args);
 return value;
}
const unsigned va_layout[]={sizeof(__builtin_va_list),_Alignof(__builtin_va_list)};
