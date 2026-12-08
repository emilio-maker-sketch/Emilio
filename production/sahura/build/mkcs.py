import json,os,subprocess,time,urllib.parse
from PIL import Image,ImageDraw
C=json.load(open('build/photo_cands.json')); items=[]
for k,v in C.items():
    for i,c in enumerate(v[:4]):
        f=f'build/ct/{k}__{i}.jpg'
        if not os.path.exists(f):
            u='https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(c['title'][5:])+'?width=330'
            subprocess.run(['curl','-sL','-m','30','-A','AWFdoc/1.0 (documentary research)','-o',f,u]); time.sleep(1.2)
        items.append((f,f'{k}:{i} {c["title"][5:45]}'))
per=20
for n in range(0,len(items),per):
    sh=Image.new('RGB',(5*330,4*250),'black'); d=ImageDraw.Draw(sh)
    for j,(f,lab) in enumerate(items[n:n+per]):
        x,y=(j%5)*330,(j//5)*250
        try: im=Image.open(f).convert('RGB'); im.thumbnail((330,225)); sh.paste(im,(x,y))
        except Exception: pass
        d.rectangle([x,y+225,x+330,y+250],fill='black'); d.text((x+3,y+228),lab,fill='yellow')
    sh.save(f'build/cs/s{n//per:02d}.jpg',quality=80)
print(len(items))
