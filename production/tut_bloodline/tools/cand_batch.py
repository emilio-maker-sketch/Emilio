"""Batch Commons candidates: build/cand/<key>/NN.jpg thumbs + meta.json; then sheets."""
import os, sys, json, time, requests
sys.path.insert(0, os.path.dirname(__file__))
from commons import UA, OK, BAD, clean
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = json.load(open(os.path.join(ROOT, 'photo_queries.json')))
def search(q, n=8):
    for i in range(6):
        r = requests.get('https://commons.wikimedia.org/w/api.php', headers=UA, timeout=40, params={
            'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
            'gsrsearch': f'{q} filetype:bitmap', 'gsrlimit': n, 'prop': 'imageinfo',
            'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1920})
        if r.status_code == 200: break
        time.sleep(15 * (i + 1))
    pages = sorted(r.json().get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    out = []
    for p in pages:
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        lic = clean(m.get('LicenseShortName', {}).get('value', ''))
        if not OK.search(lic) or BAD.search(lic): continue
        if ii['width'] < 900: continue
        out.append({'title': p['title'], 'w': ii['width'], 'h': ii['height'], 'license': lic,
                    'artist': clean(m.get('Artist', {}).get('value', ''))[:120],
                    'desc': clean(m.get('ImageDescription', {}).get('value', ''))[:200],
                    'url': (ii.get('thumburl') or ii['url']).split('?')[0], 'orig': ii['url'], 'page': ii['descriptionurl']})
    return out
for key, q in Q.items():
    d = os.path.join(ROOT, 'build', 'cand', key)
    if os.path.exists(os.path.join(d, 'meta.json')): continue
    os.makedirs(d, exist_ok=True)
    cs = search(q); time.sleep(1.5)
    for i, c in enumerate(cs):
        th = c['url'].replace('/1920px-', '/400px-') if '/1920px-' in c['url'] else c['url']
        for k in range(4):
            r = requests.get(th, headers=UA, timeout=60)
            if r.ok and r.headers.get('content-type', '').startswith('image/'): break
            time.sleep(10 * (k + 1))
        if r.ok: open(os.path.join(d, f'{i:02d}.jpg'), 'wb').write(r.content)
        time.sleep(1.0)
    json.dump(cs, open(os.path.join(d, 'meta.json'), 'w'), indent=1, ensure_ascii=False)
    print(key, len(cs), flush=True)
