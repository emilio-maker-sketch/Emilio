"""Contact sheets of Commons candidates (build/photo_candidates2.json) for every photo shot still needing a pick.
Thumbnails at 330 px (a standard Commons step), fetched slowly; sheets in build/cand_sheets/<chapter>_<n>.jpg."""
import os, json, sys, time, requests, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__)); import commons as C
ROOT = C.ROOT; B = os.path.join(ROOT, 'build')
shots = {s['id']: s for s in json.load(open(os.path.join(ROOT, 'shots.json')))}
cands = json.load(open(os.path.join(B, 'photo_candidates2.json')))
picks = json.load(open(os.path.join(B, 'picks.json'))) if os.path.exists(os.path.join(B, 'picks.json')) else {}
TD = os.path.join(B, 'cand_thumbs'); os.makedirs(TD, exist_ok=True); SD = os.path.join(B, 'cand_sheets'); os.makedirs(SD, exist_ok=True)
FD = '/home/user/Emilio/production/assets/fonts/'; f1 = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 17); f2 = ImageFont.truetype(FD + 'Inter-Regular.otf', 13)
def thumb_url(c):
    u = c['url'].replace('//upload.wikimedia.org/', '//thumb.wikimedia.org/')
    if '/thumb/' in u: return u
    m = re.match(r'https://thumb\.wikimedia\.org/wikipedia/commons/(\w)/(\w\w)/([^/]+)$', u)
    if not m: return c['url']
    ext = '.jpg' if m[3].lower().endswith(('.tif', '.tiff', '.pdf', '.webp')) else ('.png' if m[3].lower().endswith('.svg') else '')
    return f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/330px-{m[3]}' + ext
def thumb(c, path):
    if os.path.exists(path): return True
    u = re.sub(r'/\d+px-', '/330px-', thumb_url(dict(c, w=330)))   # thumbnail server only: the original-file server throttles us
    for i in range(6):
        try:
            r = requests.get(u, headers=C.UA, timeout=40)
            if r.ok and r.headers.get('content-type', '').startswith('image/'):
                open(path, 'wb').write(r.content); time.sleep(0.8); return True
            time.sleep(20 + 10 * i)
        except Exception: time.sleep(10)
    return False
rows = []
for sid, v in cands.items():
    if sid not in shots or sid in picks or not v['cands']: continue
    tiles = []
    for i, c in enumerate(v['cands'][:3]):
        p = os.path.join(TD, f'{sid}_{i}.jpg')
        im = Image.new('RGB', (330, 290), (20, 20, 24))
        if thumb(c, p):
            try: t = Image.open(p).convert('RGB'); t.thumbnail((330, 230)); im.paste(t, ((330 - t.width) // 2, 0))
            except Exception: pass
        d = ImageDraw.Draw(im); d.text((4, 232), f"{i}  {c['w']}x{c['h']}  {c['license'][:18]}", font=f2, fill=(255, 220, 90))
        d.text((4, 250), c['title'][5:60], font=f2, fill='white'); d.text((4, 268), c['title'][60:115], font=f2, fill='white')
        tiles.append(im)
    row = Image.new('RGB', (330 * 3, 320), (0, 0, 0)); dd = ImageDraw.Draw(row)
    dd.text((6, 4), f"{sid}: {shots[sid]['desc'][:150]}", font=f1, fill=(120, 230, 255))
    for i, t in enumerate(tiles): row.paste(t, (330 * i, 28))
    rows.append((sid, row)); print(sid, flush=True)
by = {}
for sid, r in rows: by.setdefault(sid[:2], []).append(r)
for ch, rs in by.items():
    for k in range(0, len(rs), 12):
        g = Image.new('RGB', (1980, 320 * ((len(rs[k:k + 12]) + 1) // 2)), 'black')
        for j, r in enumerate(rs[k:k + 12]): g.paste(r, (990 * (j % 2), 320 * (j // 2)))
        g.save(os.path.join(SD, f'{ch}_{k // 12}.jpg'), quality=82)
print('SHEETS', len(rows))
