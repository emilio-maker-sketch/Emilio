"""Lay a custom score over a stretch of the film (run after `edit.py sound`, before `edit.py audio`).

score.json: {"until": seconds, "cues": [{"file", "start", "end", "gain", "fade_in", "fade_out"}],
             "silence": [[start, end], ...]}
Library cues that start before "until" are replaced by the score; cues after it are kept (trimmed to start after it).
A silence window drops the music out completely (OpenMontage edit rule: one held silence at the emotional centre)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sc = json.load(open(os.path.join(ROOT, 'score.json'))); mp = json.load(open(os.path.join(ROOT, 'music.json')))
U = sc['until']; keep = []
for c in mp['cues']:
    if c['start'] < U:
        if c['end'] > U + 4: c = dict(c, start=U - 1.0, fade_in=3.0); keep.append(c)   # a library cue that runs on fades in after the score
    else: keep.append(c)
mp['cues'] = sc['cues'] + keep
mp['ducks'] = [d for d in mp.get('ducks', []) if not (d[0] < U)] + [[a, b, 0.0] for a, b in sc.get('silence', [])] + sc.get('ducks', [])
json.dump(mp, open(os.path.join(ROOT, 'music.json'), 'w'), indent=1)
print('score laid:', len(sc['cues']), 'cues,', len(sc.get('silence', [])), 'silence windows, until', U)
