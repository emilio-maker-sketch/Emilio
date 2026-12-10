"""Channel's winning thumbnail style (Hypogeum 8.4%, Longyou 7.2%): one immersive warm golden interior, no text."""
import sys
from PIL import Image, ImageEnhance
import numpy as np
src,out=sys.argv[1],sys.argv[2]; W,H=1280,720
im=Image.open(src).convert('RGB'); s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1))
x=(im.width-W)//2; y=(im.height-H)//2; im=im.crop((x,y,x+W,y+H))
a=np.asarray(im).astype(np.float32)/255
lum=a@np.array([0.299,0.587,0.114])
a=np.clip(a*(0.55+0.9*np.clip(lum*2.2,0,1))[...,None],0,1)          # lift shadows into warm light
a=np.clip(a*np.array([1.18,1.0,0.72])+np.array([0.05,0.02,0.0]),0,1)  # golden grade
yy,xx=np.mgrid[0:H,0:W]; v=1-0.45*np.clip(((xx-W/2)/(W*0.62))**2+((yy-H/2)/(H*0.7))**2,0,1)
a=np.clip(a*v[...,None],0,1)
im=Image.fromarray((a*255).astype(np.uint8)); im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.15); im=ImageEnhance.Sharpness(im).enhance(1.3)
im.save(out,quality=94)
