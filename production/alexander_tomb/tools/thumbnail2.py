"""Discovery thumbnails: A = night dig + gold head + HIS TOMB?; B = tunnel + ghost face + TUNNEL TO ALEXANDER?"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; OUT='/home/user/Emilio/delivery/alexander_tomb/'
F=ImageFont.truetype('/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf',150)
def gold_head(height):
    src=Image.open('build/photos/ref_alex_bust4.jpg').convert('RGB'); w,h=src.size
    c=src.crop((int(w*0.12),int(h*0.18),int(w*0.92),int(h*0.70))); c=c.resize((int(c.width*height/c.height),height))
    a=np.asarray(c).astype(np.float32)/255; lum=a@np.array([0.299,0.587,0.114])
    xs=np.linspace(0.35,1.25,a.shape[1])[None,:]  # lit from the left (from the pit)
    l=np.clip(np.clip((lum-0.08)*1.35,0,1)*xs,0,1)**1.1
    g=np.stack([l*1.02,l*0.80,l*0.45],-1)
    r,gg,b=a[...,0],a[...,1],a[...,2]; m=np.where((r>gg*1.35)&(r>b*1.3),0,255).astype(np.uint8)
    m=np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
    return g,m
def text(img,lines,x0):
    for t,y,col,size in lines:
        f=F.font_variant(size=size)
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x0+6,y+6),t,font=f,fill=(0,0,0,230))
        img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(img).text((x0,y),t,font=f,fill=col)
    return img
def fit(path,dark=1.0):
    im=Image.open(path).convert('RGB'); im=im.resize((W,int(im.height*W/im.width))); y=(im.height-H)//2
    return ImageEnhance.Brightness(im.crop((0,y,W,y+H))).enhance(dark)
# ---- A
bg=np.asarray(fit('build/gen/x_dig_trench.png',1.15)).astype(np.float32)/255
g,m=gold_head(760); x0=W-g.shape[1]+120; sub=g[20:20+H,:W-x0]; mm=m[20:20+H,:W-x0][...,None]
yy,xx=np.mgrid[0:H,0:W]; bg=bg*(1-0.6*np.clip((xx-500)/500,0,1))[...,None]   # fade right side to dark
bg[:,x0:]=bg[:,x0:]*(1-mm)+sub*mm
img=Image.fromarray((np.clip(bg,0,1)*255).astype(np.uint8)).convert('RGBA')
img=text(img,[('HIS',40,(255,255,255,255),170),('TOMB?',200,(255,196,70,255),170)],50)
d=ImageDraw.Draw(img); Y=(255,214,0,255)
import math
p0,p1=(240,410),(335,575); ang=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); tip=(p1[0]+50*math.cos(ang),p1[1]+50*math.sin(ang))
L=lambda r,a:(p1[0]+r*math.cos(ang+a),p1[1]+r*math.sin(ang+a))
head=[tip,L(42,math.pi/2),L(42,-math.pi/2)]
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh); ds.line([p0,p1],fill=(0,0,0,230),width=30); ds.polygon(head,fill=(0,0,0,230))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(6))); d=ImageDraw.Draw(img)
d.line([p0,p1],fill=Y,width=22); d.polygon(head,fill=Y)
img.convert('RGB').save(OUT+'thumbnail_dig.jpg',quality=94)
# ---- B
bg=np.asarray(fit('build/gen/x_tunnel.png',0.9)).astype(np.float32)/255
cx,cy=640,330; d2=((xx-cx)/260)**2+((yy-cy)/220)**2
glow=np.exp(-d2*1.6)[...,None]*np.array([1.0,0.72,0.3])*0.55; bg=np.clip(bg+glow,0,1)
bg*=(1-0.6*np.clip(((xx-640)/700)**2+((yy-360)/420)**2-0.25,0,1))[...,None]
g,m=gold_head(300); hh,ww=m.shape; gx,gy=cx-ww//2+40,cy-hh//2+40
qy,qx=np.mgrid[0:hh,0:ww]; m=m*np.clip(1.25-(((qx-ww*0.55)/(ww*0.42))**2+((qy-hh*0.48)/(hh*0.5))**2),0,1)
reg=bg[gy:gy+hh,gx:gx+ww]; a=(m*0.45)[...,None]; bg[gy:gy+hh,gx:gx+ww]=reg*(1-a)+np.maximum(reg,g)*a
img=Image.fromarray((np.clip(bg,0,1)*255).astype(np.uint8)).convert('RGBA')
img=text(img,[('THE TUNNEL',470,(255,255,255,255),92),('TO ALEXANDER?',565,(255,196,70,255),118)],50)
img.convert('RGB').save(OUT+'thumbnail_tunnel.jpg',quality=94)
