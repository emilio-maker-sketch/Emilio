"""Insert shot lines from plan/p*.py into script/*.md (narration untouched). Validates at-phrases, reuse, files."""
import os, re, json, glob, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PLAN={}
for f in sorted(glob.glob('plan/p[0-8].py')):
    ns={}; exec(open(f).read(),ns); PLAN.update(ns['PLAN'])
GRADE={'00':'night','01':'gold','02':'warm','03':'night','04':'warm','05':'night','06':'gold','07':'warm','08':'neutral','09':'neutral','10':'night','11':'night','12':'warm','13':'night','14':'night','15':'neutral','16':'gold'}
rv=json.load(open('review.json')); errs=[]; used={}; used2=set(); LAST=None
def path(kind,name):
    return {'C':f'build/motion/{name}.mp4','M':f'build/motion/g_{name}.mp4','G':f'build/gen/{name}.png','P':f'build/photos/{name}.jpg'}[kind]
for ch,paras in PLAN.items():
    fn=f'script/{ch}.md'; lines=open(fn).read().split('\n')
    out=[]; title=None; textparas=[]
    # strip any old shot lines
    body=[l for l in lines if not l.startswith('>')]
    # rebuild: paragraphs are non-empty non-heading lines
    pi=-1; g=GRADE[ch.split('_')[0]]
    pidx=[i for i,l in enumerate(body) if l.strip() and not l.startswith('#')]
    if len(pidx)!=len(paras): errs.append(f'{ch}: {len(pidx)} paragraphs but {len(paras)} planned'); continue
    res=[]
    for i,l in enumerate(body):
        res.append(l)
        if i in pidx:
            k=pidx.index(i); text=l
            pos=[];last=0
            for shot in paras[k]:
                m=re.search(r'at=([^;]+)',shot); a=m.group(1).strip() if m else None
                if a and a in text: last=text.index(a)
                pos.append(last if a else (last if pos else -1))
            order=sorted(range(len(paras[k])),key=lambda j:(pos[j],j))
            for shot in [paras[k][j] for j in order]:
                parts=[x.strip() for x in shot.split(' ; ')]
                kind,_,name=parts[0].partition(' '); opts=dict(p.split('=',1) for p in parts[1:])
                at=opts.get('at')
                if at and at not in text: errs.append(f'{ch} p{k}: at "{at}" not in narration')
                extra=(f' {{at: {at}}}' if at else '')+(f" {{LT: {opts['lt']}}}" if 'lt' in opts else '')+(f" {{STAMP: {opts['stamp']}}}" if 'stamp' in opts else '')+(f" {{QUOTE: {opts['q']}}}" if 'q' in opts else '')+(f" {{in: {opts['in']}}}" if 'in' in opts else '')
                if kind=='D':
                    x0,y0,x1,y1=map(float,name.split(','))
                    if LAST and os.path.exists(LAST) and not LAST.endswith('.mp4'):
                        from PIL import Image as _I
                        sw=_I.open(LAST).size[0]; need=min(1.0,930/sw); w=x1-x0
                        if w<need:
                            k=need/w; cx,cy=(x0+x1)/2,(y0+y1)/2; hw,hh=need/2,min(0.5,(y1-y0)*k/2)
                            cx=min(max(cx,hw),1-hw); cy=min(max(cy,hh),1-hh)
                            x0,x1,y0,y1=cx-hw,cx+hw,cy-hh,cy+hh; name=f'{x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}'
                    res.append(f'> CU | slow push | detail | {g} | | crop={name} · closer view{extra}'); continue
                p=path(kind,name); LAST=p
                if not os.path.exists(p): errs.append(f'{ch} p{k}: missing {p}')
                st=rv.get(name,{}).get('status')
                if kind in 'CGP' and st!='VERIFIED': errs.append(f'{ch} p{k}: {name} review={st}')
                if p in used and not (kind=='C' and p not in used2): errs.append(f'{ch} p{k}: REUSE {name} (first {used[p]})')
                if p in used and kind=='C': used2.add(p)
                used[p]=f'{ch} p{k}'
                crop=f" {{crop: {opts['crop']}}}" if 'crop' in opts else ''
                if kind=='C': res.append(f'> WS | static | vid | {g} | | {name} {{src: {p}}}{extra}')
                elif kind=='M': res.append(f'> MAP | static | vid | map | | {name} {{src: {p}}}{extra}')
                elif kind=='G': res.append(f'> WS | slow push | still | {g} | | {name} {{src: {p}}}{crop}{extra}')
                elif kind=='P': res.append(f'> MS | slow push | photo | neutral | | {name} {{src: {p}}}{crop}{extra}')
    if '--write' in sys.argv: open(fn,'w').write('\n'.join(res))
print('\n'.join(errs) if errs else 'OK'); print(len(used),'primaries')
