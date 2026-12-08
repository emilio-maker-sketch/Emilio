"""Split thumbnail: STOLEN 323 BC (carriage, warm) | FOUND? 2026 (aerial foundations, cool, red outline) + real head on the split."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; OUT='/home/user/Emilio/delivery/alexander_tomb/thumbnail_split.jpg'
F='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'; font=lambda s:ImageFont.truetype(F,s)
def cover(p,w,h,fx=0.5,fy=0.5,zoom=1.0):
    im=Image.open(p).convert('RGB'); s=max(w/im.width,h/im.height)*zoom; im=im.resize((int(im.width*s),int(im.height*s)))
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
L=np.asarray(cover('build/gen/h_turn_south.png',W,H,0.25,0.5,1.25)).astype(np.float32)/255
L=np.clip(L*np.array([1.08,0.95,0.78])*1.05,0,1)
R=np.asarray(cover('build/gen/s11_foundation.png',W,H,0.55,0.45,1.15)).astype(np.float32)/255
lum=R@np.array([0.3,0.59,0.11]); R=np.clip(np.stack([lum*0.75,lum*0.92,lum*1.1],-1)*1.05,0,1)
yy,xx=np.mgrid[0:H,0:W]; split=560+ (H-yy)*0.18   # slanted divider
m=(xx>split)[...,None]; img=np.where(m,R,L)
img*= (1-0.45*np.clip(((xx-640)/760)**2+((yy-360)/430)**2-0.35,0,1))[...,None]
im=Image.fromarray((img*255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
d.line([(560+H*0.18,0),(560,H)],fill=(255,255,255,255),width=8)
# red outline on the foundation (find bright square region roughly from image)
box=[905,250,1215,520]; 
pass
# head (real Istanbul portrait) on the split
src=Image.open('build/photos/ref_alex_bust4.jpg').convert('RGB'); w,h=src.size
c=src.crop((int(w*0.12),int(h*0.18),int(w*0.92),int(h*0.78))); hh=560; c=c.resize((int(c.width*hh/c.height),hh))
a=np.asarray(c).astype(np.float32)/255; r,g,b=a[...,0],a[...,1],a[...,2]
mask=np.where((r>g*1.35)&(r>b*1.3),0,255).astype(np.uint8); fade=np.clip((hh-np.arange(hh))/(hh*0.16),0,1)[:,None]; mask=(mask*fade).astype(np.uint8); mk=Image.fromarray(mask).filter(ImageFilter.GaussianBlur(3))
lu=a@np.array([0.299,0.587,0.114]); l=np.clip((lu-0.05)*1.3,0,1); head=Image.fromarray((np.stack([l,l*0.93,l*0.85],-1)*255).astype(np.uint8))
hx,hy=600-head.width//2,H-hh-10
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,200),(hx+10,hy+10),mk); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(18)))
im.paste(head,(hx,hy),mk)
def txt(t,xy,size,col,anchor='la'):
    global im
    f=font(size); s=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(s).text((xy[0]+6,xy[1]+6),t,font=f,fill=(0,0,0,235),anchor=anchor)
    im=Image.alpha_composite(im,s.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(im).text(xy,t,font=f,fill=col,anchor=anchor)
txt('STOLEN',(40,30),128,(255,255,255,255)); txt('323 BC',(46,165),62,(255,200,90,255))
txt('FOUND?',(1250,30),128,(235,35,35,255),'ra'); txt('2026',(1244,165),62,(255,255,255,255),'ra')
im.convert('RGB').save(OUT,quality=94)
