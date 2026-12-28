import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
P='/home/user/Emilio/production/pompeii_pov/build/images/'; F='/home/user/Emilio/production/tollense/world/fonts/'; W,H=1280,720
bg=cv2.imread(P+'aic/volaire.jpg'); h,w=bg.shape[:2]
# crop: the erupting cone and the glow, right part of the painting
cw=int(h*0.9*16/9); x0=int(w*0.0); y0=int(h*0.08); crop=bg[y0:y0+int(cw*9/16), x0:x0+cw]; crop=cv2.resize(crop,(W,H),interpolation=cv2.INTER_CUBIC)
f=crop.astype(np.float32)/255; g=f.mean(2,keepdims=True); f=g+(f-g)*1.25; f=np.clip((f-0.5)*1.15+0.5,0,1)*1.3
yy,xx=np.mgrid[0:H,0:W]; f*=np.clip(1.15-0.7*np.sqrt(((xx-W*0.55)/W)**2+((yy-H*0.45)/H)**2)*1.6,0.3,1)[...,None]
base=Image.fromarray(cv2.cvtColor((np.clip(f,0,1)*255).astype(np.uint8),cv2.COLOR_BGR2RGB)).convert('RGBA')
sh=np.zeros((H,W,4),np.uint8); ramp=np.clip(1-np.arange(W)/(W*0.62),0,1)**1.1; sh[...,3]=(ramp[None,:]*215).astype(np.uint8); base=Image.alpha_composite(base,Image.fromarray(sh,'RGBA'))
# real cast photo, inset bottom right with a red border
c=cv2.imread(P+'aic/sommer_cast.jpg'); ch,cw2=c.shape[:2]; c=c[int(ch*0.25):int(ch*0.85), int(cw2*0.05):int(cw2*0.95)]
c=cv2.cvtColor(cv2.resize(c,(560,int(560*c.shape[0]/c.shape[1]))),cv2.COLOR_BGR2RGB); ci=Image.fromarray(c).convert('RGBA')
x,y=W-ci.width-30,H-ci.height-30; d=ImageDraw.Draw(base); d.rectangle([x-8,y-8,x+ci.width+8,y+ci.height+8],fill=(220,30,30,255)); base.paste(ci,(x,y))
d=ImageDraw.Draw(base)
def txt(xy,s,size,fill,font='InterDisplay-Black.otf',sw=8):
    fo=ImageFont.truetype(F+font,size); d.text(xy,s,font=fo,fill=fill,stroke_width=sw,stroke_fill=(0,0,0)); return d.textbbox(xy,s,font=fo,stroke_width=sw)
txt((40,36),'POV:',70,(255,255,255),'InterDisplay-ExtraBold.otf',6)
txt((40,112),'POMPEII',120,(255,255,255))
txt((40,262),'18 HOURS',150,(255,205,40),sw=9)
txt((46,432),'LEFT',120,(255,255,255))
base.convert('RGB').save(sys.argv[1],quality=92)
