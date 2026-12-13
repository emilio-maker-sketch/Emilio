"""(v3: one request per query, exact Retry-After waits) Commons search for every photo query, with fallbacks: the full query, then shorter versions (Commons ANDs all words).
Merges up to 8 candidates per shot into build/photo_candidates2.json. Honours Retry-After on 429."""
import os, json, time, sys, re, requests
sys.path.insert(0, os.path.dirname(__file__))
import commons as C
ROOT = C.ROOT; UA = C.UA
shots = json.load(open(os.path.join(ROOT, 'shots.json')))
out_p = os.path.join(ROOT, 'build', 'photo_candidates2.json')
out = json.load(open(out_p)) if os.path.exists(out_p) else {}
STOP = {'of', 'the', 'a', 'an', 'in', 'at', 'and', 'from', 'with', 'on', 'to'}
def api(q, n):
    for i in range(14):
        try:
            r = requests.get('https://commons.wikimedia.org/w/api.php', headers=UA, timeout=40, params={
                'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': f'{q} filetype:bitmap',
                'gsrlimit': n, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1920, 'maxlag': 5})
            if r.status_code == 200 and r.headers.get('content-type', '').startswith('application/json'): return r.json()
            wait = int(r.headers.get('Retry-After', 0) or 0) + 1 if r.status_code == 429 else 10 + 5 * i
        except Exception: wait = 10 * (i + 1)
        time.sleep(min(wait, 90))
    print('  gave up:', q, flush=True); return None
def parse(js):
    res = []
    for p in sorted(js.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99)):
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {}); lic = C.clean(m.get('LicenseShortName', {}).get('value', ''))
        if not C.OK.search(lic) or C.BAD.search(lic) or min(ii['width'], ii['height']) < 700: continue
        res.append({'title': p['title'], 'w': ii['width'], 'h': ii['height'], 'license': lic, 'artist': C.clean(m.get('Artist', {}).get('value', ''))[:120],
                    'url': (ii.get('thumburl') or ii['url']).split('?')[0], 'page': ii['descriptionurl']})
    return res
def variants(q):
    w = [x for x in q.split() if x.lower() not in STOP]
    vs = [q, ' '.join(w[:4]), ' '.join(w[:3]), ' '.join(w[:2])]
    return list(dict.fromkeys(v for v in vs if v))
picks_ = json.load(open(os.path.join(ROOT, 'build', 'picks.json')))   # never re-search a shot that already has a pick: its index points into the stored list
todo = [(s['id'], s['q']) for s in shots if s['kind'] == 'photo' and s.get('q') and s['id'] not in picks_]
byq = {v['q']: v for v in out.values() if len(v['cands']) >= 3}
for sid, q in todo:
    if sid in out and out[sid]['q'] == q and len(out[sid]['cands']) >= 3: continue
    if q in byq: out[sid] = byq[q]; json.dump(out, open(out_p, 'w'), indent=1, ensure_ascii=False); continue   # same query under a new shot id
    got, seen = [], set()
    for v in variants(q):
        js = api(v, 12)
        if js is None: got = None; break
        for c in parse(js):
            if c['title'] not in seen: seen.add(c['title']); got.append(dict(c, via=v))
        if len(got) >= 4: break
    if got is None: print(sid, 'RETRY LATER', flush=True); continue
    out[sid] = {'q': q, 'cands': got[:8]}; json.dump(out, open(out_p, 'w'), indent=1, ensure_ascii=False)
    print(sid, len(got), q, time.strftime('%H:%M'), flush=True)
print('SEARCH_DONE', len(todo))
