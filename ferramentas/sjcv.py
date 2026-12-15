import struct
EXE=open('./jogo_original/seiya.exe','rb').read()
KANA_OFF=0x462ec   # tabela de 0x79 entradas x 4 bytes (VA 0x4462ec)
def kana_char(i):
    w=struct.unpack('<H',EXE[KANA_OFF+i*4:KANA_OFF+i*4+2])[0]
    return bytes([w>>8, w&0xff])
def entries(d):
    n=struct.unpack('<I',d[:4])[0]
    return [struct.unpack('<II',d[4+8*i:12+8*i]) for i in range(n)]
def parse_sjcv(blk):
    assert blk[:4]==b'SJCV'
    count=blk[4]; key=blk[6]
    tab=[ (struct.unpack('<H',blk[8+2*i:10+2*i])[0]^(key<<8|key)) for i in range(count)]
    base=8+2*count
    out=[]
    for off in tab:
        p=base+off
        L=((blk[p]^key)-1)&0xff; p+=1
        disp=bytes(b^key for b in blk[p:p+L]); p+=L
        M=((blk[p]^key)-1)&0xff; p+=1
        codes=[((blk[p+j]^key)-1)&0xff for j in range(M)]
        out.append((disp,codes,p+M))
    return count,key,tab,out
if __name__=='__main__':
    import sys
    fn=sys.argv[1]; ei=int(sys.argv[2])
    d=open(f'./jogo_original/{fn}.bin','rb').read()
    o,s=entries(d)[ei]
    blk=d[o:o+s]
    count,key,tab,out=parse_sjcv(blk)
    print('count',count,'key',hex(key),'offsets',tab[:6])
    for i,(disp,codes,end) in enumerate(out[:12]):
        try: t=disp.decode('cp932')
        except Exception as e: t=repr(disp)
        k=b''.join(kana_char(c) if c<0x79 else b'??' for c in codes)
        try: k=k.decode('cp932')
        except: k=repr(k)
        print(i,repr(t),'|',k)
