"""Sound plan for The Lost Tomb of Alexander (music.json).
Music: one or two tracks per chapter chosen for its mood, crossfaded; a silence under the nose-break.
Effects: only where the picture makes the sound (bells, splash, crack, door, fire, wave, marching), each under 3 s.
No ambience beds, no chapter stings, no transition whooshes.   python3 tools/soundplan.py"""
import json
d = json.load(open('build/timeline.json')); items = d['items']; D = d['duration']
cards = {x['chapter']: x['start'] for x in items if x['type'] == 'card'}
starts = {'00_cold_open': 0.0, **cards}; order = sorted(starts, key=starts.get)
bounds = [(c, starts[c], starts[order[i + 1]] if i + 1 < len(order) else D) for i, c in enumerate(order)]
PLAN = {'00_cold_open': [('Score L1 - Cold open', 0.0), ('Score L3 - Dread', 0.62)],
        '01_babylon': [('Anguish', 0.0), ('Echoes of Time v2', 0.55)],
        '02_carriage': [('Dreams Become Real', 0.0)],
        '03_hijack': [('Lost Frontier', 0.0)],
        '04_nile': [('Dark Times', 0.0), ('Ossuary 5 - Rest', 0.78)],
        '05_memphis': [('Eternal Hope', 0.0)],
        '06_sema': [('Ossuary 6 - Air', 0.0)],
        '07_gold': [('Ossuary 2 - Turn', 0.0)],
        '07b_cleopatra': [('Bittersweet', 0.0)],
        '08_romans': [('Unwritten Return', 0.0), ('Long Note One', 0.55)],
        '09_sealed': [('Lightless Dawn', 0.0), ('Score L3 - Dread', 0.58), ('Long Note Two', 0.86)],
        '10_hunters': [('Ossuary 1 - A Beginning', 0.0), ('Long Note Three', 0.62)],
        '11_shallalat': [('Score L2 - Revelation', 0.0)],
        '12_ending': [('Long Note Four', 0.0), ('Score L4 - Finale', 0.4)]}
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
    if src.endswith('c_mule.mp4'): add('bells.wav', t0 + 0.3, 1.6, 0.3)
    elif src.endswith('c_wading.mp4'): add('waves.wav', t0, 2.5, 0.22)
    elif src.endswith('c_army.mp4'): add('march.wav', t0, 2.5, 0.18)
    elif src.endswith('c_fire.mp4'): add('fire.wav', t0, 3.0, 0.22)
    elif src.endswith('c_365_wave.mp4'): add('impact.wav', t0 + 0.4, 1.5, 0.45); add('waves.wav', t0, 3.0, 0.3)
    elif src.endswith('r_doors2.png'): add('thud.wav', t0 + 0.8, 1.2, 0.5)
    elif src.endswith('s10_waiter.png'): add('dig.wav', t0 + 0.3, 2.0, 0.25)
    if src.endswith('c_touch.mp4') or 'a piece of the nose broke off' in at:
        tc = t0 + (1.6 if src.endswith('c_touch.mp4') else 0.2)
        add('stone.wav', tc, 1.0, 0.55); ducks.append([round(tc - 0.1, 2), round(tc + 1.6, 2), 0.0])
json.dump({'credit': 'Music by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0', 'cues': cues, 'sfx': fx, 'ducks': ducks}, open('music.json', 'w'), indent=1)
print(len(cues), 'cues', len(fx), 'effects', len(ducks), 'silences')
