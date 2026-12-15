"""Download small thumbnails of every Commons candidate (paced) and lay them out on review sheets.
python3 tools/cand_thumbs.py fetch   -> build/cand_thumbs/<sid>__<i>.jpg
python3 tools/cand_thumbs.py sheets  -> build/cand_sheets/s_NN.jpg (4 shots per sheet, 6 candidates each)"""
import os, sys, json, time, re, requests
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from commons import UA, ROOT
B = os.path.join(ROOT, 'build'); T = os.path.join(B, 'cand_thumbs'); os.makedirs(T, exist_ok=True)
cand = json.load(open(os.path.join(B, 'photo_candidates.json')))
def small(u): return re.sub(r'/(\d+)px-', '/330px-', u) if '/thumb/' in u else u
if sys.argv[1] == 'fetch':
    for sid, v in cand.items():
        for i, c in enumerate(v['cands'][:3]):
            p = os.path.join(T, f'{sid}__{i}.jpg')
            if os.path.exists(p): continue
            u = c['url'].replace('//upload.wikimedia.org/', '//thumb.wikimedia.org/')
            m = re.match(r'https://thumb\.wikimedia\.org/wikipedia/commons/(?:thumb/)?(\w)/(\w\w)/([^/]+)', u)
            if not m: continue
            px = 330 if c.get('w', 9999) > 330 else 250
            if c.get('w', 9999) <= 250: continue
            u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/{px}px-{m[3]}' + ('.jpg' if m[3].lower().endswith(('.tif', '.tiff', '.pdf')) else '')
            for k in range(4):
                try:
                    r = requests.get(u, headers=UA, timeout=(20, 60))
                    if r.ok and r.headers.get('content-type', '').startswith('image/'):
                        open(p, 'wb').write(r.content); break
                    if r.status_code == 429: print('429', flush=True); time.sleep(90)
                except Exception: pass
                time.sleep(5)
            time.sleep(3.0)
        print('thumbs', sid, flush=True)
    print('FETCH_DONE')
else:
    O = os.path.join(B, 'cand_sheets'); os.makedirs(O, exist_ok=True)
    shots = {x['id']: x for x in json.load(open(os.path.join(ROOT, 'shots.json')))}
    sids = [s for s in cand if cand[s]['cands']]
    for n in range(0, len(sids), 6):
        S = Image.new('RGB', (3 * 600, 6 * 330), (20, 20, 20)); d = ImageDraw.Draw(S)
        for r, sid in enumerate(sids[n:n + 6]):
            d.text((6, r * 330 + 4), f"{sid}: {shots.get(sid[:7], {}).get('desc', '')[:110]}", fill=(255, 255, 0))
            for i, c in enumerate(cand[sid]['cands'][:3]):
                p = os.path.join(T, f'{sid}__{i}.jpg')
                if os.path.exists(p):
                    try: im = Image.open(p).convert('RGB'); im.thumbnail((590, 270)); S.paste(im, (i * 600 + 4, r * 330 + 20))
                    except Exception: pass
                d.text((i * 600 + 6, r * 330 + 296), f"{i} {c['w']}x{c['h']} {c['title'][5:50]}", fill=(220, 220, 220))
        S.save(os.path.join(O, f's_{n // 6:02d}.jpg'), quality=82)
    print(len(sids), 'shots on', (len(sids) + 5) // 6, 'sheets')
