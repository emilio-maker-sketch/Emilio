"""Global timeline for the 3D film: chapter start times (with a title gap) and sentence times.
Writes world/cues.js and build/timeline3d.json (used by the audio mix)."""
import json, glob, os
LEAD, GAP, TAIL = 0.8, 2.4, 5.0
R = os.path.join(os.path.dirname(__file__), '..')
chs, t = [], LEAD
for f in sorted(glob.glob(os.path.join(R, 'build/narration/*.json'))):
    r = json.load(open(f)); c = {'id': r['id'], 'title': r['title'], 't0': round(t, 3), 'paras': [], 's': []}
    pt = t
    for p in r['paras']:
        c['paras'].append({'wav': p['wav'], 't0': round(pt, 3), 'dur': p['dur']})
        for s in p['sentences']: c['s'].append([round(pt + s['start'], 3), round(pt + s['end'], 3), s['text']])
        pt += p['dur']
    c['dur'] = round(pt - t, 3); chs.append(c); t = pt + GAP
total = round(t - GAP + TAIL, 3)
json.dump({'lead': LEAD, 'gap': GAP, 'total': total, 'chapters': chs}, open(os.path.join(R, 'build/timeline3d.json'), 'w'), indent=1)
open(os.path.join(R, 'world/cues.js'), 'w').write('export const TOTAL = %s;\nexport const CH = %s;\n' % (total, json.dumps(
    [{'id': c['id'], 'title': c['title'], 't0': c['t0'], 'dur': c['dur'], 's': [[a, b] for a, b, _ in c['s']]} for c in chs])))
print('total', total, 'min', round(total / 60, 2))
for c in chs: print(c['id'], c['t0'], len(c['s']))
