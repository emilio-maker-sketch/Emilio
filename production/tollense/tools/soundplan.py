"""Sound plan for 390 Skulls (Cartagena) (music.json).
Music: one or two tracks per chapter chosen for its mood, crossfaded; a silence under the nose-break.
Effects: only where the picture makes the sound (bells, splash, crack, door, fire, wave, marching), each under 3 s.
No ambience beds, no chapter stings, no transition whooshes.   python3 tools/soundplan.py"""
import json
d = json.load(open('build/timeline.json')); items = d['items']; D = d['duration']
cards = {x['chapter']: x['start'] for x in items if x['type'] == 'card'}
starts = {'00_cold_open': 0.0, **cards}; order = sorted(starts, key=starts.get)
bounds = [(c, starts[c], starts[order[i + 1]] if i + 1 < len(order) else D) for i, c in enumerate(order)]
PLAN = {'00_cold_open': [('Score L1 - Cold open', 0.0), ('Score L2 - Revelation', 0.62)],
        '01_hollow': [('Ossuary 6 - Air', 0.0), ('Score L3 - Dread', 0.5)],
        '02_new_city': [('Eternal Hope', 0.0), ('Dreams Become Real', 0.5)],
        '03_hannibal': [('Lost Frontier', 0.0)],
        '04_general': [('Unwritten Return', 0.0), ('Long Note One', 0.6)],
        '05_seven_days': [('Echoes of Time v2', 0.0), ('Ossuary 2 - Turn', 0.6)],
        '06_walls': [('Despair and Triumph', 0.0)],
        '07_lagoon': [('Lightless Dawn', 0.0)],
        '08_custom': [('Dark Times', 0.0), ('Anguish', 0.55)],
        '09_after': [('Long Note Two', 0.0), ('Bittersweet', 0.45), ('Score L3 - Dread', 0.88)],
        '10_mutiny': [('Ossuary 1 - A Beginning', 0.0), ('Dark Times', 0.62)],
        '11_roman_city': [('Ossuary 5 - Rest', 0.0)],
        '12_skulls': [('Long Note Three', 0.0), ('Score L2 - Revelation', 0.6)],
        '13_dna': [('Long Note Four', 0.0), ('Score L4 - Finale', 0.55)]}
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
