"""Slowly upgrade LoC picks to 1024px when the server is not rate limiting (respects 429)."""
import json, os, time, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = json.load(open(os.path.join(ROOT, 'build/loc/meta.json'))); P = json.load(open(os.path.join(ROOT, 'loc_picks.json')))
S = requests.Session(); S.headers['User-Agent'] = 'DocumentaryResearchBot/1.0 (educational video production)'
done = set()
while len(done) < len(P):
    for k, pk in P.items():
        if k in done: continue
        url = db[pk]['full'].replace('r.jpg', 'v.jpg')
        r = S.get(url, timeout=90)
        if r.status_code == 429: print('429, waiting 10 min', flush=True); time.sleep(600); break
        if r.status_code == 200 and r.headers.get('content-type','').startswith('image'):
            open(os.path.join(ROOT, 'photos', f'loc_{k}.jpg'), 'wb').write(r.content); print('hi', k, flush=True)
        done.add(k); time.sleep(8)
print('finished', flush=True)
