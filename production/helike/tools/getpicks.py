"""Download every build/picks.json entry missing from build/photos (standard 1920/1280 thumbnails, patient 429 backoff); credits from build/commons_meta.json."""
import json, os, sys, time, hashlib, urllib.request, urllib.parse, urllib.error
P = json.load(open('build/picks.json')); M = json.load(open('build/commons_meta.json')) if os.path.exists('build/commons_meta.json') else {}
cred = json.load(open('build/photos/credits.json'))
def get(u):
    for a in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'AWFdoc/1.0 (documentary research)'}), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(45 + 30 * a); continue
            return None
        except Exception: time.sleep(20)
    return None
for k, t in P.items():
    if os.path.exists(f'build/photos/{k}.jpg') and k in cred and cred[k].get('title') == t: continue
    n = t[5:].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n); w0 = (M.get(t) or {}).get('w') or 99999
    data = None
    for w in (1920, 1280):
        if w0 <= w: continue
        ext = '.jpg' if n.lower().endswith(('.tif', '.tiff')) else ('.png' if False else '')
        data = get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}{ext}')
        if data: break
    if not data: data = get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}')
    if not data: print('FAILED', k, t, flush=True); continue
    open(f'build/photos/{k}.jpg', 'wb').write(data)
    m = M.get(t, {}); cred[k] = {'title': t, 'lic': m.get('lic'), 'artist': m.get('artist', '')}
    json.dump(cred, open('build/photos/credits.json', 'w'), indent=1); print('ok', k, len(data), flush=True); time.sleep(5)
print('done')
