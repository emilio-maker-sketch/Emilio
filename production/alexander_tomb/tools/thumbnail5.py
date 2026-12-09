"""Competitor-style thumbnails: amazed archaeologist + tunnel in dig, red circle + arrow, HIS TOMB?"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import math
W,H=1280,720; F='/home/user/Emilio/production/assets/fonts/InterDisplay-Black.otf'
def make(src,out,circle,text_xy,arrow):
    im=Image.open(src).convert('RGB').resize((W,H)); im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.2)
    d=ImageDraw.Draw(im)
    d.ellipse(circle,outline=(0,0,0),width=22); d.ellipse(circle,outline=(235,25,25),width=13)
    (x0,y0),(x1,y1)=arrow; ang=math.atan2(y1-y0,x1-x0)
    L=lambda r,a:(x1+r*math.cos(ang+a),y1+r*math.sin(ang+a)); head=[(x1+38*math.cos(ang),y1+38*math.sin(ang)),L(40,math.pi/2),L(40,-math.pi/2)]
    d.line([arrow[0],arrow[1]],fill=(0,0,0),width=32); d.polygon([(x+3,y+3) for x,y in head],fill=(0,0,0))
    d.line([arrow[0],arrow[1]],fill=(235,25,25),width=20); d.polygon(head,fill=(235,25,25))
    f=ImageFont.truetype(F,150)
    for i,(t,col) in enumerate((('HIS',(255,255,255)),('TOMB?',(255,214,0)))):
        x,y=text_xy[0],text_xy[1]+i*150
        for dx in range(-9,10,3):
            for dy in range(-9,10,3): d.text((x+dx,y+dy),t,font=f,fill=(0,0,0))
        d.text((x,y),t,font=f,fill=col)
    im.save(out,quality=94)
make('build/thumbgen/t0.png','/home/user/Emilio/delivery/alexander_tomb/thumbnail_histomb_a.jpg',[440,370,760,640],(30,20),((260,470),(420,500)))
make('build/thumbgen/t3.png','/home/user/Emilio/delivery/alexander_tomb/thumbnail_histomb_b.jpg',[290,320,610,600],(30,20),((40,610),(250,560)))
