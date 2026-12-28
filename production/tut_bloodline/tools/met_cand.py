"""Met Open Access (CC0) candidates: build/metcand/<key>/<oid>.jpg (small) + meta.json"""
import os, json, time, requests, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = requests.Session(); S.headers['User-Agent'] = 'DocumentaryResearchBot/1.0 (educational video production)'
T = json.load(open(os.path.join(ROOT, 'met_queries.json')))
for key, (q, n) in T.items():
    d = os.path.join(ROOT, 'build', 'metcand', key)
    if os.path.exists(os.path.join(d, 'meta.json')): continue
    os.makedirs(d, exist_ok=True)
    r = S.get('https://collectionapi.metmuseum.org/public/collection/v1.1/search', params={'q': q, 'hasImages': 'true', 'limit': 40}, timeout=40)
    ids = (r.json().get('objectIDs') or []) if r.ok else []
    out = []
    for oid in ids:
        if len(out) >= n: break
        o = {}
        for i in range(3):
            rr = S.get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}', timeout=40)
            if rr.ok: o = rr.json(); break
            time.sleep(2)
        if not o.get('isPublicDomain') or not o.get('primaryImageSmall'): continue
        try: b = S.get(o["primaryImageSmall"], timeout=60)
        except Exception: continue
        if not b.ok: continue
        open(os.path.join(d, f'{oid}.jpg'), 'wb').write(b.content)
        out.append({'oid': oid, 'title': o.get('title'), 'date': o.get('objectDate'), 'period': o.get('period'), 'dynasty': o.get('dynasty'),
                    'reign': o.get('reign'), 'medium': (o.get('medium') or '')[:80], 'artist': o.get('artistDisplayName'),
                    'img': o.get('primaryImage'), 'page': o.get('objectURL'), 'credit': o.get('creditLine')})
        time.sleep(0.2)
    json.dump(out, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    print(key, len(ids), len(out), flush=True)
