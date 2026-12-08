"""Thumbnail: real marble head of Alexander (Istanbul Archaeology Museum, Commons), gold key light, crack across the nose, WHERE IS HE?"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, random, math
W,H=1280,720
src=Image.open('build/photos/ref_alex_bust4.jpg').convert('RGB')
w,h=src.size; crop=src.crop((int(w*0.12),int(h*0.18),int(w*0.92),int(h*0.70)))
crop=crop.resize((int(crop.width*720/crop.height*1.05),int(720*1.05)))
a=np.asarray(crop).astype(np.float32)/255; lum=a@np.array([0.299,0.587,0.114])
xs=np.linspace(1.25,0.35,a.shape[1])[None,:]; l=np.clip(np.clip((lum-0.08)*1.35,0,1)*xs,0,1)**1.1
gold=np.stack([l*1.02,l*0.80,l*0.45],-1)
r,g,b=a[...,0],a[...,1],a[...,2]; mask=np.where((r>g*1.35)&(r>b*1.3),0,255).astype(np.uint8)
mask=np.asarray(Image.fromarray(mask).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
cv=np.zeros((H,W,3),np.float32); cv[:]=np.array([8,7,10])/255
x0=W-gold.shape[1]+60; y0=-20; sub=gold[-y0:-y0+H,:W-x0]; m=mask[-y0:-y0+H,:W-x0][...,None]
cv[:,x0:]=cv[:,x0:]*(1-m)+sub*m
yy,xx=np.mgrid[0:H,0:W]; cv*=(1-0.55*np.clip(((xx-900)/700)**2+((yy-360)/500)**2-0.3,0,1))[...,None]
img=Image.fromarray((np.clip(cv,0,1)*255).astype(np.uint8)).convert('RGBA')
# natural fissure: random walk across the bridge of the nose, tapering
random.seed(5); pts=[(712,436)]; ang=0.42
while pts[-1][0]<842:
    ang+=random.uniform(-0.35,0.35); ang=max(0.1,min(0.8,ang)); x,y=pts[-1]; s=random.uniform(5,9); pts.append((x+s*math.cos(ang),y+s*math.sin(ang)))
d=ImageDraw.Draw(img)
n=len(pts)
for i in range(n-1):
    wdt=max(1,int(7*math.sin(math.pi*(i+0.5)/n)))
    d.line([(pts[i][0],pts[i][1]+1.5),(pts[i+1][0],pts[i+1][1]+1.5)],fill=(255,232,170,200),width=max(1,wdt-2))
    d.line([pts[i],pts[i+1]],fill=(30,16,6,255),width=wdt)
for i in (n//3, 2*n//3):
    x,y=pts[i]; q=[(x,y)]
    for _ in range(4): q.append((q[-1][0]+random.uniform(-3,3),q[-1][1]+random.uniform(3,6)))
    d.line(q,fill=(30,16,6,255),width=2)
F='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'; f1=ImageFont.truetype(F,150)
for t,y,col in [('WHERE',150,(255,255,255,255)),('IS HE?',310,(255,196,70,255))]:
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((62,y+6),t,font=f1,fill=(0,0,0,220)); img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(img).text((56,y),t,font=f1,fill=col)
ImageDraw.Draw(img).rectangle([60,488,300,496],fill=(255,196,70,255))
img.convert('RGB').save('/home/user/Emilio/delivery/alexander_tomb/thumbnail.jpg',quality=94)
img.convert('RGB').crop((620,330,920,560)).resize((600,460)).save('/tmp/claude-0/-home-user-Emilio/67ec79ed-16a1-5f80-9506-8610db2238f5/scratchpad/th_crack.png')
