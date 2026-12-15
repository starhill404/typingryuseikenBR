import sys; sys.path.insert(0,'.')
from art3 import *
def composite_italic(base, text, box, st, shear=0.25, size=None, stroke=1.6, align='center', font=FONT):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    size=size or fit(text,w-int(shear*h)-4,h-2,stroke,font,60)
    f=ImageFont.truetype(font,size*SS); bb=f.getbbox(text,stroke_width=int(stroke*SS)); W,H=w*SS,h*SS
    tw=bb[2]-bb[0]; x={'left':2*SS,'center':(W-tw)//2,'right':W-tw-2*SS}[align]-bb[0]; y=(H-(bb[3]-bb[1]))//2-bb[1]
    fm=Image.new('L',(W,H),0); ImageDraw.Draw(fm).text((x,y),text,font=f,fill=255)
    om=Image.new('L',(W,H),0); ImageDraw.Draw(om).text((x,y),text,font=f,fill=255,stroke_width=int(stroke*SS),stroke_fill=255)
    sh=shear; tr=(1,sh,-sh*H/2,0,1,0)       # cisalhamento horizontal em torno do centro
    fm=fm.transform((W,H),Image.AFFINE,tr,Image.BICUBIC); om=om.transform((W,H),Image.AFFINE,tr,Image.BICUBIC)
    A=lambda m:np.array(m.resize((w,h),Image.LANCZOS),dtype=float)/255
    a_f,a_o=A(fm),A(om); a_s=np.array(ImageChops.offset(om,2*SS,2*SS).resize((w,h),Image.LANCZOS),dtype=float)/255
    reg=np.array(base.crop((x0,y0,x1,y1))).astype(float)
    reg=reg*(1-0.45*a_s[...,None])+np.array(st['outline'],float)*0.45*a_s[...,None]
    reg=reg*(1-a_o[...,None])+np.array(st['outline'],float)*a_o[...,None]
    g=grad(h,st['top'],st['mid'],st['bot'])[:,None,:]; reg=reg*(1-a_f[...,None])+g*a_f[...,None]
    base.paste(Image.fromarray(np.clip(reg,0,255).astype(np.uint8)),(x0,y0))
