"""Insert shot lines into the script by anchoring on an existing shot's src name.
python3 tools/addshots.py ops.json      ops: [op, chapter_prefix, src_key, arg, (crop)]
  after/before: arg is the full shot line;  at: arg is the spoken phrase to pin the shot to (replaces any {at:});
  detail: a closer view of src_key placed right after it, pinned to arg, optional crop "x0,y0,x1,y1"."""
import json, sys, glob, re
ops = json.load(open(sys.argv[1]))
for op in ops:
    kind, pre, key, arg = op[:4]; f = glob.glob(f'script/{pre}*.md')[0]; L = open(f).read().split('\n')
    idx = [i for i, l in enumerate(L) if l.startswith('>') and (key[1:] in l if key.startswith('~') else re.search(r'/' + re.escape(key) + r'\.(png|jpg|mp4)\}', l))]
    if len(idx) != 1: raise SystemExit(f'{pre}/{key}: {len(idx)} matches')
    i = idx[0]
    if kind == 'after': L.insert(i + 1, arg)
    elif kind == 'before': L.insert(i, arg)
    elif kind == 'at':
        L[i] = re.sub(r'\s*\{at: [^}]*\}', '', L[i]); L[i] = re.sub(r'(\{src: [^}]+\})', r'\1 {at: ' + arg + '}', L[i], count=1)
    elif kind == 'detail':
        grade = L[i].split('|')[3].strip(); crop = op[4] if len(op) > 4 else '0.22,0.18,0.78,0.74'
        L.insert(i + 1, f'> CU | slow push | detail | {grade} | | crop={crop} · closer view {{at: {arg}}}')
    open(f, 'w').write('\n'.join(L))
print(len(ops), 'ops applied')
