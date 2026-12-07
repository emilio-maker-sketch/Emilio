"""python3 tools/getphotos.py key=File:Name ...  -> build/photos/<key>.jpg via standard Commons thumbnails (1920 or 1280 px), with credits."""
import sys, json, hashlib, urllib.request, urllib.parse, time, os, glob
idx = {}
for f in glob.glob('build/commons*.json'):
    for v in json.load(open(f)).values():
        for r in v: idx[r['title']] = r
cred = json.load(open('build/photos/credits.json'))
def get(u):
    for a in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'AWFdoc/1.0 (documentary research)'}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(25); continue
            return None
    return None
for a in sys.argv[1:]:
    k, t = a.split('=', 1); r = idx.get(t); n = t[5:].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    data = None
    for w in (1920, 1280):
        if r and r['w'] <= w: break
        data = get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}' + ('.jpg' if n.lower().endswith(('.tif', '.tiff', '.png', '.webm')) and not n.lower().endswith('.png') else ''))
        if data: break
    if not data: data = get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}')
    if not data: print('FAILED', k, t); continue
    open(f'build/photos/{k}.jpg', 'wb').write(data); cred[k] = {'title': t, 'lic': (r or {}).get('lic'), 'artist': (r or {}).get('artist', '')}
    print(k, len(data)); time.sleep(4)
json.dump(cred, open('build/photos/credits.json', 'w'), indent=1)
