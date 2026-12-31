"""Satellite map scenes for the Pompeii film (MapPro, real coordinates). Each scene spans a range of sentences:
it starts at sentence `s0` (minus film.LEADIN) and ends where sentence `s1` ends, so it drops into shots.json as
{"s": s0, "clip": "build/maps/<name>.mp4"} and the next shot starts at sentence s1 + 1.

python3 tools/maps_pp.py [name ...]     render build/maps/<name>.mp4
python3 tools/maps_pp.py stills         key frames -> build/maps/sheet.jpg
"""
import os, sys, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docgfx as G
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'maps'); os.makedirs(OUT, exist_ok=True)
TL = json.load(open(os.path.join(ROOT, 'build', 'timeline.json')))
SENTS = [s for c in TL['chapters'] for p in c['paras'] for s in p['s']]
FPS, LEADIN = 30, 0.12

POM = (14.485, 40.749); VES = (14.426, 40.821); HER = (14.347, 40.806); NAP = (14.250, 40.840); MIS = (14.083, 40.780)
STA = (14.483, 40.700); NUC = (14.660, 40.745); CAP = (14.243, 40.551); CUM = (14.053, 40.848); PUT = (14.121, 40.823)
OST = (12.292, 41.756); ROMA = (12.496, 41.903)
BAY = [13.85, 14.85, 40.45, 41.0]
def ll(p): return {'lon': p[0], 'lat': p[1]}
GOLD = [255, 198, 64]

SCENES = {
 'bay': dict(s=(1, 1), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.35, 40.76)), 'z': 1.0}, {'t': 5.2, **ll((14.45, 40.77)), 'z': 1.55}],
             places=[{'text': 'Pompeii', **ll(POM), 'style': 'major', 't': 0.6, 'off': [46, 60]},
                     {'text': 'Vesuvius', **ll(VES), 't': 1.4, 'off': [-60, -70]}],
             regions=[{'text': 'Bay of Naples', **ll((14.22, 40.70)), 'size': 40, 't': 2.2}]),
 'amph': dict(s=(19, 19), bounds=[14.40, 14.60, 40.70, 40.80], zmax=12,
             cam=[{'t': 0, **ll((14.488, 40.752)), 'z': 1.0}, {'t': 8.0, **ll((14.492, 40.751)), 'z': 1.35}],
             places=[{'text': 'Amphitheatre', 'sub': 'built about 70 BC', **ll((14.4950, 40.7510)), 'style': 'major', 't': 0.6, 'off': [60, -80]},
                     {'text': 'Forum', **ll((14.4847, 40.7490)), 't': 0.3, 'off': [-60, 70]}]),
 'misenum': dict(s=(30, 31), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.30, 40.77)), 'z': 1.15}, {'t': 15.5, **ll((14.25, 40.78)), 'z': 1.25}],
             places=[{'text': 'Misenum', 'sub': 'base of the Roman fleet', **ll(MIS), 'style': 'major', 't': 0.4, 'off': [-60, -70]},
                     {'text': 'Pompeii', **ll(POM), 't': 1.4, 'off': [46, 60]},
                     {'text': 'Vesuvius', **ll(VES), 't': 2.0, 'off': [50, -60]}],
             routes=[{'pts': [list(MIS), list(POM)], 'bend': 0.12, 'style': 'sea', 't': 2.6, 'len': 2.4, 'label': 'about 30 km across the bay', 'lpos': 0.35, 'arrow': False}]),
 'roads': dict(s=(67, 67), bounds=BAY, zmax=12,
             cam=[{'t': 0, **ll((14.52, 40.74)), 'z': 2.0}, {'t': 5.2, **ll((14.53, 40.735)), 'z': 2.2}],
             places=[{'text': 'Pompeii', **ll(POM), 'style': 'major', 't': 0.1, 'off': [-60, -70]},
                     {'text': 'Nuceria', **ll(NUC), 't': 0.8, 'off': [40, -60]}, {'text': 'Stabiae', **ll(STA), 't': 1.6, 'off': [-60, 60]}],
             routes=[{'pts': [list(POM), list(NUC)], 'bend': 0.05, 'style': 'land', 't': 0.6, 'len': 1.4},
                     {'pts': [list(POM), list(STA)], 'bend': -0.08, 'style': 'land', 't': 1.4, 'len': 1.4}]),
 'voyage': dict(s=(90, 90), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.25, 40.78)), 'z': 1.2}, {'t': 6.2, **ll((14.32, 40.76)), 'z': 1.3}],
             places=[{'text': 'Misenum', **ll(MIS), 'style': 'major', 't': 0.2, 'off': [-60, -70]}, {'text': 'Vesuvius', **ll(VES), 't': 0.4, 'off': [-50, -70]}],
             routes=[{'pts': [list(MIS), [14.20, 40.73], [14.33, 40.76], [14.40, 40.77]], 'style': 'sea', 't': 0.6, 'len': 4.6}]),
 'stabiae': dict(s=(97, 97), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.35, 40.76)), 'z': 1.4}, {'t': 7.0, **ll((14.44, 40.73)), 'z': 1.9}],
             places=[{'text': 'Stabiae', 'sub': 'villa of Pomponianus', **ll(STA), 'style': 'major', 't': 0.4, 'off': [-70, 70]},
                     {'text': 'Pompeii', **ll(POM), 't': 0.9, 'off': [46, -60]}, {'text': 'Vesuvius', **ll(VES), 't': 0.2, 'off': [-50, -70]}],
             routes=[{'pts': [list(MIS), [14.20, 40.73], [14.33, 40.76], [14.40, 40.75], list(STA)], 'style': 'sea', 't': 0.0, 'len': 3.6}]),
 'hercmap': dict(s=(116, 117), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.42, 40.79)), 'z': 1.7}, {'t': 11.0, **ll((14.42, 40.78)), 'z': 1.5}],
             places=[{'text': 'Herculaneum', **ll(HER), 'style': 'major', 't': 0.4, 'off': [-70, -70]}, {'text': 'Vesuvius', **ll(VES), 't': 0.2, 'off': [40, -70]},
                     {'text': 'Pompeii', **ll(POM), 't': 0.8, 'off': [46, 60]}],
             areas=[{'pts': [[14.43, 40.80], [14.62, 40.74], [14.70, 40.66], [14.58, 40.62], [14.45, 40.70]], 'label': 'pumice fall', 'lpos': [14.58, 40.69], 't': 5.4, 'color': [230, 230, 230]}],
             note='Pumice fall area approximate'),
 'capri': dict(s=(141, 141), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.20, 40.72)), 'z': 1.05}, {'t': 6.0, **ll((14.22, 40.66)), 'z': 1.25}],
             places=[{'text': 'Misenum', **ll(MIS), 'style': 'major', 't': 0.0, 'off': [-60, -70]}, {'text': 'Capri', **ll(CAP), 't': 0.6, 'off': [50, 60]},
                     {'text': 'Vesuvius', **ll(VES), 't': 0.0, 'off': [40, -70]}]),
 'survivors': dict(s=(160, 160), bounds=[11.9, 15.2, 40.3, 42.1], zmax=9,
             cam=[{'t': 0, **ll((14.30, 40.80)), 'z': 2.0}, {'t': 9.0, **ll((13.6, 41.2)), 'z': 1.05}, {'t': 18.5, **ll((13.4, 41.3)), 'z': 1.0}],
             places=[{'text': 'Pompeii', **ll(POM), 'style': 'major', 't': 0.2, 'off': [46, 60]}, {'text': 'Naples', **ll(NAP), 't': 6.0, 'off': [-30, 60]},
                     {'text': 'Cumae', **ll(CUM), 't': 8.0, 'off': [-60, -60]}, {'text': 'Puteoli', **ll(PUT), 't': 9.5, 'off': [40, -70]},
                     {'text': 'Ostia', 'sub': 'port of Rome', **ll(OST), 't': 12.5, 'off': [-60, -60]}],
             routes=[{'pts': [list(POM), list(NAP)], 'bend': 0.1, 'style': 'land', 't': 6.0, 'len': 1.2}, {'pts': [list(POM), list(CUM)], 'bend': 0.12, 'style': 'land', 't': 8.0, 'len': 1.4},
                     {'pts': [list(POM), list(PUT)], 'bend': 0.08, 'style': 'land', 't': 9.5, 'len': 1.4}, {'pts': [list(POM), list(OST)], 'bend': 0.15, 'style': 'land', 't': 12.5, 'len': 2.4}]),
 'redzone': dict(s=(224, 225), bounds=BAY, zmax=11,
             cam=[{'t': 0, **ll((14.43, 40.81)), 'z': 1.7}, {'t': 15.0, **ll((14.43, 40.80)), 'z': 1.35}],
             places=[{'text': 'Vesuvius', **ll(VES), 'style': 'major', 't': 0.2, 'off': [50, -70]}, {'text': 'Naples', **ll(NAP), 't': 0.8, 'off': [-50, -60]}],
             areas=[{'pts': [[14.30, 40.88], [14.44, 40.90], [14.56, 40.87], [14.60, 40.80], [14.55, 40.73], [14.45, 40.71], [14.34, 40.74], [14.28, 40.80]],
                     'label': 'Red zone', 'lpos': [14.43, 40.86], 't': 0.6, 'color': [230, 50, 40]}],
             note='Red zone outline approximate'),
}

