"""Full-film sound plan for Helike (music.json): chapter music beds, silences under quake/wave shots, effects tied to the edit.
python3 tools/soundplan.py   (reads build/timeline.json)"""
import json, re
d = json.load(open('build/timeline.json')); items = d['items']; D = d['duration']
cards = {x['chapter']: x['start'] for x in items if x['type'] == 'card'}
starts = {'00_cold_open': 0.0, **cards}; order = sorted(starts, key=starts.get)
bounds = [(c, starts[c], starts[order[i + 1]] if i + 1 < len(order) else D) for i, c in enumerate(order)]
PLAN = {'00_cold_open': [('Score L1 - Cold open', 0.0), ('Score L3 - Dread', 0.5)],
        '01_poseidon': [('Echoes of Time v2', 0.0)], '02_sybaris': [('Bittersweet', 0.0), ('Long Note Two', 0.7)],
        '03_earthshaker': [('Lightless Dawn', 0.0)], '04_warnings': [('Ossuary 2 - Turn', 0.0)],
        '05_night': [('Dark Times', 0.0)], '06_morning': [('Anguish', 0.0)], '06b_league': [('Despair and Triumph', 0.0)],
        '07_atlantis': [('Dreams Become Real', 0.0), ('Long Note One', 0.6)], '08_search': [('Lost Frontier', 0.0)],
        '09_lagoon': [('Score L2 - Revelation', 0.0)], '10_fault': [('Long Note Three', 0.0)], '11_pavlopetri': [('Eternal Hope', 0.0)],
        '12_heracleion': [('Ossuary 6 - Air', 0.0), ('Echoes of Time v2', 0.6)], '13_dayofhorror': [('Score L3 - Dread', 0.0), ('Ossuary 5 - Rest', 0.7)],
        '14_antirhodos': [('Unwritten Return', 0.0)], '15_baiae': [('Bittersweet', 0.0), ('Long Note Four', 0.55)],
        '16_caesarea': [('Lost Frontier', 0.0)], '17_kekova': [('Long Note Two', 0.0)], '18_olous': [('Ossuary 1 - A Beginning', 0.0)],
        '19_atlit': [('Lightless Dawn', 0.0)], '20_epilogue': [('Eternal Hope', 0.0), ('Score L4 - Finale', 0.45)]}
cues, fx, ducks = [], [], []
for ch, a, b in bounds:
    plan = PLAN.get(ch, [('Long Note Three', 0.0)])
    for i, (f, frac) in enumerate(plan):
        s = a + (b - a) * frac; e = a + (b - a) * plan[i + 1][1] if i + 1 < len(plan) else b
        cues.append({'file': f + '.mp3', 'start': round(max(0, s - (2.0 if i else 0.0)), 2), 'end': round(min(D, e + 2.0), 2), 'gain': 0.5, 'fade_in': 3.0 if s > 0 else 1.0, 'fade_out': 3.0, 'offset': 0})
    if ch != '00_cold_open': fx.append({'file': 'sting.wav', 'start': round(a, 2), 'gain': 0.5, 'hit': True})
run = None
for x in [x for x in items if x['type'] == 'shot']:
    t0, t1 = x['start'], x['start'] + x['dur']; dsc = (x.get('desc') or '').lower()
    if x.get('move') == 'shake' or x.get('shake'):
        fx.append({'file': 'impact.wav', 'start': round(t0, 2), 'gain': 0.7, 'hit': True}); fx.append({'file': 'rumble.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.5})
        if re.search(r'wave|water|sea', dsc): fx.append({'file': 'waves.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.45})
        if run and t0 - run[1] < 3: run[1] = t1
        else:
            if run: ducks.append(run)
            run = [t0, t1]
        continue
    if re.search(r'sea|wave|shore|harbour|bay|water|lagoon|underwater|divers?\b', dsc): fx.append({'file': 'waves.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.12})
    elif re.search(r'crowd|procession|pilgrims|feast|market|council', dsc): fx.append({'file': 'crowd.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.12})
    elif re.search(r'march|hoplites|soldiers|legionaries|army', dsc): fx.append({'file': 'march.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.16})
    elif re.search(r'fire|burn|flame', dsc): fx.append({'file': 'fire.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.16})
    elif x.get('grade') in ('ash', 'night') or re.search(r'ruin|rubble|wind', dsc): fx.append({'file': 'wind.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.12})
    if x.get('kind') == 'footage' and re.search(r'counter', dsc): fx.append({'file': 'sub.wav', 'start': round(t0, 2), 'gain': 0.6, 'hit': True})
if run: ducks.append(run)
ducks = [[round(a - 0.2, 2), round(b, 2), 0.0] for a, b in ducks]
# thin hits so no two land within 3 s
hits = sorted([f for f in fx if f.get('hit')], key=lambda f: f['start']); keep = []
for h in hits:
    if not keep or h['start'] - keep[-1]['start'] >= 3: keep.append(h)
fx = sorted([f for f in fx if not f.get('hit')] + keep, key=lambda s: s['start'])
m = {'credit': 'Music by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0; original score cues generated for this channel',
     'cues': sorted(cues, key=lambda c: c['start']), 'sfx': fx, 'ducks': ducks}
json.dump(m, open('music.json', 'w'), indent=1); print(len(cues), 'cues', len(fx), 'fx', len(ducks), 'silences')
