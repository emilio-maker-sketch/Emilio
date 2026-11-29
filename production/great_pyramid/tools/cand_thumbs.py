"""Download small thumbnails of every Commons candidate (paced) and lay them out on review sheets.
python3 tools/cand_thumbs.py fetch   -> build/cand_thumbs/<sid>__<i>.jpg
python3 tools/cand_thumbs.py sheets  -> build/cand_sheets/s_NN.jpg (4 shots per sheet, 6 candidates each)"""
import os, sys, json, time, re, requests
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from commons import UA, ROOT
B = os.path.join(ROOT, 'build'); T = os.path.join(B, 'cand_thumbs'); os.makedirs(T, exist_ok=True)
cand = json.load(open(os.path.join(B, 'photo_candidates.json')))
def small(u): return re.sub(r'/(\d+)px-', '/500px-', u) if '/thumb/' in u else u
if sys.argv[1] == 'fetch':
    for sid, v in cand.items():
        for i, c in enumerate(v['cands'][:6]):
            p = os.path.join(T, f'{sid}__{i}.jpg')
            if os.path.exists(p): continue
            u = small(c['url'])
            if '/thumb/' not in u:   # build a 500 px thumb URL for an original file
                m = re.match(r'https://upload\.wikimedia\.org/wikipedia/commons/(\w)/(\w\w)/(.+)$', u)
                if m: u = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/500px-{m[3]}' + ('.jpg' if m[3].lower().endswith(('.tif', '.tiff')) else '')
            for k in range(4):
                try:
                    r = requests.get(u, headers=UA, timeout=(20, 60))
                    if r.ok and r.headers.get('content-type', '').startswith('image/'):
                        open(p, 'wb').write(r.content); break
                    if r.status_code == 429: time.sleep(60)
                except Exception: pass
                time.sleep(5)
            time.sleep(1.5)
        print('thumbs', sid, flush=True)
    print('FETCH_DONE')
else:
    O = os.path.join(B, 'cand_sheets'); os.makedirs(O, exist_ok=True)
    shots = {x['id']: x for x in json.load(open(os.path.join(ROOT, 'shots.json')))}
    sids = [s for s in cand if cand[s]['cands']]
    for n in range(0, len(sids), 4):
        S = Image.new('RGB', (6 * 400, 4 * 330), (20, 20, 20)); d = ImageDraw.Draw(S)
        for r, sid in enumerate(sids[n:n + 4]):
            d.text((6, r * 330 + 4), f"{sid}: {shots.get(sid[:7], {}).get('desc', '')[:110]}", fill=(255, 255, 0))
            for i, c in enumerate(cand[sid]['cands'][:6]):
                p = os.path.join(T, f'{sid}__{i}.jpg')
                if os.path.exists(p):
                    try: im = Image.open(p).convert('RGB'); im.thumbnail((392, 270)); S.paste(im, (i * 400 + 4, r * 330 + 20))
                    except Exception: pass
                d.text((i * 400 + 6, r * 330 + 296), f"{i} {c['w']}x{c['h']} {c['title'][5:50]}", fill=(220, 220, 220))
        S.save(os.path.join(O, f's_{n // 4:02d}.jpg'), quality=82)
    print(len(sids), 'shots on', (len(sids) + 3) // 4, 'sheets')
