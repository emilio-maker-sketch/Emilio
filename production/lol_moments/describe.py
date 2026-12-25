"""Write description.txt with chapters and clip credits. usage: describe.py WORK URLS OUT"""
import json,os,string,sys
W,U,O=sys.argv[1:4]; E=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/edit.json')); V=json.load(open(W+'/voice.json'))['dur']
urls=[l.strip() for l in open(U) if l.strip()]; f=lambda t:f'{int(t//60)}:{int(t%60):02d}'
t=V['open']+.55; ch=['0:00 Intro']; cr=[]
for s in E['segments']:
    ch.append(f"{f(t)} #{s['n']} {s['who']}: {string.capwords(s['head']).replace('Hp','HP')}"); t+=V[f"{s['n']}_in"]+.55+s['out']-s['in']+V[f"{s['n']}_out"]+.55
    cr.append(f"#{s['n']} twitch.tv/{s['who'].lower()} - {urls[int(s['file'][:2])-1]}")
open(O,'w').write(f"""8 League of Legends moments from this week's Twitch clips, counted down.

CHAPTERS
"""+'\n'.join(ch)+"\n\nCLIPS (go follow them)\n"+'\n'.join(cr)+"""

Commentary: written for this video, read by an AI voice (Kokoro TTS).
This video isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties.
""")
print(open(O).read(),'total',f(t+V['close']+1.2))
