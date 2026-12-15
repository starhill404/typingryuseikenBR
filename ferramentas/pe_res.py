import struct,sys
def load(p):
    d=open(p,'rb').read(); pe=struct.unpack('<I',d[0x3c:0x40])[0]
    nsec=struct.unpack('<H',d[pe+6:pe+8])[0]; opt=pe+24; sz=struct.unpack('<H',d[pe+20:pe+22])[0]
    secs=[]; so=opt+sz
    for i in range(nsec):
        n,vs,va,rs,ro=struct.unpack('<8sIIII',d[so+40*i:so+40*i+24]); secs.append((n.rstrip(b'\0').decode(),va,vs,ro,rs))
    rva_rsrc,size_rsrc=struct.unpack('<II',d[opt+96+16:opt+96+24])
    return d,secs,rva_rsrc,size_rsrc,pe,opt
def rva2off(secs,rva):
    for n,va,vs,ro,rs in secs:
        if va<=rva<va+max(vs,rs): return ro+rva-va
    raise ValueError(hex(rva))
def walk(d,secs,rva_rsrc):
    base=rva2off(secs,rva_rsrc); out=[]
    def dirents(off):
        nn,ni=struct.unpack('<HH',d[off+12:off+16]); ents=[]
        for i in range(nn+ni):
            nm,ofs=struct.unpack('<II',d[off+16+8*i:off+24+8*i]); ents.append((nm,ofs))
        return ents
    def name(nm):
        if nm&0x80000000:
            o=base+(nm&0x7fffffff); l=struct.unpack('<H',d[o:o+2])[0]; return d[o+2:o+2+2*l].decode('utf-16le')
        return nm
    for tnm,tofs in dirents(base):
        t=name(tnm)
        for inm,iofs in dirents(base+(tofs&0x7fffffff)):
            i=name(inm)
            for lnm,lofs in dirents(base+(iofs&0x7fffffff)):
                eo=base+lofs; dr,sz,cp,_=struct.unpack('<IIII',d[eo:eo+16])
                out.append((t,i,lnm,rva2off(secs,dr),sz,dr,eo))
    return out
if __name__=='__main__':
    d,secs,r,s,pe,opt=load(sys.argv[1]); print('rsrc rva',hex(r),hex(s))
    for t,i,l,off,sz,dr,eo in walk(d,secs,r): print('tipo',t,'id',i,'lang',hex(l),'off',hex(off),'tam',sz)
