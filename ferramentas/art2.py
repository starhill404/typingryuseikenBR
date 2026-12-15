from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
SS=4
def sample_style(arr, box):
    """Amostra cores de um rotulo original: preenchimento (topo/meio/base) e contorno."""
    x0,y0,x1,y1=box; reg=arr[y0:y1,x0:x1].reshape(-1,3).astype(int)
    reg=reg[reg.sum(axis=1)>40]
    br=reg.sum(axis=1)
    fill=reg[br>np.percentile(br,55)]; out=reg[(br<np.percentile(br,25))]
    h=y1-y0; cols=[]
    for t in (0.2,0.5,0.8):
        rows=arr[y0+int(h*(t-0.12)):y0+int(h*(t+0.12)),x0:x1].reshape(-1,3).astype(int)
        rows=rows[rows.sum(axis=1)>40]
        if len(rows)==0: rows=reg
        rows=rows[rows.sum(axis=1)>=np.percentile(rows.sum(axis=1),60)]
        cols.append(tuple(int(v) for v in np.median(rows,axis=0)))
    outline=tuple(int(v) for v in np.median(out,axis=0)) if len(out) else (20,20,20)
    return dict(top=cols[0],mid=cols[1],bot=cols[2],outline=outline)
def grad(w,h,st):
    ys=np.linspace(0,1,h)
    top=np.array(st['top'],float);mid=np.array(st['mid'],float);bot=np.array(st['bot'],float)
    col=np.zeros((h,3))
    for i,t in enumerate(ys):
        col[i]=top+(mid-top)*(t*2) if t<0.5 else mid+(bot-mid)*((t-0.5)*2)
    return np.repeat(col[:,None,:],w,axis=1)
def render_box(text,font_path,w,h,st,pad=2,stroke=1.3,size=None):
    """Desenha 'text' ocupando no maximo (w x h) com contorno; fundo preto (cor-chave)."""
    avail_w=w-2*pad-2; avail_h=h-2*pad
    fixed=size is not None
    size=size or 60
    f=ImageFont.truetype(font_path,size*SS); bb=f.getbbox(text,stroke_width=int(stroke*SS))
    while size>6 and not fixed:
        f=ImageFont.truetype(font_path,size*SS)
        bb=f.getbbox(text,stroke_width=int(stroke*SS))
        if (bb[2]-bb[0])/SS<=avail_w and (bb[3]-bb[1])/SS<=avail_h: break
        size-=1
    f=ImageFont.truetype(font_path,size*SS); bb=f.getbbox(text,stroke_width=int(stroke*SS))
    W,H=w*SS,h*SS
    x=(W-(bb[2]-bb[0]))//2-bb[0]; y=(H-(bb[3]-bb[1]))//2-bb[1]
    fillm=Image.new('L',(W,H),0); ImageDraw.Draw(fillm).text((x,y),text,font=f,fill=255)
    outm=Image.new('L',(W,H),0); ImageDraw.Draw(outm).text((x,y),text,font=f,fill=255,stroke_width=int(stroke*SS),stroke_fill=255)
    shm=ImageChops.offset(outm,SS,SS)
    A=lambda m:np.array(m.resize((w,h),Image.LANCZOS),dtype=float)/255
    a_sh,a_out,a_fill=A(shm),A(outm),A(fillm)
    img=np.zeros((h,w,3)); oc=np.array(st['outline'],float)
    img=img*(1-a_sh[...,None])+oc*0.6*a_sh[...,None]
    img=img*(1-a_out[...,None])+oc*a_out[...,None]
    g=grad(w,h,st); img=img*(1-a_fill[...,None])+g*a_fill[...,None]
    img=img.astype(np.uint8); img[img.max(axis=2)<18]=0
    return Image.fromarray(img,'RGB'), size

def fit_size_box(texts,font_path,w,h,pad=2,stroke=1.3):
    best=60
    for t in texts:
        size=60
        while size>6:
            f=ImageFont.truetype(font_path,size*SS); bb=f.getbbox(t,stroke_width=int(stroke*SS))
            if (bb[2]-bb[0])/SS<=w-2*pad-2 and (bb[3]-bb[1])/SS<=h-2*pad: break
            size-=1
        best=min(best,size)
    return best
