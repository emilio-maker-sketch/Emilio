"""Carry per-shot assets across a script edit that moved shot ids.

  cp idmap.json build/idmap_old.json      # before editing the script
  ... edit script/*.md ...
  python3 tools/shotlist.py --accept-ids   # writes the new idmap.json
  python3 tools/remap_ids.py build/idmap_old.json
  python3 tools/shotlist.py --accept-ids   # again, so shots.json sees the renamed picks

A shot keeps its identity by its description (unique in the film). Its photo file, credit, pick, candidates,
review entry and skip record follow it to the new id. Renames go through temporary names, so swaps are safe.
"""
import json, os, sys, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'build')
old = json.load(open(sys.argv[1])); new = json.load(open(os.path.join(ROOT, 'idmap.json')))
# identity = (chapter, description): a finale flashback may repeat a description used in an earlier chapter
ident = lambda k, v: (k[:2], v)
cnt = collections.Counter(ident(k, v) for k, v in old.items())
by_desc_new = collections.defaultdict(list)
for k, v in new.items(): by_desc_new[ident(k, v)].append(k)
m = {}
for k, v in old.items():
    if cnt[ident(k, v)] != 1 or len(by_desc_new.get(ident(k, v), [])) != 1:
        if k in new and new[k] != v: print('  WARNING: cannot follow', k, v[:50])
        continue
    nk = by_desc_new[ident(k, v)][0]
    if nk != k: m[k] = nk
lost = [k for k, v in old.items() if ident(k, v) not in by_desc_new]
print('moved:', len(m), ' removed from script:', lost)
stale_ids = {k for k in lost if k not in m.values()}   # a removed shot's entries must go, or a later shot that takes its id inherits them
for k, v in sorted(m.items()): print(f'  {k} -> {v}')

def rekey(path):
    if not os.path.exists(path): return
    d = json.load(open(path))
    if not isinstance(d, dict): return
    out = {}
    for k, v in d.items():
        if k in m: out[m[k]] = v
        elif (k in m.values() and k not in m) or k in stale_ids: continue          # its old owner moved away and nothing moved in: drop stale entry
        else: out[k] = v
    # keys that moved in overwrite; keys freed by a move and not refilled are dropped above
    json.dump(out, open(path, 'w'), indent=1, ensure_ascii=False)
for p in [os.path.join(ROOT, 'review.json'), os.path.join(B, 'picks.json'), os.path.join(B, 'photo_candidates2.json'),
          os.path.join(B, 'photo_candidates.json'), os.path.join(B, 'photos', 'credits.json'), os.path.join(B, 'skipped.json')]:
    rekey(p)
# photo files: two-phase rename
moves = []
for k, nk in m.items():
    for f in glob.glob(os.path.join(B, 'photos', k + '.*')):
        tmp = f + '.remap'; os.rename(f, tmp); moves.append((tmp, os.path.join(B, 'photos', nk + os.path.splitext(f)[1])))
freed = (set(m) - set(m.values())) | stale_ids
for k in stale_ids:                               # a removed shot's id now names a new shot: its old file must not be picked up
    for f in glob.glob(os.path.join(B, 'photos', k + '.*')):
        if not f.endswith(('.remap', '.stale')): os.rename(f, f + '.stale')
for tmp, dst in moves: os.rename(tmp, dst)
# explicit {src: build/photos/<id>.ext} references in any chapter follow their file (two-phase, so swaps are safe)
import re
for f in glob.glob(os.path.join(ROOT, 'script', '*.md')):
    t = open(f).read(); t0 = t
    t = re.sub(r'(?<=\{src: )build/photos/(\d\d-\d\d-\d+)\.', lambda mo: f'build/photos/@@{m[mo.group(1)]}.' if mo.group(1) in m else mo.group(0), t)
    t = t.replace('{src: build/photos/@@', '{src: build/photos/')
    if t != t0: open(f, 'w').write(t); print('  src refs updated in', os.path.basename(f))
json.dump(m, open(os.path.join(B, 'remap_last.json'), 'w'), indent=1)
print('done')
