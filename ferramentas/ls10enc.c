#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint8_t buf[0x1012]; static int wp;
static void put(const uint8_t*b,int n){ for(int k=0;k<n;k++) buf[wp+k]=b[k]; wp+=n; if(wp>=0x1000) wp=0; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); fseek(f,0,SEEK_SET);
  uint8_t*in=malloc(n); if(fread(in,1,n,f)!=(size_t)n) return 1; fclose(f);
  uint8_t*out=malloc(n+n/4+64); long o=0;
  memcpy(out,"LS10",4); *(uint32_t*)(out+4)=(uint32_t)n; o=8;
  for(int i=0;i<0x1012;i++) buf[i]=i&0xff; wp=0;
  long p=0; long flagpos=-1; int bit=8;
  while(p<n){
    if(bit==8){ flagpos=o; out[o++]=0; bit=0; }
    int bestlen=0,bestpos=0; int maxl=(n-p<18)?(int)(n-p):18;
    if(maxl>=3){
      for(int c=0;c<0x1000;c++){
        if(buf[c]!=in[p]) continue;
        int l=1; while(l<maxl && buf[c+l]==in[p+l]) l++;
        if(l>bestlen){bestlen=l;bestpos=c; if(l==maxl) break;}
      }
    }
    if(bestlen>=3){
      out[flagpos]|=(1<<bit);
      out[o++]=bestpos&0xff; out[o++]=((bestpos>>4)&0xf0)|((bestlen-3)&0xf);
      uint8_t tmp[18]; memcpy(tmp,in+p,bestlen); put(tmp,bestlen); p+=bestlen;
    } else { out[o++]=in[p]; put(in+p,1); p++; }
    bit++;
  }
  f=fopen(argv[2],"wb"); fwrite(out,1,o,f); fclose(f);
  return 0;
}
