import json, os, time, requests, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = requests.Session(); S.headers['User-Agent'] = 'DocumentaryResearchBot/1.0 (educational video production)'
OUT = os.path.join(ROOT, 'build', 'loc'); os.makedirs(OUT, exist_ok=True)
DB = os.path.join(OUT, 'meta.json'); db = json.load(open(DB)) if os.path.exists(DB) else {}
for q in sys.argv[1:]:
    for pg in range(1, 4):
        r = S.get('https://www.loc.gov/pictures/search/', params={'q': q, 'fo': 'json', 'c': 100, 'sp': pg}, timeout=60)
        if not r.ok: break
        res = r.json().get('results', [])
        for x in res:
            pk = str(x.get('pk')); im = x.get('image', {}) or {}
            if pk in db or not im.get('full') or 'notdigitized' in im.get('full', ''): continue
            db[pk] = {'title': x.get('title'), 'date': x.get('created_published_date'), 'full': im.get('full'), 'thumb': im.get('thumb'),
                      'link': x.get('links', {}).get('item'), 'coll': x.get('collection'), 'q': q}
        if len(res) < 100: break
        time.sleep(1)
    print(q, len(db), flush=True)
json.dump(db, open(DB, 'w'), indent=1)
