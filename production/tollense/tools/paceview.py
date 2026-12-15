"""Pacing view: each paragraph with its spoken length, its shots (seconds on screen) and the narration, to plan added shots.
python3 tools/paceview.py CHAPTER_PREFIX..."""
import json, sys, re, glob
t = json.load(open('build/timeline.json')); it = [x for x in t['items'] if x['type'] == 'shot']
for pre in sys.argv[1:]:
    f = glob.glob(f'script/{pre}*.md')[0]; ch = f.split('/')[-1][:-3]; p = -1; txt = open(f).read()
    paras = [b for b in txt.split('\n\n') if b.strip() and not b.startswith('#')]
    for pi, b in enumerate(paras):
        nar = ' '.join(l for l in b.split('\n') if not l.startswith('>'))
        xs = [x for x in it if x['chapter'] == ch and x['para'] == pi]
        print(f'## {ch}.{pi} [{sum(x["dur"] for x in xs):.0f}s] {nar}')
        for x in xs: print(f'   {x["dur"]:4.1f}s {x["kind"]:6s} {re.sub(".*/", "", x.get("src") or "")[:-4]}')
