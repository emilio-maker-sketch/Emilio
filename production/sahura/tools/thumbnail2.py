"""Owner's chosen style: real face left, site behind, two lines of heavy white slanted text."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; FB='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'
bg=Image.open('build/gen/h_chamber_dark2.png').convert('RGB'); bg=bg.resize((W,int(bg.height*W/bg.width))); y=(bg.height-H)//2; bg=bg.crop((0,y,W,y+H))
bg=ImageEnhance.Brightness(bg).enhance(1.6); bg=ImageEnhance.Contrast(bg).enhance(1.15); bg=ImageEnhance.Color(bg).enhance(1.3)
a=np.asarray(bg).astype(np.float32); a=np.clip(a*np.array([1.12,1.0,0.82]),0,255)
im=Image.fromarray(a.astype(np.uint8)).convert('RGBA')
f=Image.open('build/photos/ref_sahure_face.jpg').convert('RGB'); fw,fh=f.size
f=f.crop((int(fw*0.08),int(fh*0.0),int(fw*0.92),int(fh*0.85))); fh2=760; f=f.resize((int(f.width*fh2/f.height),fh2))
f=ImageEnhance.Contrast(f).enhance(1.15)
m=Image.new('L',f.size,0); ImageDraw.Draw(m).ellipse([int(f.width*0.06),int(f.height*0.02),int(f.width*0.94),int(f.height*1.15)],fill=255); m=m.filter(ImageFilter.GaussianBlur(28))
im.paste(f,(-30,H-fh2+60),m)
def italic(txt,size,stroke):
    fo=ImageFont.truetype(FB,size); tw=int(fo.getlength(txt))+80; th=int(size*1.3)
    l=Image.new('RGBA',(tw,th),(0,0,0,0)); ImageDraw.Draw(l).text((40,0),txt,font=fo,fill=(255,255,255,255),stroke_width=stroke,stroke_fill=(0,0,0,255))
    return l.transform(l.size,Image.AFFINE,(1,0.2,-0.2*th,0,1,0),resample=Image.BICUBIC)
for t,yy in ((italic("PHARAOH'S HIDDEN",100,7),18),(italic('CHAMBER FOUND',122,8),140)):
    x=W-t.width+10; s=Image.new('RGBA',(W,H),(0,0,0,0)); s.paste(t,(x+6,yy+8),t); im=Image.alpha_composite(im,s.filter(ImageFilter.GaussianBlur(10))); im.paste(t,(x,yy),t)
im.convert('RGB').save('/home/user/Emilio/delivery/sahura/thumbnail.jpg',quality=94)
