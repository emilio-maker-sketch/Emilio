"""Premium documentary graphics for the "doc" house style (docgfx.json, shot lines with {src: gfx/<id>}).

  MapPro     relief map: real terrain shading (Natural Earth shaded relief), shallow-water coast glow, major rivers,
             a camera that moves between keyframes, region names, place pills, animated routes with travelling heads,
             destruction markers that flare one after another, a header and a small honest footnote
  Timeline   a span of time on a navy explainer canvas, the gap counted up as a bar grows
  Alphabet   the 30 signs of the Ugaritic alphabet appearing one by one; optionally their Latin values revealed
  Pills      a set of names (e.g. languages) appearing as pills under a header, with a source line

Every timed element takes either "t" (seconds from the start of the shot) or "at" (a phrase of the narration; the
engine resolves it to the moment those words are spoken), plus an optional "d" offset in seconds.
All coordinates are real longitude / latitude; nothing is placed by eye.
"""
import os, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import docstyle as D

W, H = D.W, D.H
GEO = os.path.join(os.path.dirname(D.FD), 'geo')
F_UGA = os.path.join(D.FD, 'NotoSansUgaritic-Regular.ttf')
ACC = D.ACCENT
FIRE = (255, 96, 40)
sstep = D.sstep

def tm(el, times, default=0.0):
    if el is None: return default
    if 'at' in el: return times.get(el['at'], default) + el.get('d', 0.0)
    return el.get('t', default) + el.get('d', 0.0) if 't' in el else default + el.get('d', 0.0)

def all_phrases(spec):
    out = []
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get('at'), str): out.append(o['at'])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(spec); return out

def navy_bg(seed=3):
    g = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W * 0.3) / W, (yy - H * 0.25) / H)
    top = np.array([28, 34, 78], np.float32); bot = np.array([9, 11, 30], np.float32); vio = np.array([52, 30, 86], np.float32)
    k = np.clip(r * 1.4, 0, 1)[..., None]
    g = top * (1 - k) + bot * k
    g += vio * np.exp(-(((xx - W * 0.85) / (W * 0.35)) ** 2 + ((yy - H * 0.9) / (H * 0.5)) ** 2))[..., None] * 0.45
    rng = np.random.default_rng(seed); n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    g += cv2.resize(cv2.GaussianBlur(n, (0, 0), 2), (W, H))[..., None] * 2.0
    return g

def photo_bg(path, seed=3):
    """A real photograph as the backdrop of an explainer: blurred, darkened, tinted toward navy."""
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32); h, w = im.shape[:2]; s_ = max(W / w, H / h) * 1.1
    im = cv2.resize(im, (int(w * s_), int(h * s_))); y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    im = cv2.GaussianBlur(im, (0, 0), 14); nv = navy_bg(seed)
    return im * 0.30 + nv * 0.70

def header(kicker, title):
    k = D.rgba_text(kicker.upper().replace('C. ', 'c. '), D.F_BOLD, 26, ACC + (255,), track=0.3, shadow=5) if kicker else None
    t = D.rgba_text(title.upper(), D.F_BLACK, 62, (255, 255, 255, 255), track=0.01, shadow=8)
    return k, t

_SCRIM = None
def draw_header(a, hd, t, t0, x=88, y=70):
    if hd is None: return a
    k = sstep((t - t0) / 0.5)
    if k <= 0: return a
    kk, tt = hd
    global _SCRIM
    if _SCRIM is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _SCRIM = np.exp(-((xx / 1100) ** 2 + (yy / 300) ** 2))[..., None] * 0.5
    a = a * (1 - _SCRIM * k)
    if kk is not None: a = D.paste(a, kk, x - 8 + 30 * (1 - k), y, k)
    yy = y + (kk.shape[0] - 14 if kk is not None else 0)
    a = D.paste(a, tt, x - 8 + 30 * (1 - k), yy, k)
    L = int(110 * sstep((t - t0 - 0.3) / 0.5))
    if L > 2: cv2.line(a, (x, int(yy + tt.shape[0] - 4)), (x + L, int(yy + tt.shape[0] - 4)), ACC, 4, cv2.LINE_AA)
    return a

