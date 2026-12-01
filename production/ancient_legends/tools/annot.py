"""Print a chapter script with each shot's on-screen duration and problem flags (long hold, stretched/reused clip)."""
import json, os, sys, subprocess, re
ch = sys.argv[1]
tl = json.load(open('build/timeline.json'))['items']; sh = [x for x in tl if x['type'] == 'shot']
dur = {}; 
for x in sh: dur[x['id'].split('#')[0]] = dur.get(x['id'].split('#')[0], 0) + x['dur']
clipof = {x['id']: x.get('clip') for x in sh}
uses = {}
for x in sh:
    if x.get('clip'): uses.setdefault(os.path.basename(x['clip']), []).append(x['id'])
cd = {}
def cdur(p):
    if p not in cd: cd[p] = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout or 0)
    return cd[p]
shots = json.load(open('shots.json')); byline = {(s['chapter'], s.get('line')): s for s in shots}
only = '--flagged' in sys.argv
buf, flagged = [], False
def flush():
    global buf, flagged
    if buf and (flagged or not only): print('\n'.join(buf))
    buf, flagged = [], False
pi, si = -1, 0
for n, line in enumerate(open(f'script/{ch}.md'), 1):
    line = line.rstrip('\n')
    if not line.strip(): continue
    if line.startswith('#'): continue
    if not line.startswith('>'): flush(); pi += 1; si = 0; buf.append(f'\n[P{pi:02d}] {line}'); continue
    sid = f'{ch[:2]}-{pi:02d}-{si}'; si += 1
    d = dur.get(sid, 0); fl = []
    c = clipof.get(sid)
    if c:
        if d > 1.5 * cdur(c): fl.append(f'STRETCH from {cdur(c):.1f}')
        if 'troy_trench' in c: fl.append('BADCLIP')
        u = uses[os.path.basename(c)]
        if len(u) > 1: fl.append('USES ' + ','.join(u))
    elif d > 12 and '| photo |' in line or (d > 12 and '| still |' in line): fl.append('HOLD')
    if fl: flagged = True
    buf.append(f'  {sid} {d:5.1f}s {" ".join(fl):<20} L{n}: {line[2:140]}')
flush()
