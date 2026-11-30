"""Picture-matches-words check: flags every picture that is on screen while the narration names a different place.

  python3 tools/placecheck.py        (after edit.py plan) -> build/placecheck.txt

Each place group lists the names that count as the same place (a site, its modern name, its region).
A picture passes when the place it shows (from its description, lower third and search query) shares a group with
a place spoken while it is on screen, or when nothing it shows or nothing spoken is a known place.
"""
import os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'build')
GROUPS = json.load(open(os.path.join(ROOT, 'places.json')))
OK = json.load(open(os.path.join(ROOT, 'placecheck_ok.json'))) if os.path.exists(os.path.join(ROOT, 'placecheck_ok.json')) else {}   # reviewed by eye: shot id -> why it is right

def found(text):
    t = ' ' + text.lower() + ' '; out = set()
    for g, names in GROUPS.items():
        for n in names:
            if re.search(r'(?<![a-z])' + re.escape(n.lower()) + r'(?![a-z])', t): out.add(g); break
    return out

def main():
    tl = json.load(open(os.path.join(B, 'timeline.json'))); caps = json.load(open(os.path.join(B, 'captions.json')))
    shots = {s['id']: s for s in json.load(open(os.path.join(ROOT, 'shots.json')))}
    rows, bad = [], 0
    for x in tl['items']:
        if x['type'] != 'shot' or x['kind'] not in ('photo', 'still', 'vid'): continue
        s = shots.get(x['sid'], {}); shown = found(' '.join([x.get('desc', ''), ' '.join(s.get('lt', [])), s.get('q', '')]))
        a, b = x['start'] + 0.3, x['start'] + x['dur'] - 0.3
        said = ' '.join(c[2] for c in caps if c[1] > a and c[0] < b)
        # only the words actually spoken while the picture is up (proportional position within each caption sentence)
        words = []
        for c0, c1, tx in caps:
            if c1 <= a or c0 >= b: continue
            n = len(tx); i0 = int(n * max(0, (a - c0) / (c1 - c0))); i1 = int(n * min(1, (b - c0) / (c1 - c0)))
            words.append(tx[i0:i1])
        spoken = found(' '.join(words))
        if shown and spoken and not (shown & spoken) and x['sid'] not in OK:
            bad += 1; m, sec = divmod(int(x['start']), 60)
            rows.append(f"{m:02d}:{sec:02d} {x['id']}: shows {sorted(shown)} while saying {sorted(spoken)}\n      picture: {x.get('desc','')[:90]}\n      words:   {' '.join(words)[:200]}")
    open(os.path.join(B, 'placecheck.txt'), 'w').write('\n'.join(rows) + '\n')
    print('\n'.join(rows)); print(bad, 'pictures show a different place from the one being named')

if __name__ == '__main__': main()
