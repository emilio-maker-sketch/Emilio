"""Download chosen Commons candidates: python3 tools/photo_get.py  (reads build/picks.json {id: index}); credits -> build/photos/credits.json"""
import os, json, time, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
from commons import UA, ROOT
import re
def thumb_url(c):
    # Always use the thumbnail server (the original-file server rate-limits us). Wikimedia only serves standard widths,
    # and never wider than the original, so take the largest standard width that fits.
    w = c.get('w') or 1920
    px = next(x for x in (1920, 1280, 960, 500, 330, 250, 120) if x <= w) if w >= 120 else w
    u = c['url'].replace('//upload.wikimedia.org/', '//thumb.wikimedia.org/')
    if '/thumb/' in u: return re.sub(r'/(lossy-)?(page\d+-)?\d+px-', lambda m: '/' + (m[1] or '') + (m[2] or '') + f'{px}px-', u)
    m = re.match(r'https://thumb\.wikimedia\.org/wikipedia/commons/(\w)/(\w\w)/([^/]+)$', u)
    if not m: return c['url']
    ext = '.jpg' if m[3].lower().endswith(('.tif', '.tiff', '.pdf', '.webp')) else ('.png' if m[3].lower().endswith('.svg') else '')
    return f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/{px}px-{m[3]}' + ext
OUT = os.path.join(ROOT, 'build', 'photos'); os.makedirs(OUT, exist_ok=True)
_cf = os.path.join(ROOT, 'build', 'photo_candidates2.json'); cand = json.load(open(_cf if os.path.exists(_cf) else os.path.join(ROOT, 'build', 'photo_candidates.json'))); picks = json.load(open(os.path.join(ROOT, 'build', 'picks.json')))
cf = os.path.join(OUT, 'credits.json'); cr = json.load(open(cf)) if os.path.exists(cf) else {}
for sid, i in picks.items():
    if i is None or sid in cr and any(os.path.exists(os.path.join(OUT, sid + e)) for e in ('.jpg', '.png')): continue
    c = cand[i[0]]['cands'][i[1]] if isinstance(i, list) else cand[sid]['cands'][i]; ext = '.png' if c['url'].lower().endswith('.png') else '.jpg'
    for k in range(6):
        try:
            u = thumb_url(c)
            r = requests.get(u, headers=UA, timeout=(20, 90))   # connect, read: a hung connection can no longer stall the run
            if r.ok and r.headers.get('content-type', '').startswith('image/'): break
        except Exception: pass
        time.sleep(15 * (k + 1))
    else: print('FAILED', sid, flush=True); continue
    open(os.path.join(OUT, sid + ext), 'wb').write(r.content); cr[sid] = c; json.dump(cr, open(cf, 'w'), indent=1, ensure_ascii=False)
    print('got', sid, c['title'][5:70], flush=True); time.sleep(6)
print('GET_DONE')
