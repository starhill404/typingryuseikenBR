import sys,glob,os,re,json; sys.path.insert(0,'.')
from ls10 import container, decompress
def parse_records(x):
    """Acha registros de texto [len][0x50][texto...][00]. Retorna lista (pos, len, texto_bytes)."""
    recs=[]; i=0
    while i+2<len(x):
        L=x[i]
        if i%2==0 and x[i+1]==0x50 and 2<=L<=250 and i+1+L<len(x) and x[i+1+L]==0x00 and (L%2==0 or (i+2+L<len(x) and x[i+2+L]==0x00)):
            seg=x[i+2:i+1+L]
            if all(b>=0x20 for b in seg):
                try:
                    t=seg.decode('cp932')
                    if len(t)>0: recs.append((i,L,seg)); i+=2+L+(L&1); continue
                except UnicodeDecodeError: pass
        i+=1
    return recs
if __name__=='__main__':
    tot=0; uniq={}; per={}
    for p in sorted(glob.glob('./scripts/*.bin')):
        n=os.path.basename(p)[:-4]; x=open(p,'rb').read()
        r=parse_records(x); per[n]=len(r)
        for pos,L,seg in r:
            t=seg.decode('cp932')
            if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]',t): uniq.setdefault(t,[]).append(n); tot+=1
    print('registros com japones:',tot,'| unicos:',len(uniq),'| bytes unicos:',sum(len(t.encode('cp932')) for t in uniq))
    print({k:v for k,v in per.items()})
