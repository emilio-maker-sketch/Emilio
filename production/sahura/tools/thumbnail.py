"""Thumbnail: WRONG ROOM (ruined chamber) | FOUND (reconstruction of the real chamber)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
W,H=1280,720; F='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'
def cover(p,w,h,fx=0.5,fy=0.5):
    im=Image.open(p).convert('RGB'); s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1))
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
L=np.asarray(cover('build/gen/h_chamber_dark2.png',W,H)).astype(np.float32)/255
lum=L@np.array([0.3,0.59,0.11]); L=np.clip(np.stack([lum*0.8,lum*0.9,lum*1.05],-1)*1.35,0,1)
rc=Image.open('build/gen/h_chamber_recon2.png').convert('RGB'); sc=1.15; rc=rc.resize((int(W*sc),int(H*sc)))
cv=Image.new('RGB',(W,H)); cv.paste(rc,(int(940-rc.width/2),H-rc.height)); R=np.asarray(cv).astype(np.float32)/255; R=np.clip(R*np.array([1.1,0.95,0.7])*1.15,0,1)
yy,xx=np.mgrid[0:H,0:W]; split=600+(H-yy)*0.15; img=np.where((xx>split)[...,None],R,L)
im=Image.fromarray((img*255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
d.line([(600+H*0.15,0),(600,H)],fill=(255,255,255,255),width=8)
def txt(t,xy,size,col,anchor='la'):
    global im
    f=ImageFont.truetype(F,size); s=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(s).text((xy[0]+6,xy[1]+6),t,font=f,fill=(0,0,0,235),anchor=anchor)
    im=Image.alpha_composite(im,s.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(im).text(xy,t,font=f,fill=col,anchor=anchor)
txt('WRONG',(40,40),130,(255,255,255,255)); txt('ROOM',(40,170),130,(235,35,35,255)); txt('190 YEARS',(46,310),56,(255,255,255,255))
txt('FOUND',(1245,40),130,(255,196,70,255),'ra'); txt('THE REAL ONE',(1240,180),54,(255,255,255,255),'ra')
im.convert('RGB').save('/home/user/Emilio/delivery/sahura/thumbnail.jpg',quality=94)
