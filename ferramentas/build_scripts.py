import sys,struct,subprocess,os,tempfile; sys.path.insert(0,'.'); sys.path.insert(0,'.')
from ls10 import container, decompress
from script_tool import parse_records
ENC='./ls10enc'
def pack_container(blocks):
    pos=4+8*len(blocks); table=b''; body=b''
    for b in blocks:
        pad=(-pos)%4; body+=b'\0'*pad; pos+=pad; table+=struct.pack('<II',pos,len(b)); body+=b; pos+=len(b)
    out=struct.pack('<I',len(blocks))+table+body
    return out+b'\0'*((-len(out))%4)
def apply_script(x, new_texts):
    recs=parse_records(x); assert len(recs)>=len([t for t in new_texts if t is not None]) 
    out=bytearray(x)
    for (pos,L,seg),nt in reversed(list(zip(recs,new_texts))):
        if nt is None: continue
        b=nt.encode('cp932'); assert len(b)<=253,(len(b),nt)
        n=len(b)+1                                   # texto + NUL
        new=bytes([n,0x50])+b+b'\0'+(b'\0' if n&1 else b'')   # alinhado em palavras de 16 bits
        out[pos:pos+2+L+(L&1)]=new
    return bytes(out)
def build_file(data, fn, SC):
    """data: bytes de um .bin container; troca os scripts LS10 que tiverem traducao em SC"""
    ents=container(data); blocks=[]
    for ei,(o,s) in enumerate(ents):
        blk=data[o:o+s]; name=f'{fn}_{ei}'
        if blk[:4]==b'LS10' and name in SC:
            raw,_=decompress(blk); x=bytes(b^0xff for b in raw)
            nx=apply_script(x,SC[name]); y=bytes(b^0xff for b in nx)
            with tempfile.TemporaryDirectory() as td:
                open(td+'/a','wb').write(y); subprocess.check_call([ENC,td+'/a',td+'/b']); blk=open(td+'/b','rb').read()
        blocks.append(blk)
    return pack_container(blocks)