def smooth(pts, n=24):
    """Catmull-Rom through the points (screen or canvas coordinates)."""
    P = np.array(pts, np.float32)
    if len(P) < 3:
        return np.array([P[0] + (P[-1] - P[0]) * u for u in np.linspace(0, 1, n * 2)], np.float32)
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-2]); return np.array(out, np.float32)

def arc(a, b, bend=0.18):
    """A gentle great-arc-like curve between two lon/lat points (for schematic routes given only two ends)."""
    a, b = np.array(a, np.float32), np.array(b, np.float32); m = (a + b) / 2; d = b - a
    nrm = np.array([-d[1], d[0]], np.float32); return [list(a), list(m + nrm * bend), list(b)]

# ------------------------------------------------------------------ satellite basemap (the imagery mapcast uses)
GIBS = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg'
EOX = 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'
def _tile(z, x, y):
    d = os.path.join(os.path.dirname(GEO), '..', 'lost_civilizations', 'build', 'tiles', str(z)); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f'{x}_{y}.jpg')
    if not os.path.exists(f):
        import requests
        url = (GIBS if z <= 8 else EOX).format(z=z, x=x % (2 ** z), y=y)
        for _ in range(3):
            try:
                r = requests.get(url, timeout=30, headers={'User-Agent': 'documentary-map-renderer'})
                if r.ok: open(f, 'wb').write(r.content); break
            except Exception: pass
    im = cv2.imread(f) if os.path.exists(f) else None
    return np.zeros((256, 256, 3), np.uint8) if im is None else cv2.cvtColor(im, cv2.COLOR_BGR2RGB)

