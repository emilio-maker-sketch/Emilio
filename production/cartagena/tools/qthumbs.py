"""Thumbnails (330 px) of the top 4 candidates per query in build/photo_cands.json, then labelled sheets build/cand_sheets/q_NN.jpg (6 queries x 4)."""
import json,os,subprocess,time,urllib.parse
from PIL import Image,ImageDraw
C=json.load(open('build/photo_cands.json')); T='build/cand_thumbs'; S='build/cand_sheets'; os.makedirs(T,exist_ok=True); os.makedirs(S,exist_ok=True)
keys=[k for k in C if C[k]]
for k in keys:
    for i,c in enumerate(C[k][:4]):
        f=f'{T}/{k}__{i}.jpg'
        if os.path.exists(f) and os.path.getsize(f)>1000: continue
        u='https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(c['title'][5:])+'?width=330'
        subprocess.run(['curl','-sL','-m','40','-A','AWFdoc/1.0 (documentary research)','-o',f,u]); time.sleep(1.2)
for n in range(0,len(keys),6):
    im=Image.new('RGB',(4*340,6*250),'black'); d=ImageDraw.Draw(im)
    for r,k in enumerate(keys[n:n+6]):
        for i,c in enumerate(C[k][:4]):
            try: t=Image.open(f'{T}/{k}__{i}.jpg').convert('RGB'); t.thumbnail((330,215)); im.paste(t,(i*340+5,r*250+30))
            except Exception: pass
            d.text((i*340+5,r*250+5),f'{k}#{i} {c["title"][5:40]}',fill='yellow')
    im.save(f'{S}/q_{n//6:02d}.jpg',quality=80)
print('sheets',(len(keys)+5)//6)
