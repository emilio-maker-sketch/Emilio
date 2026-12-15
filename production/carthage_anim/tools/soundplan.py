"""Sound plan for 390 Skulls (Cartagena) (music.json).
Music: one or two tracks per chapter chosen for its mood, crossfaded; a silence under the nose-break.
Effects: only where the picture makes the sound (bells, splash, crack, door, fire, wave, marching), each under 3 s.
No ambience beds, no chapter stings, no transition whooshes.   python3 tools/soundplan.py"""
import json
d = json.load(open('build/timeline.json')); items = d['items']; D = d['duration']
cards = {x['chapter']: x['start'] for x in items if x['type'] == 'card'}
starts = {'00_cold_open': 0.0, **cards}; order = sorted(starts, key=starts.get)
bounds = [(c, starts[c], starts[order[i + 1]] if i + 1 < len(order) else D) for i, c in enumerate(order)]
PLAN = {'01_new_city': [('Eternal Hope', 0.0), ('Dreams Become Real', 0.5)],
        '02_hannibal': [('Lost Frontier', 0.0)]}
cues, fx, ducks = [], [], []
for ch, a, b in bounds:
    plan = PLAN.get(ch, [('Long Note Three', 0.0)])
    for i, (f, frac) in enumerate(plan):
        s = a + (b - a) * frac; e = a + (b - a) * plan[i + 1][1] if i + 1 < len(plan) else b
        cues.append({'file': f + '.mp3', 'start': round(max(0, s - (2.5 if i else 0.0)), 2), 'end': round(min(D, e + 2.5), 2), 'gain': 0.5, 'fade_in': 3.0 if s > 0 else 1.0, 'fade_out': 3.0, 'offset': 0})
def add(f, t, dur, g):
    c = {'file': f, 'start': round(t, 2), 'gain': g}
    if f in ('waves.wav', 'march.wav', 'fire.wav', 'dig.wav'): c['end'] = round(t + dur, 2)   # short bed with fades; hits play once
    fx.append(c)
shots = [x for x in items if x['type'] == 'shot']
for x in shots:
    src = x.get('src') or ''; t0 = x['start']; at = (x.get('at') or '').lower()
    pass
json.dump({'credit': 'Music by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0', 'cues': cues, 'sfx': fx, 'ducks': ducks}, open('music.json', 'w'), indent=1)
print(len(cues), 'cues', len(fx), 'effects', len(ducks), 'silences')
