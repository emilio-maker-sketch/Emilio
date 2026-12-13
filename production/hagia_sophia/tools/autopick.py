"""Propose a pick for every photo shot that has candidates but no pick yet, then draw review grids.

  python3 tools/autopick.py            -> writes build/picks.json (new entries only) and build/autopick.json (what was proposed)
  python3 tools/autopick.py --grids    -> build/cand_sheets/review_NN.jpg: one tile per proposed pick, labelled with shot id and description

A proposal is only a starting point: every tile is checked by eye against the narration, and wrong picks are replaced by hand
(picks.json accepts an index into the shot's candidate list)."""
import os, json, sys, re, time
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'build')
shots = [s for s in json.load(open(os.path.join(ROOT, 'shots.json'))) if s['kind'] == 'photo' and s.get('q') and not s.get('src')]
cands = json.load(open(os.path.join(B, 'photo_candidates2.json')))
pk_p = os.path.join(B, 'picks.json'); picks = json.load(open(pk_p))
STOP = {'of', 'the', 'a', 'an', 'in', 'at', 'and', 'from', 'with', 'on', 'to', 'by', 'its', 'his'}
BAD = re.compile(r'\b(map|plan|diagram|drawing|logo|stamp|poster|book cover|svg)\b', re.I)
def words(t): return {w for w in re.findall(r'[a-zà-ÿıöüçşğ0-9]+', t.lower()) if w not in STOP and len(w) > 2}
used_titles = {}
for sid, i in picks.items():
    if isinstance(i, list): k, i = i
    else: k = sid
    if i is None or k not in cands or i >= len(cands[k]['cands']): continue
    used_titles[cands[k]['cands'][i]['title']] = sid

def choose(s):
    c = cands.get(s['id'])
    if not c or not c['cands']: return None
    qw = words(c['q']) | words(s.get('desc', ''))
    best, bs = None, -1e9
    for i, x in enumerate(c['cands']):
        t = x['title']
        if t in used_titles: continue
        sc = 3 * len(qw & words(t)) + min(x['w'], 3000) / 1500
        if BAD.search(t) and not BAD.search(c['q']): sc -= 4
        if s['size'] in ('WS', 'EWS') and x['w'] < x['h']: sc -= 2           # wide shots want landscape pictures
        if x['w'] < 1100: sc -= 3
        sc -= 0.3 * i                                                        # Commons relevance order
        if sc > bs: best, bs = i, sc
    return best

if '--grids' not in sys.argv:
    new = {}
    for s in shots:
        if s['id'] in picks: continue
        i = choose(s)
        if i is None: continue
        picks[s['id']] = i; new[s['id']] = i; used_titles[cands[s['id']]['cands'][i]['title']] = s['id']
    json.dump(picks, open(pk_p, 'w'), indent=1)
    json.dump(new, open(os.path.join(B, 'autopick.json'), 'w'), indent=1)
    print('proposed', len(new), 'picks;', sum(1 for s in shots if s['id'] not in picks), 'shots still without candidates')
else:
    from PIL import Image, ImageDraw, ImageFont
    import types
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cand_sheet2.py')).read().split('\nfor sid, v in cands.items():')[0]
    CS = types.SimpleNamespace(); ns = {'__file__': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cand_sheet2.py')}; exec(src, ns)
    CS.TD, CS.SD, CS.thumb = ns['TD'], ns['SD'], ns['thumb']
    new = json.load(open(os.path.join(B, 'autopick.json')))
    sd = {s['id']: s for s in shots}
    ids = sorted(new); per = 30; TW, TH = 330, 230
    FD = '/home/user/Emilio/production/assets/fonts/'; f1 = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 15); f2 = ImageFont.truetype(FD + 'Inter-Regular.otf', 12)
    for n in range(0, len(ids), per):
        sheet = Image.new('RGB', (6 * TW, 5 * (TH + 46)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
        for k, sid in enumerate(ids[n:n + per]):
            x0, y0 = (k % 6) * TW, (k // 6) * (TH + 46)
            c = cands[sid]['cands'][new[sid]]; p = os.path.join(CS.TD, re.sub(r'[^\w.-]', '_', c['title'])[:120] + '.jpg')
            if CS.thumb(c, p):
                try:
                    im = Image.open(p).convert('RGB'); im.thumbnail((TW - 6, TH - 6)); sheet.paste(im, (x0 + 3, y0 + 3))
                except Exception: pass
            d.text((x0 + 4, y0 + TH + 2), sid, fill=(255, 210, 80), font=f1)
            d.text((x0 + 4, y0 + TH + 22), sd[sid]['desc'][:52], fill=(230, 230, 230), font=f2)
        p = os.path.join(CS.SD, f'review_{n // per:02d}.jpg'); sheet.save(p, quality=85); print(p)
