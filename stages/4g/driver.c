#include <stdint.h>
#include <stdio.h>
#include <string.h>
extern unsigned process_bytes(const unsigned char*,unsigned,unsigned char*,unsigned);
static int hex(int c){
 if(c>='0'&&c<='9')return c-'0';
 if(c>='a'&&c<='f')return c-'a'+10;
 return -1;
}
int main(void){
 unsigned cap,mode;char text[129];
 while(scanf("%u %u %128s",&cap,&mode,text)==3){
  unsigned char in[64],out[16];unsigned n=0;memset(out,0xa5,sizeof out);
  if(strcmp(text,"-")){
   size_t len=strlen(text);if(len%2||len>128)return 4;
   for(size_t i=0;i<len;i+=2){int a=hex(text[i]),b=hex(text[i+1]);if(a<0||b<0)return 4;in[n++]=(unsigned char)((a<<4)|b);}
  }
  if(mode>2||cap>sizeof out)return 4;
  unsigned rc=process_bytes(mode==1?NULL:in,n,mode==2?NULL:out,cap);
  if(rc){int unchanged=1;for(unsigned i=0;i<sizeof out;i++)if(out[i]!=0xa5)unchanged=0;printf("E%u %d\n",rc,unchanged);}
  else{
   printf("OK ");for(unsigned i=0;i<8;i++)printf("%02x",out[i]);
   int tail=1;for(unsigned i=8;i<sizeof out;i++)if(out[i]!=0xa5)tail=0;printf(" %d\n",tail);
  }
 }
 return ferror(stdin)||ferror(stdout)?1:0;
}
