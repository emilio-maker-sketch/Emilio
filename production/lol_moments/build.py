"""Render the countdown. usage: build.py CLIPS WORK OUT.mp4"""
import json,os,sys,subprocess,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
clips,W,final=sys.argv[1:4]; H=os.path.dirname(os.path.abspath(__file__))
E=json.load(open(H+'/edit.json')); V=json.load(open(W+'/voice.json'))
B='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; BI=B.replace('Bold','BoldItalic')
F=lambda s,p=B: ImageFont.truetype(p,s)
GOLD=(255,196,60); WHITE=(255,255,255)
def run(a): 
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: raise SystemExit(' '.join(a)[:600]+'\n'+r.stderr[-1500:])
def grab(f,t,p): run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f'{clips}/{f}','-frames:v','1',p]); return Image.open(p).convert('RGB').resize((1920,1080))
def center(d,y,t,f,fill,sw=5):
    w=d.textlength(t,font=f); d.text(((1920-w)/2,y),t,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0))
def caption(d,t):
    L=textwrap.wrap(t,46); y=1010-62*len(L)
    for l in L: center(d,y,l,F(48),WHITE); y+=62
def blurbox(im,b):
    if b: x,y,w,h=b; im.paste(im.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(16)),(x,y))
    return im
def card(name,im,big,head,who,cap,blur):
    if blur: im=im.filter(ImageFilter.GaussianBlur(18))
    im=ImageEnhance.Brightness(im).enhance(.45 if blur else .6); d=ImageDraw.Draw(im)
    if big: center(d,150,big,F(300,BI),GOLD,10)
    if head:
        s=120
        while d.textlength(head,font=F(s,BI))>1700: s-=6
        center(d,520,head,F(s,BI),WHITE,8)
    if who: center(d,680,who,F(52),(190,150,255),4)
    if not blur:   # solid panel, so baked-in stream subtitles never clash with ours
        o=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(o).rounded_rectangle((360,855,1560,1040),22,fill=(12,10,24,255)); im.paste(o,(0,0),o); d=ImageDraw.Draw(im)
    caption(d,cap); im.save(f'{W}/{name}.png')
X=['-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','60','-threads','2','-c:a','pcm_s16le','-ar','48000','-ac','2']
def still(name,vo,pad=.55,whoosh=True):
    if os.path.exists(f'{W}/{name}.mkv'): return
    d=V['dur'][vo]+pad
    wh="anoisesrc=d=0.45:c=pink:a=0.5,highpass=f=500,lowpass=f=5000,afade=t=in:d=0.18,afade=t=out:st=0.2:d=0.25,volume=%s"%(.5 if whoosh else 0)
    run(['ffmpeg','-v','error','-y','-loop','1','-framerate','60','-t',str(d),'-i',f'{W}/{name}.png','-i',f'{W}/{vo}.wav','-f','lavfi','-i',wh,
     '-filter_complex',f'[1:a]aresample=48000,loudnorm=I=-15:TP=-2,aresample=48000,adelay=220:all=1,apad[a];[2:a]aresample=48000[b];[a][b]amix=inputs=2:normalize=0:duration=first,atrim=0:{d}[o]','-map','0:v','-map','[o]',*X,'-t',str(d),f'{W}/{name}.mkv'])
def play(s):
    if os.path.exists(f"{W}/{s['n']}_clip.mkv"): return   # delete a piece to re-render it
    n,t0,t1=s['n'],s['in'],s['out']; d=t1-t0
    im=Image.new('RGBA',(620,54),(0,0,0,0)); g=ImageDraw.Draw(im); t='twitch.tv/'+s['who'].lower(); w=g.textlength(t,font=F(30))
    g.rounded_rectangle((0,0,w+36,52),14,fill=(70,35,140,215)); g.text((18,9),t,font=F(30),fill=WHITE); im.save(f'{W}/tag{n}.png')
    bl=[(a-.09-t0,b+.07-t0) for a,b,_ in V['bleep'][s['file']] if a<t1 and b>t0]; en='+'.join(f'between(t,{a:.2f},{b:.2f})' for a,b in bl) or '0'
    v='[0:v]setpts=PTS-STARTPTS,fps=60,scale=1920:1080'
    if s.get('blur'): x,y,w,h=s['blur']; v+=f'[m];[m]split[p][q];[q]crop={w}:{h}:{x}:{y},gblur=sigma=16[r];[p][r]overlay={x}:{y}'
    fc=f"{v}[v0];[v0][1:v]overlay=24:170[v];[0:a]asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-17:TP=-2,aresample=48000,asetnsamples=n=240,volume=0:enable='{en}',afade=t=in:d=0.08,afade=t=out:st={d-.15}:d=0.15[c];sine=f=1000:r=48000:d={d},volume=0.12,asetnsamples=n=240,volume=0:enable='not({en})'[s];[c][s]amix=inputs=2:normalize=0:duration=first[a]"
    run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(d),'-i',f"{clips}/{s['file']}",'-i',f'{W}/tag{n}.png','-filter_complex',fc,'-map','[v]','-map','[a]',*X,'-t',str(d),f'{W}/{n}_clip.mkv'])
jobs=[]; order=['open']
f,t=E['open']['bg']; card('open',grab(f,t,W+'/o.png'),'8','LEAGUE MOMENTS','THIS WEEK ON TWITCH',E['open']['text'],True); jobs.append(lambda:still('open','open'))
for s in E['segments']:
    n=s['n']; a=blurbox(grab(s['file'],s['in']+.1,f'{W}/g{n}a.png'),s.get('blur')); b=blurbox(grab(s['file'],s['out']-.05,f'{W}/g{n}b.png'),s.get('blur'))
    card(f'{n}_in',a,f'#{n}',s['head'],s['who'],s['intro'],True); card(f'{n}_out',b,None,None,None,s['outro'],False)
    jobs+=[lambda s=s:play(s),lambda n=n:still(f'{n}_in',f'{n}_in'),lambda n=n:still(f'{n}_out',f'{n}_out',whoosh=False)]; order+=[f'{n}_in',f'{n}_clip',f'{n}_out']
f,t=E['close']['bg']; card('close',grab(f,t,W+'/c.png'),None,"WHAT'S YOUR #1?",'Clips: Thebausffs  /  Caedrel  /  loltyler1  -  Commentary: AI voice',E['close']['text'],True); jobs.append(lambda:still('close','close',1.2)); order.append('close')
with ThreadPoolExecutor(3) as ex: [x.result() for x in [ex.submit(j) for j in jobs]]
open(W+'/list.txt','w').write(''.join(f"file '{W}/{o}.mkv'\n" for o in order))
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+'/list.txt','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart',final])
print('built',final)
