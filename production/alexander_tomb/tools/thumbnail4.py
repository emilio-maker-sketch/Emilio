"""Simple, bright thumbnail: big gold Alexander face + bright dig + one word FOUND? + red circle."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; OUT='/home/user/Emilio/delivery/alexander_tomb/thumbnail_found.jpg'
F=ImageFont.truetype('/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf',230)
bg=Image.open('build/gen/x_dig_trench.png').convert('RGB'); bg=bg.resize((W,int(bg.height*W/bg.width))); y=(bg.height-H)//2; bg=bg.crop((0,y,W,y+H))
bg=ImageEnhance.Brightness(bg).enhance(1.9); bg=ImageEnhance.Contrast(bg).enhance(1.15); bg=ImageEnhance.Color(bg).enhance(1.3)
a=np.asarray(bg).astype(np.float32)/255; a=np.clip(a*np.array([1.12,0.98,0.78]),0,1)
src=Image.open('build/photos/ref_alex_bust4.jpg').convert('RGB'); w,h=src.size
c=src.crop((int(w*0.12),int(h*0.17),int(w*0.92),int(h*0.765))); hh=820; c=c.resize((int(c.width*hh/c.height),hh))
b=np.asarray(c).astype(np.float32)/255; r,g,bb=b[...,0],b[...,1],b[...,2]
m=np.where((r>g*1.35)&(r>bb*1.3),0,255).astype(np.uint8); mk=Image.fromarray(m).filter(ImageFilter.GaussianBlur(3))
lum=b@np.array([0.299,0.587,0.114]); l=np.clip((lum-0.05)*1.45,0,1)**0.9
gold=Image.fromarray((np.stack([l*1.0,l*0.82,l*0.45],-1)*255).clip(0,255).astype(np.uint8))
im=Image.fromarray((a*255).astype(np.uint8)).convert('RGBA')
hx,hy=W-gold.width+170,H-hh+20
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,230),(hx-25,hy+10),mk); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(25)))
im.paste(gold,(hx,hy),mk)
d=ImageDraw.Draw(im)
d.ellipse([90,330,560,640],outline=(0,0,0,200),width=20); d.ellipse([90,330,560,640],outline=(235,30,30,255),width=12)
t='FOUND?'; x,y=40,20
for dx in range(-9,10,3):
    for dy in range(-9,10,3): d.text((x+dx,y+dy),t,font=F,fill=(0,0,0,255))
d.text((x,y),t,font=F,fill=(255,214,0,255))
im.convert('RGB').save(OUT,quality=94)
