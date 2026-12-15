"""Exact subtitles from the locked narration timings (build/timeline3d.json) -> build/Tollense_subtitles_en.srt"""
import json, os, re, textwrap
R = os.path.join(os.path.dirname(__file__), '..')
d = json.load(open(os.path.join(R, 'build/timeline3d.json')))
fmt = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round((t - int(t)) * 1000) % 1000)
cues = []
for c in d['chapters']:
    for a, b, txt in c['s']:
        words = txt.split()
        if len(txt) <= 84: parts = [txt]
        else:   # split long sentences at a comma or midpoint, times by character share
            k = len(words) // 2; m = [i for i, w in enumerate(words[:-2]) if w.endswith(',') and 3 < i < len(words) - 3]
            if m: k = min(m, key=lambda i: abs(i - len(words) / 2)) + 1
            parts = [' '.join(words[:k]), ' '.join(words[k:])]
        tot = sum(len(p) for p in parts); t = a
        for p in parts:
            e = t + (b - a) * len(p) / tot; cues.append((t, e, '\n'.join(textwrap.wrap(p, 42)))); t = e
out = os.path.join(R, 'build', 'Tollense_subtitles_en.srt')
open(out, 'w').write('\n'.join(f'{i}\n{fmt(a)} --> {fmt(b)}\n{t}\n' for i, (a, b, t) in enumerate(cues, 1)))
print(len(cues), 'cues')
