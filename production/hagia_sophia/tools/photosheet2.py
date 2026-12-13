"""python3 tools/photosheet2.py OUTPREFIX : labelled 4x4 sheets of every build/photos/*.jpg."""
import glob,os,sys
from PIL import Image,ImageDraw
fs=sorted(glob.glob('build/photos/*.jpg')); out=sys.argv[1]
for n in range(0,len(fs),16):
    im=Image.new('RGB',(4*480,4*290),'black'); d=ImageDraw.Draw(im)
    for i,f in enumerate(fs[n:n+16]):
        try: t=Image.open(f).convert('RGB'); t.thumbnail((470,265)); im.paste(t,((i%4)*480+5,(i//4)*290+22))
        except Exception as e: pass
        d.text(((i%4)*480+5,(i//4)*290+4),os.path.basename(f)[:-4],fill='yellow')
    im.save(f'{out}{n//16}.jpg',quality=80)
print((len(fs)+15)//16)
