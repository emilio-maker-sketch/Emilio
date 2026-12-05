"""Consistency check: for every photo shot, the downloaded file's credit, the pick and the description must agree.
Prints shots whose pick title differs from the credited file (one of them moved wrongly), and shots with no picture."""
import json, os
sh = [x for x in json.load(open('shots.json')) if x['kind'] == 'photo' and not x.get('src')]
p = json.load(open('build/picks.json')); c = json.load(open('build/photo_candidates2.json')); cr = json.load(open('build/photos/credits.json'))
bad = 0
for x in sh:
    sid = x['id']; i = p.get(sid)
    pt = c[sid]['cands'][i]['title'] if i is not None and sid in c and i < len(c[sid]['cands']) else None
    ct = cr.get(sid, {}).get('title')
    f = any(os.path.exists(f'build/photos/{sid}{e}') for e in ('.jpg', '.png'))
    if pt and ct and pt != ct: print('MISMATCH', sid, x['desc'][:40], '| pick:', pt[5:50], '| file:', ct[5:50]); bad += 1
    elif not pt and not f: print('NO PICTURE', sid, x['desc'][:50]); bad += 1
    elif not pt and f: print('FILE WITHOUT PICK', sid, x['desc'][:40], '| file:', (ct or '?')[5:50]); bad += 1
print(bad, 'problems')
