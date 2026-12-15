"""Empacota os .bin do jogo com textos traduzidos (SJCV / QZSJ). Uso: pack.py <arquivo> <traducoes.json> <saida>"""
import struct,json,sys
from sjcv import entries, parse_sjcv, kana_char

def enc_sjcv(blk, newdisp):
    count,key,tab,out=parse_sjcv(blk)
    assert len(newdisp)==count
    recs=[]
    for (disp,codes,end),nd in zip(out,newdisp):
        nd = disp if nd is None else nd
        assert len(nd)<=254
        r=bytes([(len(nd)+1)&0xff]) + nd + bytes([(len(codes)+1)&0xff]) + bytes(c+1 for c in codes)
        recs.append(bytes(b^key for b in r))
    offs=[];o=0
    for r in recs: offs.append(o); o+=len(r)
    hdr=blk[:8]
    table=b''.join(struct.pack('<H',x^(key<<8|key)) for x in offs)
    return hdr+table+b''.join(recs)

def parse_qzsj(blk):
    count=struct.unpack('<I',blk[4:8])[0]
    tab=[(struct.unpack('<H',blk[8+2*i:10+2*i])[0]^0xffff) for i in range(count)]
    base=8+2*count; txt=[]
    for i in range(count):
        p=base+tab[i]; tot=blk[p]^0xff
        raw=bytes(b^0xff for b in blk[p+1:p+tot]); txt.append(raw[:-1])
    return txt

def enc_qzsj(blk,newtxt):
    old=parse_qzsj(blk); recs=[];offs=[];o=0
    for t,n in zip(old,newtxt):
        n=t if n is None else n
        r=bytes([len(n)+2])+n+b'\x00'
        recs.append(bytes(b^0xff for b in r)); offs.append(o); o+=len(r)
    return blk[:8]+b''.join(struct.pack('<H',x^0xffff) for x in offs)+b''.join(recs)

def build(fn,trans):
    d=open(f'./jogo_original/{fn}.bin','rb').read()
    ents=entries(d); blocks=[]
    for ei,(o,s) in enumerate(ents):
        blk=d[o:o+s]; tag=blk[:4]
        t=trans.get(f'{fn}/{ei}',{})
        if tag==b'SJCV':
            count=blk[4]
            nd=[ (t[str(i)].encode('cp932') if str(i) in t else None) for i in range(count)]
            blk=enc_sjcv(blk,nd)
        elif tag==b'QZSJ':
            count=struct.unpack('<I',blk[4:8])[0]
            nd=[ (t[str(i)].encode('cp932') if str(i) in t else None) for i in range(count)]
            blk=enc_qzsj(blk,nd)
        blocks.append(blk)
    n=len(blocks); pos=4+8*n; out=bytearray(); table=b''
    body=b''
    for b in blocks:
        pad=(-pos)%4
        body+=b'\x00'*pad; pos+=pad
        table+=struct.pack('<II',pos,len(b)); body+=b; pos+=len(b)
    out=struct.pack('<I',n)+table+body
    return out+b'\x00'*((-len(out))%4)

if __name__=='__main__':
    fn,tr,outp=sys.argv[1:4]
    trans=json.load(open(tr)) if tr!='-' else {}
    open(outp,'wb').write(build(fn,trans))
