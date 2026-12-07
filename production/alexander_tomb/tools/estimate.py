"""Estimate each shot's on-screen time from the narration timing and the {at:} anchors, before any photo exists.
  python3 tools/estimate.py [maxhold] [chapter...]   -> lists picture shots longer than maxhold (default 8 s), graphics over 15 s"""
import json, os, re, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mx = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0; only = sys.argv[2:]
GFX = ('map', 'diagram', 'card', 'stat', 'quote', 'timeline')
tot = []; flagged = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'script', '*.md'))):
    ch = os.path.basename(f)[:-3]
    if only and ch not in only: continue
    nar = json.load(open(os.path.join(ROOT, 'build', 'narration', ch + '.json')))
    paras, cur = [], None
    for line in open(f):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('>'): cur['shots'].append(line); continue
        cur = {'text': line, 'shots': []}; paras.append(cur)
    for pi, p in enumerate(paras):
        sents = nar['paras'][pi]['sentences']; dur = nar['paras'][pi]['dur']
        # char offset -> time
        def t_of(pos):
            off = 0
            for s in sents:
                i = p['text'].find(s['text'][:30], off)
                if i < 0: continue
                if pos < i + len(s['text']): return s['start'] + (s['end'] - s['start']) * max(0, pos - i) / max(1, len(s['text']))
                off = i
            return dur
        starts = []
        for k, sh in enumerate(p['shots']):
            m = re.search(r'\{at: ([^}]*)\}', sh)
            if k == 0: starts.append(0.0); continue          # the planner always starts a paragraph's first shot at its first word
            starts.append(t_of(p['text'].find(m.group(1))) if m and p['text'].find(m.group(1)) >= 0 else None)
        # unanchored shots share the gap evenly
        k = 0
        while k < len(starts):
            if starts[k] is None:
                j = k
                while j < len(starts) and starts[j] is None: j += 1
                a = starts[k - 1]; b = starts[j] if j < len(starts) else dur
                for q in range(k, j): starts[q] = a + (b - a) * (q - k + 1) / (j - k + 1)
                k = j
            else: k += 1
        for k, sh in enumerate(p['shots']):
            d = (starts[k + 1] if k + 1 < len(starts) else dur) - starts[k]
            kind = sh.split('|')[2].strip()
            tot.append(d)
            lim = 15 if kind in GFX else mx
            if d > lim:
                flagged += 1
                a = starts[k]; b = a + d
                words = ' '.join(s['text'] for s in sents if s['end'] > a + 0.2 and s['start'] < b - 0.2)
                print(f'{ch[:2]}-{pi:02d}-{k} {d:5.1f}s {kind:<7} {sh[2:110]}\n      WORDS: {words}')
import statistics as st
print(f'\nshots {len(tot)}  mean {st.mean(tot):.1f}s  median {st.median(tot):.1f}s  over limit: {flagged}')
