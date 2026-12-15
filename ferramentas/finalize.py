import struct, io
from PIL import Image
import numpy as np
def finalize(orig_bytes, rgb_img, keep_key=True, protect_key=True, max_index=256, warm_guard=False):
    """Gera um BMP no MESMO formato do original (24bpp ou 8bpp com a paleta original) e mesmo tamanho."""
    bpp=struct.unpack('<H',orig_bytes[28:30])[0]; w,h=struct.unpack('<ii',orig_bytes[18:26]); off=struct.unpack('<I',orig_bytes[10:14])[0]
    rgb_img=rgb_img.convert('RGB'); assert rgb_img.size==(w,abs(h))
    if bpp==24:
        buf=io.BytesIO(); rgb_img.save(buf,'BMP'); pb=buf.getvalue(); body=pb[struct.unpack('<I',pb[10:14])[0]:]
        head=orig_bytes[:off]; out=head+body; out+=orig_bytes[len(out):]          # preserva bytes extras do final
    else:
        pal=np.frombuffer(orig_bytes[54:off],dtype=np.uint8).reshape(-1,4)[:,:3][:,::-1]   # BGR(A) -> RGB
        P=np.array(rgb_img).astype(int).reshape(-1,3)
        # indice da cor mais proxima da paleta original
        # indice 'chave' (fundo transparente) = cor do pixel (500,400) no original; so quem ja era chave continua chave
        h0=abs(h); orig_idx=np.frombuffer(orig_bytes[off:off+w*h0],dtype=np.uint8).reshape(h0,w)[::-1].reshape(-1)
        key=int(orig_idx[400*w+500]); keyrgb=pal[key].astype(int)
        was_key=(orig_idx==key)
        same_as_key=((pal.astype(int)-keyrgb)**2).sum(axis=1)==0           # indices com a mesma cor da chave
        idx=np.empty(len(P),dtype=np.uint8)
        for i in range(0,len(P),20000):
            d=((P[i:i+20000,None,:]-pal[None,:,:].astype(int))**2).sum(axis=2)
            d[:,max_index:]=10**9
            if warm_guard:
                warm_px=(P[i:i+20000,0]>=P[i:i+20000,2])                       # pixel quente (pedra)
                blue_pal=(pal[:,2].astype(int)>pal[:,0].astype(int)+8)          # entrada de paleta azulada
                d[np.ix_(warm_px,blue_pal)]=10**9
            if protect_key: d[:,same_as_key]=10**9                          # ninguem vira 'chave' por engano
            idx[i:i+20000]=d.argmin(axis=1)
        if protect_key: idx[was_key]=key
        rows=idx.reshape(abs(h),w)[::-1]           # BMP e de baixo para cima
        stride=(w+3)//4*4; body=b''.join(r.tobytes()+b'\0'*(stride-w) for r in rows)
        out=orig_bytes[:off]+body; out+=orig_bytes[len(out):]
    assert len(out)==len(orig_bytes),(len(out),len(orig_bytes))
    return out