def render(name, still=None):
    sc = SCENES[name]; s0, s1 = sc['s']; t0 = SENTS[s0][0] - LEADIN; t1 = SENTS[s1][1] + 0.6; dur = t1 - t0
    spec = {'type': 'map', 'bounds': sc['bounds'], 'basemap': 'satellite', 'zmax': sc.get('zmax', 8), 'cam': sc['cam']}
    for k in ('places', 'regions', 'areas', 'routes'): spec[k] = sc.get(k, [])
    if sc.get('note'): spec['note'] = sc['note']
    cache = os.path.join(OUT, 'base_%s_z%d.jpg' % ('_'.join(str(v) for v in sc['bounds']), sc.get('zmax', 8)))
    m = G.MapPro(spec, {}, cache)
    if still is not None: return m.frame(min(still, dur) / dur, dur)
    path = os.path.join(OUT, f'{name}.mp4'); n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(np.clip(m.frame(k / n, dur), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(path, round(dur, 2), flush=True)

if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['stills']:
        tiles = []
        for name in SCENES:
            for f in (0.5, 0.95):
                sc = SCENES[name]; d = SENTS[sc['s'][1]][1] + 0.6 - SENTS[sc['s'][0]][0]
                fr = cv2.resize(render(name, d * f).astype(np.uint8)[..., ::-1], (640, 360)); cv2.putText(fr, name, (8, 26), 0, 0.8, (0, 255, 255), 2); tiles.append(fr)
        while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(os.path.join(OUT, 'sheet.jpg'), np.vstack([np.hstack(tiles[r:r + 3]) for r in range(0, len(tiles), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 82]); print('sheet')
    else:
        for n in (args or list(SCENES)): render(n)
