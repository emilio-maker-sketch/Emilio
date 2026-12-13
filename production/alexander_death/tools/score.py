"""Lay a custom score over stretches of the film (run after `edit.py sound`, before `edit.py audio`).

score.json: {"until": seconds (optional: a window from 0), "windows": [[a, b], ...] (optional),
             "cues": [{"file", "start", "end", "gain", "fade_in", "fade_out", "offset"}], "silence": [[start, end], ...]}
Library cues are cut out of every window (the pieces outside a window are kept, faded) and the score cues are laid in.
A silence window drops the music out completely (OpenMontage edit rule: one held silence at the emotional centre)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sc = json.load(open(os.path.join(ROOT, 'score.json'))); mp = json.load(open(os.path.join(ROOT, 'music.json')))
W = sorted(([[0.0, sc['until']]] if sc.get('until') else []) + sc.get('windows', []))
def outside(c):
    pieces = [(c['start'], c['end'])]
    for a, b in W:
        nxt = []
        for s, e in pieces:
            if e <= a or s >= b: nxt.append((s, e)); continue
            if s < a - 3: nxt.append((s, a + 1.0))          # runs into the window: fades out as the score arrives
            if e > b + 4: nxt.append((b - 1.0, e))          # runs on after it: fades back in
        pieces = nxt
    out = []
    for s, e in pieces:
        d = dict(c, start=round(s, 3), end=round(e, 3))
        if s != c['start']: d['fade_in'] = 3.0; d['offset'] = c.get('offset', 0.0) + (s - c['start'])
        if e != c['end']: d['fade_out'] = 2.5
        out.append(d)
    return out
keep = [p for c in mp['cues'] for p in outside(c)]
mp['cues'] = sorted(sc['cues'] + keep, key=lambda c: c['start'])
inw = lambda t: any(a <= t < b for a, b in W)
mp['ducks'] = [d for d in mp.get('ducks', []) if not inw(d[0])] + [[a, b, 0.0] for a, b in sc.get('silence', [])] + sc.get('ducks', [])
json.dump(mp, open(os.path.join(ROOT, 'music.json'), 'w'), indent=1)
print('score laid:', len(sc['cues']), 'cues in', len(W), 'windows,', len(sc.get('silence', [])), 'silence windows')
