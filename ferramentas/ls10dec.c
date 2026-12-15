#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint8_t buf[0x1012]; static int wp;
static void put(const uint8_t*b,int n){ for(int k=0;k<n;k++) buf[wp+k]=b[k]; wp+=n; if(wp>=0x1000) wp=0; }
long dec(const uint8_t*blk,long n,uint8_t*out,long cap){
  uint32_t size=*(uint32_t*)(blk+4); if(size>cap) return -1;
  for(int i=0;i<0x1012;i++) buf[i]=i&0xff; wp=0;
  long s=8,o=0; int flags=0,mask=0;
  while(o<size && s<n){
    if(mask==0){flags=blk[s++];mask=1;}
    if(flags&1){ int b1=blk[s],b2=blk[s+1]; s+=2; int pos=b1|((b2&0xf0)<<4), ln=(b2&0xf)+3; uint8_t tmp[24];
      for(int k=0;k<ln;k++) tmp[k]=buf[pos+k];
      for(int k=0;k<ln&&o<size;k++) out[o++]=tmp[k]; put(tmp,ln);
    } else { uint8_t b=blk[s++]; out[o++]=b; put(&b,1); }
    flags>>=1; mask=(mask<<1)&0xff;
  }
  return o;
}
int main(int argc,char**argv){
  // uso: ls10dec <pacote.bin> <dir_saida>
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long L=ftell(f); fseek(f,0,SEEK_SET);
  uint8_t*d=malloc(L); fread(d,1,L,f); fclose(f);
  uint32_t cnt=*(uint32_t*)d; uint8_t*out=malloc(16*1024*1024);
  for(uint32_t i=0;i<cnt;i++){
    uint32_t off=*(uint32_t*)(d+4+8*i), sz=*(uint32_t*)(d+8+8*i);
    if(sz==0||memcmp(d+off,"LS10",4)){ printf("%u skip\n",i); continue; }
    long n=dec(d+off,sz,out,16*1024*1024);
    char p[512]; snprintf(p,512,"%s/%03u.bmp",argv[2],i); FILE*g=fopen(p,"wb"); fwrite(out,1,n,g); fclose(g);
  }
  return 0;
}
