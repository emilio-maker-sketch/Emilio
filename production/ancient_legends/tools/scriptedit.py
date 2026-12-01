"""Small, checked edits to script/*.md shot lines, addressed by a unique substring of the shot description.
  after(ch, key, line) / before(ch, key, line): insert a new shot line next to the one whose text contains key
  setat(ch, key, phrase): set or replace that shot's {at: ...} anchor (phrase must occur in the paragraph narration)
  replace(ch, key, line): replace the whole shot line
Every anchor phrase is checked against the narration paragraph the shot belongs to."""
import re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(ch): p = os.path.join(ROOT, 'script', ch + '.md'); return p, open(p).read().split('\n')
def _find(L, key):
    hits = [i for i, l in enumerate(L) if l.startswith('>') and key in l]
    assert len(hits) == 1, f'{key!r}: {len(hits)} matches'; return hits[0]
def _para(L, i):
    j = i
    while L[j].startswith('>'): j -= 1
    return L[j]
def _check(L, i, line):
    m = re.search(r'\{at: ([^}]*)\}', line)
    if m: assert m.group(1) in _para(L, i), f'anchor not in narration: {m.group(1)!r}'
def after(ch, key, line):
    p, L = _load(ch); i = _find(L, key); _check(L, i, line); L.insert(i + 1, line); open(p, 'w').write('\n'.join(L))
def before(ch, key, line):
    p, L = _load(ch); i = _find(L, key); _check(L, i, line); L.insert(i, line); open(p, 'w').write('\n'.join(L))
def replace(ch, key, line):
    p, L = _load(ch); i = _find(L, key); _check(L, i, line); L[i] = line; open(p, 'w').write('\n'.join(L))
def setat(ch, key, phrase):
    p, L = _load(ch); i = _find(L, key); l = L[i]
    l = re.sub(r'\s*\{at: [^}]*\}', '', l)
    l = re.sub(r'(\{src:[^}]*\}|\[q:[^\]]*\]|\{in:[^}]*\})', lambda mo: mo.group(0), l)
    # insert the anchor right after the description's src/q tags, before any LT
    if '{LT:' in l: l = l.replace(' {LT:', f' {{at: {phrase}}} {{LT:', 1)
    else: l = l + f' {{at: {phrase}}}'
    _check(L, i, l); L[i] = l; open(p, 'w').write('\n'.join(L))

def check_order(ch):
    """Anchors inside each paragraph must appear in the narration in the same order as the shot lines."""
    p, L = _load(ch); bad = []; para = None; last = -1
    for i, l in enumerate(L):
        if not l.strip() or l.startswith('#'): continue
        if not l.startswith('>'): para = l; last = -1; continue
        m = re.search(r'\{at: ([^}]*)\}', l)
        if not m: continue
        pos = para.find(m.group(1))
        if pos < 0: bad.append((i + 1, 'anchor missing', m.group(1)))
        elif pos < last: bad.append((i + 1, 'out of order', m.group(1)))
        last = max(last, pos)
    return bad