def satellite(lon, lat, ppd):
    """RGB canvas sampled from web-mercator satellite tiles. lon: (W,) lat: (H,) in degrees; ppd: canvas pixels per degree."""
    from concurrent.futures import ThreadPoolExecutor
    z = int(min(10, max(3, math.ceil(math.log2(max(1e-6, ppd) * 360 / 256)))))
    n = 2 ** z * 256
    mx = (lon + 180) / 360 * n
    la = np.clip(lat, -85, 85) * math.pi / 180; my = (1 - np.log(np.tan(la) + 1 / np.cos(la)) / math.pi) / 2 * n
    tx0, tx1 = int(mx.min() // 256), int(mx.max() // 256); ty0, ty1 = int(my.min() // 256), int(my.max() // 256)
    keys = [(x, y) for y in range(ty0, ty1 + 1) for x in range(tx0, tx1 + 1)]
    with ThreadPoolExecutor(16) as ex: tiles = dict(zip(keys, ex.map(lambda k: _tile(z, *k), keys)))
    mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
    for (x, y), t in tiles.items(): mosaic[(y - ty0) * 256:(y - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = t
    gx, gy = np.meshgrid((mx - tx0 * 256).astype(np.float32), (my - ty0 * 256).astype(np.float32))
    return cv2.remap(mosaic, gx, gy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), z

# ------------------------------------------------------------------ the relief map
class MapPro:
    S = 2.4
    def __init__(self, spec, times, cache):
        import maps as M
        self.spec, self.times = spec, times
        lon0, lon1, lat0, lat1 = spec['bounds']; CW, CH = int(W * self.S), int(H * self.S)
        if not os.path.exists(cache):
            M.W, M.H = CW, CH; P = M.Proj(lon0, lon1, lat0, lat1)
            mask = Image.new('L', (CW, CH), 0); d = ImageDraw.Draw(mask)
            for ring in M.land():
                pts = [P(x, y) for x, y in ring]
                if all(p[0] < -300 or p[0] > CW + 300 for p in pts) or all(p[1] < -300 or p[1] > CH + 300 for p in pts): continue
                d.polygon(pts, fill=255)
            m = np.asarray(mask, np.float32) / 255
            # lon/lat of every canvas pixel -> the shaded relief raster (1/30 degree per pixel)
            xs = np.arange(CW, dtype=np.float32); ys = np.arange(CH, dtype=np.float32)
            lon = P.lon0 + (xs - P.ox) / (P.cos * P.s); lat = P.lat1 - (ys - P.oy) / P.s
            sr = cv2.cvtColor(cv2.imread(os.path.join(GEO, 'shadedrelief.jpg')), cv2.COLOR_BGR2RGB)
            mx, my = np.meshgrid((lon + 180) * 30, (90 - lat) * 30)
            rel = cv2.remap(sr, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
            rel = cv2.GaussianBlur(rel, (0, 0), 1.2)
            lum = rel @ np.array([0.3, 0.55, 0.15], np.float32)
            shade = lum / (cv2.GaussianBlur(lum, (0, 0), 120) + 1)                 # local relief: ridges light, valleys dark
            arid = np.clip((rel[..., 0] - rel[..., 1] * 0.92) / 40 + 0.35, 0, 1)    # browner where the relief raster is arid
            low = np.array([118, 172, 104], np.float32); dry = np.array([206, 186, 140], np.float32)
            land = (low * (1 - arid[..., None]) + dry * arid[..., None]) * np.clip(0.62 + 0.42 * shade, 0.45, 1.3)[..., None]
            dist = cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5)
            deep, shal = np.array([22, 70, 168], np.float32), np.array([64, 150, 214], np.float32)
            yy = np.linspace(0, 1, CH, dtype=np.float32)[:, None, None]
            sea = deep * (0.92 + 0.12 * yy) * (1 - np.exp(-dist / 70)[..., None]) + shal * np.exp(-dist / 70)[..., None]
            img = sea * (1 - m[..., None]) + land * m[..., None]
            if spec.get('basemap') == 'satellite':          # the satellite look of mapcast: real imagery, a darker, cinematic grade
                sat, zz = satellite(lon, lat, P.cos * P.s)
                img = sat.astype(np.float32) * 0.92
                img = img * (1 - 0.0 * m[..., None])
            edge = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
            ew = 0.22 if spec.get('basemap') == 'satellite' else 0.55   # only a faint coastline over real imagery
            img = img * (1 - ew * edge[..., None]) + np.array([236, 244, 230], np.float32) * ew * edge[..., None]
            img8 = img.clip(0, 255).astype(np.uint8)
            if spec.get('rivers'):
                g = json.load(open(os.path.join(GEO, 'ne_10m_rivers_lake_centerlines.geojson')))
                for f in g['features']:
                    nm = (f['properties'].get('name') or '')
                    if nm not in spec['rivers']: continue
                    geo = f['geometry']; lines = [geo['coordinates']] if geo['type'] == 'LineString' else geo['coordinates']
                    for ln in lines:
                        pts = np.array([P(x, y) for x, y in ln], np.int32)
                        cv2.polylines(img8, [pts], False, (78, 150, 222), 7, cv2.LINE_AA)
            Image.fromarray(img8).save(cache, quality=94)
            json.dump({'proj': [P.lon0, P.lat1, P.cos, P.s, P.ox, P.oy]}, open(cache + '.json', 'w'))
        self.img = np.asarray(Image.open(cache).convert('RGB')); pr = json.load(open(cache + '.json'))['proj']
        self.proj = lambda lon, lat: (pr[4] + (lon - pr[0]) * pr[2] * pr[3], pr[5] + (pr[1] - lat) * pr[3])
        self.hd = header(spec['header'].get('kicker', ''), spec['header']['title']) if spec.get('header') else None
        self.regions = [(R, D.rgba_text(R['text'].upper(), D.F_BOLD, R.get('size', 40), (255, 255, 255, 235), track=0.32, shadow=7), self.proj(R['lon'], R['lat']))
                        for R in spec.get('regions', [])]
        self.places = []
        for L in spec.get('places', []):
            st = L.get('style', 'place')
            spr = D.pill(L['text'], 30, fg=(20, 20, 30), bg=ACC, pad=(13, 7), fpath=D.F_BOLD) if st == 'num' else D.pill(L['text'], 40 if st == 'major' else 32, sub=L.get('sub'))
            self.places.append((L, spr, self.proj(L['lon'], L['lat'])))
        self.routes = []
        for R in spec.get('routes', []):
            ll = R['pts'] if len(R['pts']) > 2 or not R.get('bend') else arc(R['pts'][0], R['pts'][1], R['bend'])
            self.routes.append((R, smooth([self.proj(*p) for p in ll], 30)))
        self.legend = None
        if spec.get('legend'):                            # numbered key, lower right
            rows = spec['legend']; h = 40 + 46 * len(rows); im = Image.new('RGBA', (470, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([0, 0, 469, h - 1], 16, fill=D.NAVY + (215,))
            for i, r_ in enumerate(rows):
                n_, _, name = r_.partition('  '); y = 22 + 46 * i
                dd.rounded_rectangle([20, y, 64, y + 32], 16, fill=ACC + (255,)); dd.text((42, y + 16), n_, font=D.font(D.F_BOLD, 20), fill=(20, 20, 30, 255), anchor='mm')
                dd.text((80, y + 16), name, font=D.font(D.F_SEMI, 25), fill=(245, 245, 250, 255), anchor='lm')
            self.legend = (np.asarray(im, np.float32), tm(spec.get('legend_at'), times, 1.5))
        self.note = D.rgba_text(spec['note'], D.F_MED, 21, (235, 238, 245, 215), shadow=4) if spec.get('note') else None
        cam = spec.get('cam') or [{'t': 0, 'lon': (lon0 + lon1) / 2, 'lat': (lat0 + lat1) / 2, 'z': 1.0}]
        self.cam = sorted([(tm(c, times), self.proj(c['lon'], c['lat']), c['z']) for c in cam], key=lambda c: c[0])

    def camera(self, t):
        ks = self.cam
        if t <= ks[0][0]: c = ks[0]; return c[1][0], c[1][1], c[2]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t <= b[0]:
                e = sstep((t - a[0]) / max(1e-3, b[0] - a[0]))
                return a[1][0] + (b[1][0] - a[1][0]) * e, a[1][1] + (b[1][1] - a[1][1]) * e, a[2] * (b[2] / a[2]) ** e
        c = ks[-1]; return c[1][0], c[1][1], c[2] * (1 + 0.012 * (t - c[0]))   # keeps breathing after the last key

    def frame(self, p, dur):
        t = p * dur; Hc, Wc = self.img.shape[:2]
        cx, cy, z = self.camera(t); z *= 1 + 0.01 * t
        s = z / self.S; hw, hh = W / (2 * s), H / (2 * s)
        cx = min(max(cx, hw), Wc - hw); cy = min(max(cy, hh), Hc - hh)
        M = np.array([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]], np.float32)
        a = cv2.warpAffine(self.img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR).astype(np.float32)
        scr = lambda q: (q[0] * s + M[0, 2], q[1] * s + M[1, 2])
        yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]; a *= (1 - 0.10 * yy ** 2)
        for R, spr, q in self.regions:
            k = sstep((t - tm(R, self.times, 0.4)) / 0.8)
            if k <= 0: continue
            x, y = scr(q)
            if not (spr.shape[1] / 2 + 20 < x < W - spr.shape[1] / 2 - 20 and 60 < y < H - 90): continue   # never a name cut by the frame edge
            a = D.paste(a, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, 0.92 * k, 0.94 + 0.06 * k)
        ov = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
        for R, pts in self.routes:                    # routes: drawn as they are named, a bright head travelling along
            t0 = tm(R, self.times, 0.5); L = R.get('len', 1.6); pr = sstep((t - t0) / L)
            if pr <= 0: continue
            sp = np.array([scr(q) for q in pts], np.float32); n = max(2, int(len(sp) * pr))
            seg = sp[:n]; col = {'sea': (255, 255, 255), 'land': ACC, 'tribute': ACC, 'letters': (200, 220, 255)}[R.get('style', 'sea')]
            dashed = R.get('style') in ('sea', 'tribute', 'letters')
            lay = np.zeros((H, W), np.uint8)
            if dashed:
                cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(seg, axis=0).T))])
                for i in range(len(seg) - 1):
                    if (cum[i] // 22) % 2 == 0: cv2.line(lay, tuple(map(int, seg[i])), tuple(map(int, seg[i + 1])), 255, 5, cv2.LINE_AA)
            else: cv2.polylines(lay, [seg.astype(np.int32)], False, 255, 7, cv2.LINE_AA)
            glow = cv2.GaussianBlur(lay.astype(np.float32), (0, 0), 6) * 0.5
            m_ = np.maximum(lay.astype(np.float32), glow) / 255
            ov = ov * (1 - m_[..., None]) + np.array(col, np.float32) * m_[..., None]; al = np.maximum(al, m_)
            hx, hy = seg[-1]; dv = seg[-1] - seg[max(0, len(seg) - 4)]; ang = math.atan2(dv[1], dv[0])
            if pr < 1 or R.get('arrow', True):          # arrowhead
                tri = np.array([[hx + 22 * math.cos(ang), hy + 22 * math.sin(ang)], [hx + 13 * math.cos(ang + 2.4), hy + 13 * math.sin(ang + 2.4)],
                                [hx + 13 * math.cos(ang - 2.4), hy + 13 * math.sin(ang - 2.4)]], np.int32)
                lay2 = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(lay2, tri, 255, cv2.LINE_AA); m2 = lay2.astype(np.float32) / 255
                ov = ov * (1 - m2[..., None]) + np.array(col, np.float32) * m2[..., None]; al = np.maximum(al, m2)
            if R.get('label') and pr > 0.35:
                lab = R.setdefault('_spr', D.pill(R['label'], 24, fg=(20, 24, 40), bg=(255, 255, 255), pad=(14, 6)))
                mid = sp[int(len(sp) * R.get('lpos', 0.5))]; k = sstep((pr - 0.35) / 0.3)
                a = a * 1; a = D.paste(a, lab, mid[0] - lab.shape[1] / 2, mid[1] - lab.shape[0] - 14, k)
        a = a * (1 - al[..., None]) + ov * al[..., None]
        for L, spr, q in self.places:
            ta = tm(L, self.times, 0.3); k = sstep((t - ta) / 0.35)
            if k <= 0: continue
            x, y = scr(q); st = L.get('style', 'place')
            if st == 'fire':                         # a city burns: an orange flare, then a smouldering glow
                fl = sstep((t - ta) / 0.25) * (1.6 * math.exp(-(t - ta) * 1.6) + 0.55 + 0.12 * math.sin(t * 13 + x))
                r_ = int(26 + 50 * min(1.0, (t - ta) / 1.2))
                g = np.zeros((H, W), np.float32); cv2.circle(g, (int(x), int(y)), r_, 1.0, -1, cv2.LINE_AA); g = cv2.GaussianBlur(g, (0, 0), r_ * 0.6)
                a = a + g[..., None] * np.array(FIRE, np.float32) * fl * 0.9
                cv2.circle(a, (int(x), int(y)), 12, (255, 236, 200), -1, cv2.LINE_AA); cv2.circle(a, (int(x), int(y)), 8, FIRE, -1, cv2.LINE_AA)
            else:
                ph = ((t - ta) * 0.8) % 1
                if ph < 0.95: cv2.circle(a, (int(x), int(y)), int(12 + 36 * ph), ACC, 3, cv2.LINE_AA)
                cv2.circle(a, (int(x), int(y)), 12 if st == 'major' else 10, (255, 255, 255), -1, cv2.LINE_AA)
                cv2.circle(a, (int(x), int(y)), 8 if st == 'major' else 7, ACC, -1, cv2.LINE_AA)
            if st == 'num':                              # numbered marker: pill centred on its leader line's end
                dx, dy = L.get('off', [0, -46])
                if dx or dy: cv2.line(a, (int(x), int(y)), (int(x + dx * k), int(y + dy * k)), (255, 255, 255), 2, cv2.LINE_AA)
                a = D.paste(a, spr, x + dx * k - spr.shape[1] / 2, y + dy * k - spr.shape[0] / 2, k, 0.8 + 0.2 * k); continue
            dx, dy = L.get('off', [40, -70])
            cv2.line(a, (int(x), int(y)), (int(x + dx * k), int(y + dy * k)), (255, 255, 255), 2, cv2.LINE_AA)
            a = D.paste(a, spr, x + dx - (spr.shape[1] if dx < 0 else 0), y + dy - spr.shape[0] / 2, k, 0.85 + 0.15 * k)
        if self.legend is not None:
            k = sstep((t - self.legend[1]) / 0.4); lw = self.legend[0].shape[1]
            lx = 70 - 50 * (1 - k) if self.spec.get('legend_pos') == 'left' else W - lw - 70 + 50 * (1 - k)
            a = D.paste(a, self.legend[0], lx, H - self.legend[0].shape[0] - 60, k)
        a = draw_header(a, self.hd, t, tm(self.spec.get('header'), self.times, 0.2))
        if self.note is not None: a = D.paste(a, self.note, 80, H - 70, 0.9 * sstep((t - 1.0) / 0.6))
        return a

# ------------------------------------------------------------------ explainer graphics on navy
class Timeline:
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = photo_bg(spec['bg']) if spec.get('bg') else navy_bg()
        self.hd = header(spec.get('kicker', ''), spec['title'])
        y0, y1 = spec['range']; self.X = lambda yr: 170 + (W - 340) * (yr - y0) / (y1 - y0)
        self.ev = []
        for e in spec['events']:
            self.ev.append((e, D.rgba_text(e['label'], D.F_SEMI, 34, (255, 255, 255, 255), shadow=4), D.rgba_text(e['date'], D.F_BLACK, 50, ACC + (255,), shadow=5)))
        self.ticks = [(yr, D.rgba_text(lab, D.F_MED, 22, (190, 196, 220, 255))) for yr, lab in spec.get('ticks', [])]
        self.span = spec.get('span')

    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); Y = H * 0.56
        z = 1.0 + 0.025 * p; a = cv2.warpAffine(a, np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]], np.float32), (W, H))
        k = sstep((t - 0.2) / 0.9); x0, x1 = self.X(self.spec['range'][0]), self.X(self.spec['range'][1])
        cv2.line(a, (int(x0), int(Y)), (int(x0 + (x1 - x0) * k), int(Y)), (120, 130, 170), 3, cv2.LINE_AA)
        for yr, spr in self.ticks:
            x = self.X(yr)
            if x > x0 + (x1 - x0) * k: continue
            cv2.line(a, (int(x), int(Y - 10)), (int(x), int(Y + 10)), (150, 160, 200), 2, cv2.LINE_AA); a = D.paste(a, spr, x - spr.shape[1] / 2, Y + 18, 0.9)
        if self.span:
            sa, sb = self.span['from'], self.span['to']; ts = tm(self.span, self.times, 2.0); e = sstep((t - ts) / self.span.get('len', 3.0))
            if e > 0:
                xa, xb = self.X(sa), self.X(sa) + (self.X(sb) - self.X(sa)) * e
                band = np.zeros((H, W), np.float32); cv2.rectangle(band, (int(xa), int(Y - 9)), (int(xb), int(Y + 9)), 1.0, -1)
                gl = cv2.GaussianBlur(band, (0, 0), 10) * 0.8; m_ = np.maximum(band, gl)[..., None]
                a = a * (1 - m_) + np.array(ACC, np.float32) * m_
                n = int(round(self.span['count'] * e / 100.0)) * 100 if e < 1 else self.span['count']
                lab = D.rgba_text(self.span['text'].format(n=f'{n:,}'), D.F_BLACK, 96, (255, 255, 255, 255), shadow=10)
                a = D.paste(a, lab, (xa + xb) / 2 - lab.shape[1] / 2, Y - 250, sstep((t - ts) / 0.5))
        for e_, lab, dt in self.ev:
            te = tm(e_, self.times, 1.0); k2 = sstep((t - te) / 0.45)
            if k2 <= 0: continue
            x = self.X(e_['year']); cv2.circle(a, (int(x), int(Y)), int(16 * k2), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(a, (int(x), int(Y)), int(10 * k2), ACC, -1, cv2.LINE_AA)
            up = e_.get('above', False); yy = Y - 140 if up else Y + 70
            a = D.paste(a, dt, x - dt.shape[1] / 2, yy + 20 * (1 - k2), k2); a = D.paste(a, lab, x - lab.shape[1] / 2, yy + dt.shape[0] - 8 + 20 * (1 - k2), k2)
        a = draw_header(a, self.hd, t, 0.15)
        if self.spec.get('source'):
            s_ = self.spec.setdefault('_src', D.rgba_text('SOURCE: ' + self.spec['source'], D.F_MED, 20, (170, 176, 200, 255)))
            a = D.paste(a, s_, 88, H - 70, sstep((t - 1.0) / 0.6))
        return a

UGA = [(0x10380 + i, tr) for i, tr in enumerate('ʾa b g ḫ d h w z ḥ ṭ y k š l m ḏ n ẓ s ʿ p ṣ q r ṯ ġ t ʾi ʾu s̀'.split())]
class Alphabet:
    """The 30 letters of the Ugaritic alphabet (Unicode block U+10380-1039D, in the ancient abecedary order)."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = photo_bg(spec['bg']) if spec.get('bg') else navy_bg(5)
        self.hd = header(spec.get('kicker', ''), spec['title'])
        f = ImageFont.truetype(F_UGA, 92); self.tiles = []
        for cp, tr in UGA:
            im = Image.new('RGBA', (150, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((75, 62), chr(cp), font=f, fill=(250, 236, 205, 255), anchor='mm')
            self.tiles.append((np.asarray(im.filter(ImageFilter.GaussianBlur(0.4)), np.float32), D.rgba_text(tr, D.F_SEMI, 40, ACC + (255,), shadow=3)))
        self.box = D.panel(150, 176, 18, (255, 255, 255), 0.07)
        self.count = spec.get('counter')

    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy()
        t0 = tm(self.spec.get('signs'), self.times, 0.6); step = self.spec.get('step', 0.11)
        tl = tm(self.spec.get('latin'), self.times, 1e9) if self.spec.get('latin') else 1e9
        z = 1.0 + 0.035 * p
        cols, gx, gy = 10, 160, 196; X0 = W / 2 - gx * cols / 2; Y0 = 300
        shown = 0
        for i, (spr, lat) in enumerate(self.tiles):
            k = sstep((t - t0 - i * step) / 0.3)
            if k <= 0: continue
            shown += 1; r, c = divmod(i, cols); x = X0 + c * gx + 5; y = Y0 + r * gy
            x = W / 2 + (x - W / 2) * z; y = H / 2 + (y - H / 2) * z
            a = D.paste(a, self.box, x, y, k)
            a = D.paste(a, spr, x, y + 10 - 14 * (1 - k), k, 1.0)
            kl = sstep((t - tl - i * 0.05) / 0.3)
            if kl > 0: a = D.paste(a, lat, x + 75 - lat.shape[1] / 2, y + 116, kl)
        if self.count:
            n = shown; lab = D.rgba_text(f'{n}  SIGNS', D.F_BLACK, 44, (255, 255, 255, 255), shadow=6)
            a = D.paste(a, lab, W - 88 - lab.shape[1], H - 120, sstep((t - t0) / 0.4))
        a = draw_header(a, self.hd, t, 0.15)
        if self.spec.get('title2') and t >= tl:
            self.hd2 = getattr(self, 'hd2', None) or header(self.spec.get('kicker2', ''), self.spec['title2'])
            k = sstep((t - tl) / 0.5); a = a * 1
            a[:250] = a[:250] * (1 - k) + self.bg[:250] * k
            a = draw_header(a, self.hd2, t, tl)
        return a

class Pills:
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = photo_bg(spec['bg']) if spec.get('bg') else navy_bg(9)
        self.hd = header(spec.get('kicker', ''), spec['title'])
        self.items = [(it, D.pill(it['text'], 60, fg=(20, 24, 40), bg=(255, 255, 255), pad=(34, 16), fpath=D.F_BOLD,
                                  sub=it.get('sub'))) for it in spec['items']]
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); n = len(self.items); cols = 3; gx, gy = 560, 220
        for i, (it, spr) in enumerate(self.items):
            r, c = divmod(i, cols); x = W / 2 + (c - (cols - 1) / 2) * gx; y = 400 + r * gy
            k = sstep((t - tm(it, self.times, 0.8 + 0.35 * i)) / 0.35)
            if k > 0: a = D.paste(a, spr, x - spr.shape[1] / 2, y + 20 * (1 - k), k, 0.9 + 0.1 * k)
        a = draw_header(a, self.hd, t, 0.15)
        if self.spec.get('source'):
            s_ = self.spec.setdefault('_src', D.rgba_text('SOURCE: ' + self.spec['source'], D.F_MED, 20, (170, 176, 200, 255)))
            a = D.paste(a, s_, 88, H - 70, sstep((t - 1.0) / 0.6))
        return a

KINDS = {'map': MapPro, 'timeline': Timeline, 'alphabet': Alphabet, 'pills': Pills}
def build(spec, times, cache): return KINDS[spec['type']](spec, times, cache)
