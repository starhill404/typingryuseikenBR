import struct
def decompress(blk):
    assert blk[:4]==b'LS10'
    size=struct.unpack('<I',blk[4:8])[0]
    buf=bytearray(i&0xff for i in range(0x1012)); wp=0
    def put(b):
        nonlocal wp
        for k,x in enumerate(b): buf[wp+k]=x
        wp+=len(b)
        if wp>=0x1000: wp=0
    out=bytearray(); s=8; flags=0; mask=0
    n=len(blk)
    while len(out)<size and s<n:
        if mask==0:
            flags=blk[s]; s+=1; mask=1
        if flags&1:
            b1=blk[s]; b2=blk[s+1]; s+=2
            pos=b1|((b2&0xf0)<<4); ln=(b2&0xf)+3
            tmp=bytes(buf[pos+k] for k in range(ln))
            out+=tmp; put(tmp)
        else:
            b=blk[s]; s+=1
            out.append(b); put(bytes([b]))
        flags>>=1; mask=(mask<<1)&0xff
    return bytes(out[:size]), s
def container(d):
    n=struct.unpack('<I',d[:4])[0]
    return [struct.unpack('<II',d[4+8*i:12+8*i]) for i in range(n)]
