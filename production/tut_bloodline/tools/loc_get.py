import json, os, time, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = json.load(open(os.path.join(ROOT, 'build/loc/meta.json'))); P = json.load(open(os.path.join(ROOT, 'loc_picks.json')))
S = requests.Session(); S.headers['User-Agent'] = 'DocumentaryResearchBot/1.0 (educational video production)'
OUT = os.path.join(ROOT, 'photos'); os.makedirs(OUT, exist_ok=True)
cred = {}
for key, pk in P.items():
    f = os.path.join(OUT, f'loc_{key}.jpg'); m = db[pk]
    cred[key] = {'title': m['title'], 'date': m['date'], 'source': 'Library of Congress, Prints & Photographs Division', 'link': m['link'], 'rights': 'No known restrictions on publication'}
    if os.path.exists(f): continue
    url = m['full'].replace('r.jpg', 'v.jpg')
    for i in range(6):
        r = S.get(url, timeout=90)
        if r.status_code == 200 and r.headers.get('content-type', '').startswith('image'): open(f, 'wb').write(r.content); break
        if r.status_code == 404: url = m['full']; continue
        time.sleep(30 * (i + 1))
    print(key, r.status_code, flush=True); time.sleep(4)
json.dump(cred, open(os.path.join(OUT, 'loc_credits.json'), 'w'), indent=1)
