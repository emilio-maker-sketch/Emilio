"""Satellite map scenes for the Tollense film (replace the 3D map sheet).

python3 tools/maps2.py [n ...]        render build/maps/mNN.mp4 (all, or the listed scenes)
python3 tools/maps2.py stills         one frame per key moment -> build/maps/sheet.jpg

Each scene covers a map segment of the 3D timeline (camera keys in world/main.js), plus the cross-fade margin used
by photo_inserts.py (XF/2 before and after), so it drops in as an insert with {"clip": "build/maps/mNN.mp4"}.
MapPro (tools/docgfx.py) draws: NASA Blue Marble / Sentinel-2 imagery, real coordinates, routes, areas, pins.
Times below are FILM seconds; they are converted to scene time here. Chapter cards that fall inside a scene are
redrawn exactly like the page's #card (Cinzel title, gold kicker and underline) so the card survives the insert.
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docgfx as G, docstyle as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'maps'); os.makedirs(OUT, exist_ok=True)
FPS, XF = 30, 0.4
TL = json.load(open(os.path.join(ROOT, 'build', 'timeline3d.json'))); CH = TL['chapters']
S = lambda c, i: CH[c]['s'][i][0]
CT = lambda c: CH[c]['t0']
CE = lambda c: CH[c]['t0'] + CH[c]['dur']
GAP = lambda c: CE(c - 1)                       # start of the pause before chapter c (as in main.js)

# real coordinates
TOL = (13.30, 53.72)      # Tollense Valley, near Weltzin
BAV = (11.6, 48.4)        # Bavaria (today)
MOR = (16.8, 49.3)        # Moravia (today)
HAT = (34.615, 40.020)    # Hattusa
MYC = (22.756, 37.731)    # Mycenae
PIR = (31.83, 30.80)      # Pi-Ramesses, Ramesses II's capital
EGYPT = [[29.4, 31.4], [30.6, 31.6], [32.3, 31.3], [32.6, 30.0], [31.6, 28.0], [31.3, 26.5], [32.8, 24.5], [33.0, 22.0], [31.2, 22.0], [31.6, 24.6],
         [30.6, 26.6], [30.5, 28.6], [29.9, 29.8]]
HITTITE = [[27.6, 38.4], [29.2, 40.8], [32.0, 41.7], [35.6, 41.6], [38.4, 40.6], [39.6, 38.6], [38.8, 36.6], [37.6, 35.5], [36.3, 35.3], [35.7, 35.6],
           [34.8, 36.6], [32.8, 36.3], [30.4, 36.9], [28.4, 37.4]]
MYCGR = [[21.1, 38.3], [21.5, 36.7], [22.5, 36.3], [23.3, 36.4], [23.1, 37.5], [24.1, 38.0], [24.2, 38.6], [23.2, 39.1], [22.0, 39.3], [21.2, 38.9]]
SOUTH = [[9.8, 47.4], [13.0, 47.3], [17.6, 48.3], [18.4, 49.6], [16.0, 50.6], [12.6, 50.4], [10.2, 50.0], [9.4, 48.6]]   # Bavaria-Bohemia-Moravia (today)
RIVERS = ['Elbe', 'Oder', 'Danube', 'Rhine', 'Vistula', 'Nile', 'Weser', 'Vltava', 'Morava', 'Peene']
CE_BOUNDS = [2, 26, 44.5, 57.5]           # central Europe
EU_BOUNDS = [-4, 42, 19, 58.5]            # Europe and the eastern Mediterranean
EM_BOUNDS = [6, 42, 24, 60]               # eastern Mediterranean up to the Baltic

def ll(p): return {'lon': p[0], 'lat': p[1]}
def routes(t, length=2.2, label=True):
    return [{'pts': [list(BAV), list(TOL)], 'bend': 0.16, 'style': 'land', 't': t, 'len': length, 'label': '> 500 km' if label else None, 'lpos': 0.55},
            {'pts': [list(MOR), list(TOL)], 'bend': -0.16, 'style': 'land', 't': t + 0.35, 'len': length}]

SCENES = [
 # 0. cold open: "Some of the men who fought here may have come from more than five hundred kilometres away."
 dict(seg=(46.24, 51.18), bounds=CE_BOUNDS, rivers=RIVERS,
      cam=[{'t': 46.0, **ll((13.6, 52.2)), 'z': 1.25}, {'t': 51.4, **ll((13.8, 51.0)), 'z': 1.05}],
      places=[{'text': 'Tollense', 'sub': 'battlefield', **ll(TOL), 'style': 'major', 't': 46.5, 'off': [44, -60]},
              {'text': 'Bavaria', 'sub': 'today', **ll(BAV), 't': 47.3, 'off': [-60, 50]},
              {'text': 'Moravia', 'sub': 'today', **ll(MOR), 't': 47.6, 'off': [50, 50]}],
      routes=routes(47.6)),
 # 1. chapter 3: the literate south, then the silent north
 dict(seg=(185.2, 214.28), bounds=EU_BOUNDS, rivers=RIVERS, card=3,
      cam=[{'t': 185.0, **ll((17, 44)), 'z': 1.0}, {'t': 191.0, **ll((19, 43)), 'z': 1.05},
           {'t': 194.6, **ll((27, 36)), 'z': 1.25}, {'t': 196.6, **ll((31.0, 27.4)), 'z': 1.5}, {'t': 199.9, **ll((33.5, 38.5)), 'z': 1.6},
           {'t': 202.2, **ll((23.5, 38.0)), 'z': 1.8}, {'t': 206.8, **ll((13.5, 51.5)), 'z': 1.4}, {'t': 214.6, **ll((13.5, 52.6)), 'z': 1.55}],
      header={'kicker': 'Europe', 'title': 'c. 1250 BC', 't': 188.2},
      areas=[{'pts': EGYPT, 'label': 'Egypt', 'lpos': [30.4, 27.0], 't': 196.4, 'color': [255, 198, 64]},
             {'pts': HITTITE, 'label': 'Hittites', 'lpos': [33.6, 39.2], 't': 199.6, 'color': [255, 198, 64]},
             {'pts': MYCGR, 't': 201.9, 'color': [255, 198, 64]}],
      places=[{'text': 'Ramesses II', 'sub': 'Pi-Ramesses', **ll(PIR), 't': 197.2, 'off': [46, -64]},
              {'text': 'Hattusa', **ll(HAT), 't': 200.2, 'off': [40, -62]},
              {'text': 'Mycenae', 'sub': 'records on clay tablets', **ll(MYC), 't': 202.2, 'off': [-70, 80]},
              {'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 211.6, 'off': [44, -60]}],
      regions=[{'text': 'Northern Europe: no writing', **ll((14.0, 49.6)), 'size': 46, 't': 206.9},
               {'text': "No kings' lists · no chronicles", **ll((14.0, 48.4)), 'size': 30, 't': 209.4}],
      note='Extents of kingdoms approximate'),
 # 2. ch 8: "the owner may have come from southern Central Europe"
 dict(seg=(489.5, 493.24), bounds=CE_BOUNDS, rivers=RIVERS,
      cam=[{'t': 489.0, **ll((13.6, 51.4)), 'z': 1.15}, {'t': 493.6, **ll((13.6, 50.6)), 'z': 1.25}],
      areas=[{'pts': SOUTH, 'label': 'Southern Central Europe?', 'lpos': [13.8, 48.9], 't': 489.7, 'color': [255, 198, 64]}],
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 489.6, 'off': [44, -60]}],
      routes=[{'pts': [[13.8, 49.6], list(TOL)], 'bend': 0.08, 'style': 'tribute', 't': 490.6, 'len': 1.8}]),
 # 3. ch 8 end: "this bag was only the first clue pointing south" (+ chapter 9 card)
 dict(seg=(501.42, 505.6), bounds=CE_BOUNDS, rivers=RIVERS, card=9,
      cam=[{'t': 501.0, **ll((13.4, 53.0)), 'z': 1.7}, {'t': 506.0, **ll((13.8, 50.4)), 'z': 1.2}],
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 501.3, 'off': [44, -60]}],
      routes=[{'pts': [list(TOL), [13.9, 49.2]], 'bend': 0.0, 'style': 'tribute', 't': 501.8, 'len': 2.4}]),
 # 4. ch 9: the arrowhead types match Bavaria and Moravia, > 500 km; not in local graves
 dict(seg=(525.96, 541.82), bounds=CE_BOUNDS, rivers=RIVERS,
      cam=[{'t': 525.6, **ll((14.0, 51.6)), 'z': 1.05}, {'t': 533.6, **ll((14.2, 51.0)), 'z': 1.15}, {'t': 536.6, **ll((13.4, 53.0)), 'z': 1.6},
           {'t': 542.2, **ll((12.8, 53.2)), 'z': 1.75}],
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 526.0, 'off': [44, -60]},
              {'text': 'Bavaria', 'sub': 'today', **ll(BAV), 't': 529.2, 'off': [-60, 50]},
              {'text': 'Moravia', 'sub': 'today', **ll(MOR), 't': 530.2, 'off': [50, 50]}],
      routes=routes(530.4, 2.6),
      regions=[{'text': 'Southern types: not in local graves', **ll((13.4, 55.1)), 'size': 34, 't': 534.2}]),
 # 5. ch 9: "some of the fighters probably came from that distant southern region, and brought their arrows"
 dict(seg=(545.28, 557.24), bounds=CE_BOUNDS, rivers=RIVERS,
      cam=[{'t': 545.0, **ll((14.0, 51.2)), 'z': 1.08}, {'t': 557.6, **ll((14.0, 51.4)), 'z': 1.22}],
      header={'kicker': 'Researchers’ conclusion', 'title': 'Fighters from the south', 't': 545.6},
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 545.3, 'off': [44, -60]},
              {'text': 'Bavaria', 'sub': 'today', **ll(BAV), 't': 545.6, 'off': [-60, 50]},
              {'text': 'Moravia', 'sub': 'today', **ll(MOR), 't': 545.9, 'off': [50, 50]}],
      routes=routes(546.6, 3.2, label=False),
      regions=[{'text': 'Not every study agrees', **ll((14.0, 46.2)), 'size': 30, 't': 553.0}]),
 # 6. ch 9 end: "the picture is not simple ... not only a local quarrel" (+ chapter 10 card)
 dict(seg=(590.08, 596.4), bounds=CE_BOUNDS, rivers=RIVERS, card=10,
      cam=[{'t': 589.8, **ll((14.0, 51.0)), 'z': 1.1}, {'t': 596.8, **ll((13.6, 52.0)), 'z': 1.3}],
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 589.9, 'off': [44, -60]},
              {'text': 'Bavaria', 'sub': 'today', **ll(BAV), 't': 590.0, 'off': [-60, 50]},
              {'text': 'Moravia', 'sub': 'today', **ll(MOR), 't': 590.0, 'off': [50, 50]}],
      routes=routes(589.6, 0.1, label=False)),
 # 7. ch 10: "Why would an army march hundreds of kilometres ...? We don't know."
 dict(seg=(596.4, 605.24), bounds=CE_BOUNDS, rivers=RIVERS,
      cam=[{'t': 596.0, **ll((13.6, 52.0)), 'z': 1.3}, {'t': 605.6, **ll((13.4, 53.3)), 'z': 2.0}],
      header={'kicker': 'Why here?', 'title': 'We don’t know', 't': 602.2},
      places=[{'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 596.0, 'off': [44, -60]},
              {'text': 'Bavaria', 'sub': 'today', **ll(BAV), 't': 596.0, 'off': [-60, 50]},
              {'text': 'Moravia', 'sub': 'today', **ll(MOR), 't': 596.0, 'off': [50, 50]}],
      routes=routes(595.8, 0.1, label=False)),
 # 8. ch 10: "a time of upheaval ... great written kingdoms of the eastern Mediterranean would collapse ... nothing written links"
 dict(seg=(621.06, 632.04), bounds=EM_BOUNDS, rivers=RIVERS,
      cam=[{'t': 620.8, **ll((29.0, 36.5)), 'z': 1.45}, {'t': 627.8, **ll((28.0, 37.5)), 'z': 1.35}, {'t': 632.4, **ll((21.0, 45.0)), 'z': 0.9}],
      areas=[{'pts': HITTITE, 'label': 'Hittites', 'lpos': [33.6, 39.2], 't': 621.2, 'color': [255, 198, 64]},
             {'pts': MYCGR, 't': 621.2, 'color': [255, 198, 64]}],
      places=[{'text': 'Hattusa', **ll(HAT), 'style': 'fire', 't': 624.4, 'off': [40, -62]},
              {'text': 'Mycenae', **ll(MYC), 'style': 'fire', 't': 625.4, 'off': [-70, 80]},
              {'text': 'Tollense', **ll(TOL), 'style': 'major', 't': 629.2, 'off': [44, -60]}],
      regions=[{'text': 'Collapse', **ll((30.0, 33.6)), 'size': 64, 't': 623.4}, {'text': 'within a few generations', **ll((30.0, 32.6)), 'size': 28, 't': 623.8},
               {'text': 'No written link', **ll((17.0, 50.0)), 'size': 34, 't': 629.6}],
      note='Extents of kingdoms approximate'),
]

NUMW = ['ZERO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE']
FONTS = os.path.join(ROOT, 'world', 'fonts')
def seg(t, a, d, e=lambda x: x): return e(min(max((t - a) / d, 0), 1))
outc = lambda x: 1 - (1 - x) ** 3
ios = lambda x: 0.5 - 0.5 * math.cos(math.pi * x)

def card_layer(c):
    """The page's #card: kicker 2.2vh gold, letter-spacing .5em; Cinzel 700 7.2vh; gold underline; shadow."""
    k = f'CHAPTER {NUMW[c]}'; title = CH[c]['title']
    fk = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 24); ft = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 78)
    try: ft.set_variation_by_axes([700])
    except Exception: pass
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(title, font=ft) + 0.04 * 78 * len(title)
    x = 115; y0 = 540 - 70
    cx = x
    for ch in k: d.text((cx, y0), ch, font=fk, fill=(255, 198, 64, 255)); cx += d.textlength(ch, font=fk) + 12
    cx = x
    for ch in title: d.text((cx, y0 + 36), ch, font=ft, fill=(255, 255, 255, 255)); cx += d.textlength(ch, font=ft) + 3
    a = np.array(im); sh = cv2.GaussianBlur(a[..., 3], (0, 0), 14)
    shadow = np.zeros_like(a); shadow[..., 3] = (sh * 0.85).astype(np.uint8)
    shadow = np.roll(shadow, 3, axis=0)
    return shadow, a, (x, y0 + 36 + 104, cx - x)

