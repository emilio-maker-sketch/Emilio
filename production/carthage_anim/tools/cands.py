"""Print candidate titles for shots: python3 tools/cands.py ID [ID...]"""
import json, sys
c = json.load(open('build/photo_candidates2.json')); p = json.load(open('build/picks.json'))
for sid in sys.argv[1:]:
    if sid not in c: print(sid, 'NO CANDIDATES'); continue
    print(sid, 'PICK', p.get(sid), '|', c[sid]['q'])
    for i, x in enumerate(c[sid]['cands']): print(f'   {i} {x["w"]}x{x["h"]} {x["title"][5:88]}')
