"""Full-film sound plan: keeps the hand-made cold-open cues, then lays chapter music, quake silences and effects from the timeline."""
import json, re
d = json.load(open('build/timeline.json')); items = d['items']; D = d['duration']
m = json.load(open('music.json')); COLD_END = 142.7
cues = [c for c in m['cues'] if c['start'] < COLD_END - 0.5]; fx = [s for s in m['sfx'] if s['start'] < COLD_END]; ducks = [x for x in m.get('ducks', []) if x[0] < COLD_END]
for c in cues: c['end'] = min(c['end'], COLD_END + 1.0)
chs = {x['chapter']: x['start'] for x in items if x['type'] == 'card'}
order = sorted(chs, key=chs.get); bounds = [(c, chs[c], chs[order[i + 1]] if i + 1 < len(order) else D) for i, c in enumerate(order)]
PLAN = {'01_crown': [('Echoes of Time v2', 0.0), ('Dreams Become Real', 0.45), ('Long Note Two', 0.86)],
        '02_kings': [('Lightless Dawn', 0.0), ('Long Note Three', 0.55)], '03_trajan': [('Lost Frontier', 0.0), ('Ossuary 1 - A Beginning', 0.62)], '04_reborn': [('Eternal Hope', 0.0)], '05_golden': [('Bittersweet', 0.0)],
        '06_festival': [('Unwritten Return', 0.0)], '07_fire': [('Long Note Four', 0.0), ('Ossuary 5 - Rest', 0.78)], '08_cityofgod': [('Ossuary 6 - Air', 0.0)],
        '09_persia': [('Despair and Triumph', 0.0)], '10_plague': [('Ossuary 2 - Turn', 0.0)], '11_centuries': [('Score L2 - Revelation', 0.0)],
        '12_baybars': [('Dark Times', 0.0)], '13_2023': [('Long Note One', 0.0), ('Score L4 - Finale', 0.62)]}
for ch, a, b in bounds:
    if ch == '01_crown':
        a2 = a; a = a2
    plan = PLAN.get(ch, [('Long Note Three', 0.0)])
    for i, (f, frac) in enumerate(plan):
        s = a + (b - a) * frac; e = a + (b - a) * plan[i + 1][1] if i + 1 < len(plan) else b
        cues.append({'file': f + '.mp3', 'start': round(s - (2.0 if i else 0.0), 2), 'end': round(e + 2.0, 2), 'gain': 0.5, 'fade_in': 3.0, 'fade_out': 3.0, 'offset': 0})
    fx.append({'file': 'sting.wav', 'start': round(a, 2), 'gain': 0.5, 'hit': True})
shots = [x for x in items if x['type'] == 'shot' and x['start'] >= COLD_END]
run = None
for x in shots:
    t0, t1 = x['start'], x['start'] + x['dur']; dsc = x.get('desc', '').lower()
    if x.get('shake'):
        fx.append({'file': 'impact.wav', 'start': round(t0, 2), 'gain': 0.7, 'hit': True}); fx.append({'file': 'rumble.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.5})
        run = [run[0], t1] if run and t0 - run[1] < 3 else (ducks.append(run) if run else None) or [t0, t1]
        continue
    if re.search(r'fire|burn|flame|ember', dsc): fx.append({'file': 'fire.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.18})
    elif re.search(r'crowd|festival|market|riot|jeer|gossip', dsc): fx.append({'file': 'crowd.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.14})
    elif re.search(r'march|army|cavalry|horsemen', dsc): fx.append({'file': 'march.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.18})
    elif x.get('grade') == 'ash' or re.search(r'ruin|rubble|snow|winter', dsc): fx.append({'file': 'wind.wav', 'start': round(t0, 2), 'end': round(t1, 2), 'gain': 0.14})
    if x.get('kind') == 'footage' and 'counter' in dsc: fx.append({'file': 'sub.wav', 'start': round(t0, 2), 'gain': 0.6, 'hit': True})
if run: ducks.append(run)
ducks = [[round(a - 0.2, 2), round(b, 2), 0.0] if isinstance(a, float) else [a, b, 0.0] for a, b, *_ in [r if len(r) > 2 else r + [0] for r in ducks]]
m.update(cues=sorted(cues, key=lambda c: c['start']), sfx=sorted(fx, key=lambda s: s['start']), ducks=ducks)
json.dump(m, open('music.json', 'w'), indent=1); print(len(cues), 'cues', len(fx), 'fx', len(ducks), 'silences')