def render(i, still_at=None):
    sc = SCENES[i]; a0 = sc['seg'][0] - XF / 2; dur = sc['seg'][1] - sc['seg'][0] + XF
    rel = lambda t: t - a0
    spec = {'type': 'map', 'bounds': sc['bounds'], 'basemap': 'satellite', 'rivers': sc.get('rivers', []),
            'cam': [dict(c, t=rel(c['t'])) for c in sc['cam']]}
    for key in ('places', 'regions', 'areas', 'routes'):
        spec[key] = [dict(x, t=rel(x['t'])) for x in sc.get(key, [])]
        for x in spec[key]:
            if x.get('label') is None: x.pop('label', None)
    if sc.get('header'): spec['header'] = dict(sc['header'], t=rel(sc['header']['t']))
    if sc.get('note'): spec['note'] = sc['note']
    cache = os.path.join(OUT, 'base_%s.jpg' % '_'.join(str(v) for v in sc['bounds']))
    m = G.MapPro(spec, {}, cache)
    card = card_layer(sc['card']) if sc.get('card') else None
    def frame(t):
        f = m.frame(t / dur, dur)
        if card is not None:
            c = sc['card']; al = seg(t + a0, GAP(c) + 0.15, 0.5, outc) * (1 - seg(t + a0, CT(c) + 1.8, 0.5, ios))
            if al > 0.001:
                sh, ly, (ux, uy, uw) = card
                f = f * (1 - sh[..., 3:4] / 255 * al) + 0
                f = f * (1 - ly[..., 3:4] / 255 * al) + ly[..., :3].astype(np.float32) * (ly[..., 3:4] / 255 * al)
                sx = seg(t + a0, GAP(c) + 0.3, 0.9, outc)
                cv2.rectangle(f, (ux, uy), (int(ux + uw * sx), uy + 3), (255 * al + f[uy, ux, 0] * (1 - al), 198 * al + f[uy, ux, 1] * (1 - al), 64 * al + f[uy, ux, 2] * (1 - al)), -1)
        return np.clip(f, 0, 255).astype(np.uint8)
    if still_at is not None: return frame(rel(still_at))
    path = os.path.join(OUT, f'm{i:02d}.mp4'); n = int(round(dur * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print(path, flush=True)

if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['stills']:
        picks = [(0, 49.5), (1, 185.9), (1, 197.8), (1, 200.8), (1, 203.6), (1, 210.5), (2, 492.0), (3, 505.0), (4, 532.5), (4, 538.5),
                 (5, 550.0), (6, 595.8), (7, 603.5), (8, 626.5), (8, 631.0)]
        if len(args) > 1: picks = [p for p in picks if str(p[0]) in args[1:]]
        tiles = []
        for i, t in picks:
            f = cv2.resize(render(i, t)[..., ::-1], (640, 360)); cv2.putText(f, f'm{i} {t}', (8, 26), 0, 0.8, (0, 255, 255), 2); tiles.append(f)
        while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(os.path.join(OUT, 'sheet.jpg'), np.vstack([np.hstack(tiles[r:r + 3]) for r in range(0, len(tiles), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print('sheet')
    else:
        for i in ([int(a) for a in args] or range(len(SCENES))): render(i)
