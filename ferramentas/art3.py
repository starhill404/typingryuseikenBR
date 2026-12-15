from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
import numpy as np, cv2
SS=4
FONT='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def grad(h,top,mid,bot):
    g=np.zeros((h,3))
    for y in range(h):
        t=y/max(1,h-1)
        g[y]=np.array(top)+(np.array(mid)-np.array(top))*t*2 if t<0.5 else np.array(mid)+(np.array(bot)-np.array(mid))*(t-0.5)*2
    return g
def fit(text,w,h,stroke=1.6,font=FONT,maxsize=60):
    size=maxsize
    while size>6:
        f=ImageFont.truetype(font,size*SS); bb=f.getbbox(text,stroke_width=int(stroke*SS))
        if (bb[2]-bb[0])/SS<=w and (bb[3]-bb[1])/SS<=h: return size
        size-=1
    return 6
def composite_text(base, text, box, st, size=None, align='left', stroke=1.6, shadow=True, font=FONT):
    """Desenha 'text' dentro de box=(x0,y0,x1,y1) sobre a imagem PIL 'base' (fundo preservado)."""
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    size=size or fit(text,w-2,h-2,stroke,font)
    f=ImageFont.truetype(font,size*SS); bb=f.getbbox(text,stroke_width=int(stroke*SS))
    W,H=w*SS,h*SS
    tw=bb[2]-bb[0]
    x={'left':2*SS,'center':(W-tw)//2,'right':W-tw-2*SS}[align]-bb[0]
    y=(H-(bb[3]-bb[1]))//2-bb[1]
    fm=Image.new('L',(W,H),0); ImageDraw.Draw(fm).text((x,y),text,font=f,fill=255)
    om=Image.new('L',(W,H),0); ImageDraw.Draw(om).text((x,y),text,font=f,fill=255,stroke_width=int(stroke*SS),stroke_fill=255)
    A=lambda m:np.array(m.resize((w,h),Image.LANCZOS),dtype=float)/255
    a_f,a_o=A(fm),A(om)
    a_s=np.array(ImageChops.offset(om,SS,SS).resize((w,h),Image.LANCZOS),dtype=float)/255 if shadow else 0*a_o
    reg=np.array(base.crop((x0,y0,x1,y1))).astype(float)
    reg=reg*(1-0.35*a_s[...,None])+np.array(st['outline'],float)*0.35*a_s[...,None]
    reg=reg*(1-a_o[...,None])+np.array(st['outline'],float)*a_o[...,None]
    g=grad(h,st['top'],st['mid'],st['bot'])[:,None,:]
    reg=reg*(1-a_f[...,None])+g*a_f[...,None]
    base.paste(Image.fromarray(np.clip(reg,0,255).astype(np.uint8)),(x0,y0))
    return size
def erase(base_arr, mask, radius=4, noise=4.0, seed=3):
    m=cv2.dilate(mask.astype(np.uint8),np.ones((5,5),np.uint8))
    out=cv2.inpaint(base_arr.astype(np.uint8),m*255,radius,cv2.INPAINT_TELEA)
    rng=np.random.RandomState(seed)
    n=rng.normal(0,noise,out.shape[:2])[...,None]
    out=np.where(m[...,None]>0,np.clip(out+n,0,255),out).astype(np.uint8)
    return out
BLUE=dict(top=(165,205,255),mid=(70,120,235),bot=(25,55,175),outline=(8,14,70))
ORANGE=dict(top=(255,215,90),mid=(255,130,25),bot=(205,55,12),outline=(85,12,10))
GREEN=dict(top=(205,255,165),mid=(95,205,170),bot=(45,130,205),outline=(10,40,90))
