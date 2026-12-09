"""Two thumbnails modelled on the owner's examples (Dig It With Raven; Depth of Story)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; FB='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'; FS='/home/user/Emilio/production/assets/fonts/Inter-SemiBold.otf'
def head(height, top=0.17, bot=0.765):
    src=Image.open('build/photos/ref_alex_bust4.jpg').convert('RGB'); w,h=src.size
    c=src.crop((int(w*0.12),int(h*top),int(w*0.92),int(h*bot))); c=c.resize((int(c.width*height/c.height),height))
    a=np.asarray(c).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]
    m=np.where((r>g*1.35)&(r>b*1.3),0,255).astype(np.uint8)
    return c, Image.fromarray(m).filter(ImageFilter.GaussianBlur(2))
def italic_text(txt, size, fill, stroke):
    f=ImageFont.truetype(FB,size); tw=int(f.getlength(txt))+80; th=int(size*1.3)
    lay=Image.new('RGBA',(tw,th),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((40,0),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255))
    return lay.transform(lay.size,Image.AFFINE,(1,0.2,-0.2*th,0,1,0),resample=Image.BICUBIC)
# --- A: Raven style
bg=Image.open('build/gen/s11_foundation.png').convert('RGB'); bg=bg.resize((W,int(bg.height*W/bg.width))); y=(bg.height-H)//2; bg=bg.crop((0,y,W,y+H))
bg=ImageEnhance.Color(bg).enhance(1.25); bg=ImageEnhance.Contrast(bg).enhance(1.1)
im=bg.convert('RGBA')
hd,mk=head(760); hx,hy=-90,H-760+40
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,200),(hx+20,hy+10),mk); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(20))); im.paste(hd,(hx,hy),mk)
t1=italic_text("ALEXANDER'S TOMB",108,(255,255,255,255),7); t2=italic_text('FOUND?',130,(255,255,255,255),8)
for t,(x,y) in ((t1,(W-t1.width+10,18)),(t2,(W-t2.width+10,150))):
    s=Image.new('RGBA',(W,H),(0,0,0,0)); s.paste(t,(x+6,y+8),t); s=s.filter(ImageFilter.GaussianBlur(10))
    im=Image.alpha_composite(im,s); im.paste(t,(x,y),t)
im.convert('RGB').save('/home/user/Emilio/delivery/alexander_tomb/thumbnail_raven_style.jpg',quality=94)
# --- B: Depth of Story style
yy,xx=np.mgrid[0:H,0:W]; base=np.array([233,228,219],np.float32)
g=base*(1-0.12*np.clip(((xx-900)/900)**2+((yy-360)/700)**2,0,1))[...,None]
im=Image.fromarray(g.clip(0,255).astype(np.uint8)).convert('RGBA')
hd,mk=head(700,0.15,0.78); hx,hy=W-hd.width+60,H-700+30
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((60,50,40,110),(hx+30,hy+25),mk); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(30))); im.paste(hd,(hx,hy),mk)
d=ImageDraw.Draw(im); f=ImageFont.truetype(FS,30); txt='ALEXANDRIA  ·  NOVEMBER 2026'
x=90; 
for ch in txt: d.text((x,330),ch,font=f,fill=(30,50,90,255)); x+=f.getlength(ch)+5
f2=ImageFont.truetype(FB,96); d.text((84,385),'HIS TOMB?',font=f2,fill=(30,40,70,255))
im.convert('RGB').save('/home/user/Emilio/delivery/alexander_tomb/thumbnail_clean_style.jpg',quality=94)
