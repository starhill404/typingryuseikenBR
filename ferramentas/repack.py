import struct,subprocess,sys
sys.path.insert(0,'.')
from ls10 import container, decompress
def build(pack_path, replace):
    """replace: {indice: caminho .bmp}. Reempacota mantendo os demais blocos intactos."""
    d=open(pack_path,'rb').read(); ents=container(d); blocks=[]
    for i,(o,s) in enumerate(ents):
        if i in replace:
            subprocess.check_call(['./ls10enc',replace[i],'/tmp/_blk.ls10'])
            blocks.append(open('/tmp/_blk.ls10','rb').read())
        else: blocks.append(d[o:o+s])
    n=len(blocks); pos=4+8*n; table=b''; body=b''
    for b in blocks:
        pad=(-pos)%4; body+=b'\0'*pad; pos+=pad
        table+=struct.pack('<II',pos,len(b)); body+=b; pos+=len(b)
    out=struct.pack('<I',n)+table+body
    return out+b'\0'*((-len(out))%4)
if __name__=='__main__':
    src='./jogo_original/tx.bin'
    orig=open(src,'rb').read()
    print('roundtrip sem trocas:', 'IDENTICO' if build(src,{})==orig else 'DIFERENTE')
    new=build(src,{1:'./tx01_pt.bmp'})
    # valida: redecodifica o bloco 1 e compara com o BMP novo; demais iguais
    ents=container(new); oe=container(orig)
    ok=all(new[o:o+s]==orig[a:a+b] for i,((o,s),(a,b)) in enumerate(zip(ents,oe)) if i!=1)
    out,_=decompress(new[ents[1][0]:ents[1][0]+ents[1][1]])
    print('outros blocos intactos:',ok,'| bloco 1 decodifica para o BMP novo:',out==open('./tx01_pt.bmp','rb').read())
    import os; os.makedirs('./pkg2/grap',exist_ok=True)
    open('./pkg2/grap/tx.bin','wb').write(new)
    print(len(orig),'->',len(new))
