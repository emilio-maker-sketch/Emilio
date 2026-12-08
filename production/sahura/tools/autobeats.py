"""Pacing helper: for every still or photo held longer than LIMIT seconds with no closer view yet, add a detail beat
(a second framing of the same picture) cut on the sentence that starts nearest the middle of the hold.
python3 tools/autobeats.py [LIMIT=8.5] -> writes build/pace/ops_auto.json (then run tools/addshots.py on it)."""
import json, sys, re, glob
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 8.5
t = json.load(open('build/timeline.json')); it = [x for x in t['items'] if x['type'] == 'shot']; caps = json.load(open('build/captions.json'))
R = json.load(open('review.json')); text = {f: open(f).read() for f in glob.glob('script/*.md')}
ops = []; seen = set()
for i, x in enumerate(it):
    if x['kind'] not in ('still', 'photo') or x['dur'] <= LIMIT: continue
    key = re.sub(r'.*/', '', x.get('src') or '')[:-4]
    if not key or key in seen: continue
    nxt = it[i + 1] if i + 1 < len(it) else {}
    if nxt.get('kind') == 'detail' and nxt.get('src') == x.get('src'): continue
    a, b = x['start'] + 3.0, x['start'] + x['dur'] - 3.0; mid = x['start'] + x['dur'] / 2
    cand = [c for c in caps if a <= c[0] <= b]
    if not cand: continue
    c = min(cand, key=lambda c: abs(c[0] - mid)); words = c[2].split()
    f = [f for f, s in text.items() if f'/{key}.' in s]
    if len(f) != 1: continue
    paras = text[f[0]].split('\n\n'); para = next((p for p in paras if f'/{key}.' in p), '')
    nar = ' '.join(l for l in para.split('\n') if not l.startswith('>'))
    for n in range(3, 8):
        ph = ' '.join(words[:n]).rstrip(',.;:')
        if nar.lower().find(ph.lower()) == nar.lower().find(c[2][:40].lower()): break
    else: continue
    fo = (R.get(key) or {}).get('focus', [0.5, 0.45]); w = 0.56
    x0 = min(max(fo[0] - w / 2, 0), 1 - w); y0 = min(max(fo[1] - w / 2, 0), 1 - w)
    ops.append(['detail', f[0].split('/')[-1][:3].rstrip('_'), key, ph, f'{x0:.2f},{y0:.2f},{x0 + w:.2f},{y0 + w:.2f}']); seen.add(key)
json.dump(ops, open('build/pace/ops_auto.json', 'w'), indent=0); print(len(ops), 'detail beats proposed')
