"""Download every build/picks.json entry missing from build/photos (standard 1920/1280 thumbnails, patient 429 backoff); credits from build/commons_meta.json."""
import json, os, sys, time, hashlib, urllib.request, urllib.parse, urllib.error
P = json.load(open('build/picks.json')); M = json.load(open('build/commons_meta.json')) if os.path.exists('build/commons_meta.json') else {}
cred = json.load(open('build/photos/credits.json'))
def get(u):
    # curl, not urllib: upload.wikimedia.org refuses Python's client with a 429 robot-policy error
    import subprocess
    for a in range(6):
        r = subprocess.run(['curl', '-s', '-f', '--max-time', '90', '-A', 'AWFdoc/1.0 (documentary research)', u], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 1000: return r.stdout
        if r.returncode == 22: 
            code = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '30', '-A', 'AWFdoc/1.0 (documentary research)', u], capture_output=True, text=True).stdout
            if code != '429': return None
        time.sleep(15 + 15 * a)
    return None
for k, t in P.items():
    if os.path.exists(f'build/photos/{k}.jpg') and k in cred and cred[k].get('title') == t: continue
    n = t[5:].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n); w0 = (M.get(t) or {}).get('w') or 99999
    data = None
    for w in (1280, 960):
        if w0 <= w: continue
        ext = '.jpg' if n.lower().endswith(('.tif', '.tiff')) else ('.png' if False else '')
        data = get(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}{ext}')
        if data: break
    if not data: data = get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}')
    if not data: print('FAILED', k, t, flush=True); continue
    open(f'build/photos/{k}.jpg', 'wb').write(data)
    m = M.get(t, {}); cred[k] = {'title': t, 'lic': m.get('lic'), 'artist': m.get('artist', '')}
    json.dump(cred, open('build/photos/credits.json', 'w'), indent=1); print('ok', k, len(data), flush=True); time.sleep(2)
print('done')
