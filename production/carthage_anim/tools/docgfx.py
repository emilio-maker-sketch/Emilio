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

def satellite(lon, lat, ppd, zmax=8):
    """RGB canvas sampled from web-mercator satellite tiles. lon: (W,) lat: (H,) in degrees; ppd: canvas pixels per degree."""
    from concurrent.futures import ThreadPoolExecutor
    z = int(min(zmax, max(3, math.ceil(math.log2(max(1e-6, ppd) * 360 / 256)))))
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
                sat, zz = satellite(lon, lat, P.cos * P.s, 8); sat = sat.astype(np.float32)
                if spec.get('zmax', 8) > 8:              # close-up: land detail from Sentinel-2 (EOX), colour-matched to the NASA
                    hi, zz = satellite(lon, lat, P.cos * P.s, spec['zmax']); hi = hi.astype(np.float32)   # imagery; the sea stays NASA
                    eland = cv2.medianBlur(((hi[..., 0] - hi[..., 2] > 6) & (hi.mean(2) > 30)).astype(np.uint8) * 255, 9).astype(np.float32) / 255
                    eland = cv2.morphologyEx(eland, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))   # water is bluer than red; drop specks
                    for poly in spec.get('landfix', []):                       # known land the coastline data calls water (drained lagoons)
                        fx = np.zeros_like(eland); cv2.fillPoly(fx, [np.array([P(x, y) for x, y in poly], np.int32)], 1.0); eland = np.maximum(eland, fx)
                    lm = cv2.GaussianBlur(np.maximum(m, eland), (0, 0), 2.5)[..., None]; w_ = m > 0.5
                    if w_.sum() > 1000:
                        mu_h, sd_h = hi[w_].mean(0), hi[w_].std(0) + 1; mu_l, sd_l = sat[w_].mean(0), sat[w_].std(0) + 1
                        hi = (hi - mu_h) / sd_h * (0.6 * sd_h + 0.4 * sd_l) + mu_l
                    sat = hi * lm + sat * (1 - lm); m = np.maximum(m, eland)     # the coastline stroke follows the corrected land
                img = sat * 0.92
                img = img * (1 - 0.0 * m[..., None])
            edge = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
            ew = 0.22 if spec.get('basemap') == 'satellite' else 0.55   # only a faint coastline over real imagery
            img = img * (1 - ew * edge[..., None]) + np.array([236, 244, 230], np.float32) * ew * edge[..., None]
            if spec.get('basemap') == 'painted':            # storybook look: flat ochre land, teal sea, ink coast, paper grain
                rng = np.random.default_rng(7); grain = cv2.GaussianBlur(rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 1.6)
                landc = np.array([214, 176, 120], np.float32) * np.clip(0.86 + 0.22 * shade, 0.75, 1.12)[..., None]
                seac = np.array([38, 104, 112], np.float32) * (1 - 0.35 * np.exp(-dist / 40))[..., None] + np.array([96, 160, 156], np.float32) * 0.35 * np.exp(-dist / 40)[..., None]
                img = seac * (1 - m[..., None]) + landc * m[..., None]
                ink = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((6, 6), np.uint8)).astype(np.float32)
                img = img * (1 - 0.85 * ink[..., None]) + np.array([48, 34, 26], np.float32) * 0.85 * ink[..., None]
                img = img * (1 + 0.035 * grain[..., None])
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
            Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).save(cache + '.land.png')
            json.dump({'proj': [P.lon0, P.lat1, P.cos, P.s, P.ox, P.oy]}, open(cache + '.json', 'w'))
        self.img = np.asarray(Image.open(cache).convert('RGB')); pr = json.load(open(cache + '.json'))['proj']
        self.land = np.asarray(Image.open(cache + '.land.png'), np.float32) / 255 if os.path.exists(cache + '.land.png') else None
        self.proj = lambda lon, lat: (pr[4] + (lon - pr[0]) * pr[2] * pr[3], pr[5] + (pr[1] - lat) * pr[3])
        self.hd = header(spec['header'].get('kicker', ''), spec['header']['title']) if spec.get('header') else None
        self.regions = [(R, D.rgba_text(R['text'].upper(), D.F_BOLD, R.get('size', 40), (255, 255, 255, 235), track=0.32, shadow=7), self.proj(R['lon'], R['lat']))
                        for R in spec.get('regions', [])]
        self.places = []
        for L in spec.get('places', []):
            st = L.get('style', 'place')
            spr = D.pill(L['text'], 30, fg=(20, 20, 30), bg=ACC, pad=(13, 7), fpath=D.F_BOLD) if st == 'num' else D.pill(L['text'], 40 if st == 'major' else 32, sub=L.get('sub'))
            self.places.append((L, spr, self.proj(L['lon'], L['lat'])))
        self.areas = []
        for A in spec.get('areas', []):
            spr = D.rgba_text(A['label'].upper(), D.F_BOLD, A.get('size', 34), (255, 255, 255, 240), track=0.28, shadow=7) if A.get('label') else None
            self.areas.append((A, np.array([self.proj(*q) for q in A['pts']], np.float32), spr,
                               self.proj(*A['lpos']) if A.get('lpos') else None))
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
        lw_ = cv2.warpAffine(self.land, M, (W, H), flags=cv2.INTER_LINEAR) if (self.land is not None and self.areas) else None   # territory is land: fills and edges stop at the coast
        for A, pts, spr, lq in self.areas:          # an extent fades in: soft fill, a dashed amber edge, its name
            k = sstep((t - tm(A, self.times, 0.5)) / 0.9)
            if k <= 0: continue
            sp = np.array([scr(q) for q in pts], np.float32); col = np.array(A.get('color', ACC), np.float32)
            m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [sp.astype(np.int32)], 1.0, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 3)
            if lw_ is not None: m = m * lw_
            a = a * (1 - m[..., None] * 0.34 * k) + col * m[..., None] * 0.34 * k
            ring = np.vstack([sp, sp[:1]]); cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ring, axis=0).T))])
            lay = np.zeros((H, W), np.uint8)
            for i in range(len(ring) - 1):
                if cum[i] <= cum[-1] * k: cv2.line(lay, tuple(map(int, ring[i])), tuple(map(int, ring[i + 1])), 255, 3, cv2.LINE_AA)
            mm = lay.astype(np.float32) / 255 * 0.9
            if lw_ is not None: mm = mm * np.clip(lw_ * 1.5, 0, 1)
            mm = mm[..., None]; a = a * (1 - mm) + col * mm
            if spr is not None:
                x, y = scr(lq) if lq is not None else sp.mean(0)
                a = D.paste(a, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, 0.95 * sstep((t - tm(A, self.times, 0.5) - 0.5) / 0.6))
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

class XSection:
    """Cross-section of the Plutonium at Hierapolis (after D'Andria's plan): stepped seating on the left, the walled arena,
    the temple on the rock with the grotto opening beneath it on the right; the CO2 layer lies on the arena floor.
    spec: layer, flow, figures (timed), labels [{text, sub, x, y, at|t}], layer_px."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.hd = header(spec.get('kicker', ''), spec['title'])
        self.labels = [(L, D.pill(L['text'], 38, sub=L.get('sub'))) for L in spec.get('labels', [])]
        fl = self.floor = 800; yy = np.arange(H, dtype=np.float32)[:, None, None]
        sky = np.array([22, 28, 64], np.float32) * (1 - yy / fl) + np.array([150, 96, 80], np.float32) * (yy / fl) ** 2.2
        a = np.broadcast_to(sky, (H, W, 3)).copy()
        stone, dark = (176, 160, 136), (98, 86, 72)
        cv2.rectangle(a, (0, fl), (W, H), (84, 74, 62), -1)                                   # bedrock
        for i in range(7):                                                                    # stepped seating, rising to the left
            x1 = 520 - i * 62; y0 = fl - (i + 1) * 46
            cv2.rectangle(a, (0, y0), (x1, y0 + 46), tuple(c * (0.92 + 0.02 * i) for c in stone), -1)
            cv2.line(a, (0, y0), (x1, y0), (215, 200, 176), 2, cv2.LINE_AA)
        cv2.rectangle(a, (520, fl - 10), (1460, fl), dark, -1)                               # arena floor
        rock = np.array([[1440, fl], [1460, fl - 300], [1560, fl - 340], [W, fl - 340], [W, fl]], np.int32)
        cv2.fillPoly(a, [rock], (112, 98, 82), cv2.LINE_AA)
        cv2.rectangle(a, (1520, fl - 400), (1880, fl - 340), stone, -1)                       # temple
        for x in range(1540, 1880, 64): cv2.rectangle(a, (x, fl - 560), (x + 26, fl - 400), stone, -1)
        cv2.fillConvexPoly(a, np.array([[1500, fl - 560], [1900, fl - 560], [1700, fl - 650]], np.int32), stone, cv2.LINE_AA)
        cv2.ellipse(a, (1580, fl), (120, 170), 0, 180, 360, (14, 12, 14), -1, cv2.LINE_AA)   # the grotto mouth
        self.bg = a; self.lab_g = D.rgba_text('GROTTO', D.F_BOLD, 26, (235, 230, 220, 230), track=0.3, shadow=4)
        self.lab_a = D.rgba_text('ARENA', D.F_BOLD, 26, (235, 230, 220, 230), track=0.3, shadow=4)
        self.lab_s = D.rgba_text('SEATING', D.F_BOLD, 26, (235, 230, 220, 230), track=0.3, shadow=4)
    def _priest(self, a, x):
        y = self.floor - 10; c = (238, 228, 210)
        cv2.fillConvexPoly(a, np.array([[x - 46, y], [x + 46, y], [x + 26, y - 230], [x - 26, y - 230]], np.int32), c, cv2.LINE_AA)
        cv2.circle(a, (int(x), int(y - 262)), 30, c, -1, cv2.LINE_AA)
    def _bull(self, a, x):
        y = self.floor - 10; c = (238, 228, 210)
        cv2.ellipse(a, (int(x), int(y - 105)), (150, 62), 0, 0, 360, c, -1, cv2.LINE_AA)
        for dx in (-110, -70, 70, 110): cv2.rectangle(a, (int(x + dx - 12), int(y - 60)), (int(x + dx + 12), y), c, -1)
        cv2.line(a, (int(x + 120), int(y - 120)), (int(x + 175), int(y - 70)), c, 34, cv2.LINE_AA)       # neck, head held low
        cv2.ellipse(a, (int(x + 192), int(y - 58)), (42, 26), 35, 0, 360, c, -1, cv2.LINE_AA)
        cv2.line(a, (int(x + 178), int(y - 82)), (int(x + 205), int(y - 112)), c, 7, cv2.LINE_AA)
        cv2.line(a, (int(x - 150), int(y - 110)), (int(x - 175), int(y - 50)), c, 6, cv2.LINE_AA)        # tail
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); fl = self.floor - 10
        if self.spec.get('figures'):
            kf = sstep((t - tm(self.spec['figures'], self.times, 1.0)) / 0.6)
            if kf > 0:
                fig = a.copy(); self._bull(fig, 760); self._priest(fig, 1180); a = a * (1 - kf) + fig * kf
        hgt = self.spec.get('layer_px', 150); kk = sstep((t - tm(self.spec.get('layer'), self.times, 0.4)) / 1.4)
        if kk > 0:                                                    # the gas: densest on the floor, fading upward, slowly moving
            yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
            top = fl - hgt * kk - 14 * np.sin(xx / 140 + t * 0.9) * kk
            g = np.clip((yy - top) / (hgt * 0.9), 0, 1) ** 1.3 * (yy <= fl)
            g = g * (xx >= 520 - 0) * (xx <= 1700)
            gro = np.exp(-(((xx - 1580) / 120) ** 2 + ((yy - (fl - 70)) / 110) ** 2)) * (yy <= fl)   # the grotto is full
            g = np.maximum(g, gro * 0.95) * kk
            g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 6)
            col = np.array([238, 118, 52], np.float32); a = a * (1 - g[..., None] * 0.62) + col * g[..., None] * 0.62
        if self.spec.get('flow'):
            kf = sstep((t - tm(self.spec['flow'], self.times, 1.0)) / 0.8)
            for i in range(4):
                x = 1440 - i * 230; y = fl - 36
                if kf > 0: cv2.arrowedLine(a, (int(x), int(y)), (int(x - 150 * kf), int(y + 4)), (255, 225, 200), 5, cv2.LINE_AA, tipLength=0.28)
        a = D.paste(a, self.lab_s, 130, self.floor + 40, 0.9); a = D.paste(a, self.lab_a, 940, self.floor + 40, 0.9)
        a = D.paste(a, self.lab_g, 1520, self.floor + 40, 0.9)
        for L, spr in self.labels:
            k = sstep((t - tm(L, self.times, 1.0)) / 0.4)
            if k > 0: a = D.paste(a, spr, L['x'] * W - spr.shape[1] / 2, L['y'] * H - spr.shape[0] / 2, k)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

KINDS['xsection'] = XSection

# ------------------------------------------------------------------ Ancient Legends: more explainer types
F_LINB = os.path.join(D.FD, 'NotoSansLinearB-Regular.ttf')
F_PHOE = os.path.join(D.FD, 'NotoSansPhoenician-Regular.ttf')

def src_line(a, spec, t):
    if spec.get('source'):
        s_ = spec.setdefault('_src', D.rgba_text('SOURCE: ' + spec['source'], D.F_MED, 20, (170, 176, 200, 255)))
        a = D.paste(a, s_, 88, H - 70, sstep((t - 1.0) / 0.6))
    return a

class Pills2:
    """Pills that size themselves: 'cols' per row, font shrinks until the widest pill fits its column; 'hl' items in amber."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = photo_bg(spec['bg']) if spec.get('bg') else navy_bg(9)
        self.hd = header(spec.get('kicker', ''), spec['title'])
        self.cols = spec.get('cols', 3); colw = (W - 240) / self.cols - 40; size = spec.get('size', 66)
        while True:
            self.items = [(it, D.pill(it['text'], size, fg=(20, 24, 40), bg=ACC if it.get('hl') else (255, 255, 255), pad=(34, 16),
                                      fpath=D.F_BOLD, sub=it.get('sub'))) for it in spec['items']]
            if max(s_.shape[1] for _, s_ in self.items) <= colw or size <= 26: break
            size -= 2
        self.colw = colw
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); n = len(self.items); cols = self.cols
        rows = (n + cols - 1) // cols; hmax = max(s_.shape[0] for _, s_ in self.items); gy = hmax + 60
        y0 = H / 2 + 40 - (rows - 1) * gy / 2
        for i, (it, spr) in enumerate(self.items):
            r, c = divmod(i, cols); inrow = min(cols, n - r * cols)
            x = W / 2 + (c - (inrow - 1) / 2) * (self.colw + 40); y = y0 + r * gy
            k = sstep((t - tm(it, self.times, 0.8 + 0.35 * i)) / 0.35)
            if k > 0: a = D.paste(a, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2 + 20 * (1 - k), k, 0.9 + 0.1 * k)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

class Inscription:
    """An ancient word sign by sign: glyph tiles (Linear B or the Phoenician-style alphabet of Old Aramaic), each with its
    transliteration; 'rtl' lays them out and reveals them right to left; then translation lines. glyphs: [[codepoint, 'tr'] | None (word gap)]."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = photo_bg(spec['bg']) if spec.get('bg') else navy_bg(7)
        self.hd = header(spec.get('kicker', ''), spec['title'])
        f = ImageFont.truetype(F_LINB if spec.get('script') == 'linearb' else F_PHOE, spec.get('gsize', 150)); self.tiles = []
        for g in spec['glyphs']:
            if g is None: self.tiles.append(None); continue
            im = Image.new('RGBA', (180, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((90, 96), chr(int(g[0], 16)), font=f, fill=(250, 236, 205, 255), anchor='mm')
            self.tiles.append((np.asarray(im.filter(ImageFilter.GaussianBlur(0.4)), np.float32), D.rgba_text(g[1], D.F_SEMI, 44, ACC + (255,), shadow=3)))
        self.box = D.panel(180, 250, 20, (255, 255, 255), 0.07)
        self.lines = [(L, D.rgba_text(L['text'], D.F_BLACK if L.get('big') else D.F_SEMI, L.get('size', 54), (255, 255, 255, 255), shadow=6)) for L in spec.get('lines', [])]
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); z = 1.0 + 0.03 * p
        gx = 192; xs_ = []; x_ = 0.0
        for tl_ in self.tiles: xs_.append(x_); x_ += gx if tl_ is not None else gx * 0.4
        sc = min(1.0, (W - 300) / (x_ - 12)); xs_ = [v * sc for v in xs_]; X0 = W / 2 - (x_ - 12) * sc / 2; Y0 = 270 + 125 * (1 - sc)
        t0 = tm(self.spec.get('signs'), self.times, 0.6); step = self.spec.get('step', 0.25)
        n = len(self.tiles); order = list(range(n))[::-1] if self.spec.get('rtl') else list(range(n))
        rank = {i: r for r, i in enumerate([i for i in order if self.tiles[i] is not None])}
        tl = tm(self.spec.get('translit'), self.times, 0) if self.spec.get('translit') else None
        for i, tile in enumerate(self.tiles):
            if tile is None: continue
            spr, tr = tile; k = sstep((t - t0 - rank[i] * step) / 0.35)
            if k <= 0: continue
            x = X0 + xs_[i]; y = Y0; x = W / 2 + (x - W / 2) * z; y = H / 2 + (y - H / 2) * z
            a = D.paste(a, self.box, x, y, k, sc * z); a = D.paste(a, spr, x, y + (8 + 14 * (1 - k)) * sc, k, sc * z)
            kt = k if tl is None else sstep((t - tl - rank[i] * 0.06) / 0.3)
            if kt > 0: a = D.paste(a, tr, x + (90 - tr.shape[1] / 2) * sc, y + 190 * sc, kt, sc)
        y = 640 if len(self.lines) < 3 else 600
        for L, spr in self.lines:
            k = sstep((t - tm(L, self.times, 2.0)) / 0.45)
            if k > 0: a = D.paste(a, spr, W / 2 - spr.shape[1] / 2, y + 16 * (1 - k), k)
            y += spr.shape[0] + 26
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

class Stack:
    """The layers of a tell (Troy I at the bottom to Troy IX at the top) building up one by one; 'hl' layers glow amber with a tag."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = navy_bg(13)
        self.hd = header(spec.get('kicker', ''), spec['title'])
        self.layers = [(L, D.rgba_text(L['name'], D.F_BOLD, 40, (255, 255, 255, 255), shadow=4),
                        D.rgba_text(L['date'], D.F_MED, 34, (205, 210, 230, 255), shadow=4),
                        D.pill(L['tag'], 32, fg=(20, 24, 40), bg=ACC, pad=(16, 6), fpath=D.F_BOLD) if L.get('tag') else None) for L in spec['layers']]
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); n = len(self.layers); bh = 62; base = H - 120; top = base - n * bh
        t0 = tm(self.spec.get('build'), self.times, 0.6); step = self.spec.get('step', 0.32)
        for i, (L, nm, dt, tag) in enumerate(self.layers):
            k = sstep((t - t0 - i * step) / 0.35)
            if k <= 0: continue
            y1 = base - i * bh; y0 = y1 - bh + 4; inset = 40 + i * 34                       # a mound: each layer a little narrower
            x0, x1 = 300 + inset, 1180 - inset
            khl = sstep((t - tm(L.get('hl'), self.times, 1e9)) / 0.5) if L.get('hl') else 0
            shade = 0.55 + 0.45 * ((i % 2) * 0.25 + 0.6); col = np.array([150, 120, 86], np.float32) * shade
            col = col * (1 - khl) + np.array(ACC, np.float32) * khl
            pts = np.array([[x0, y1], [x1, y1], [x1 - 17, y0], [x0 + 17, y0]], np.int32)
            ov = a.copy(); cv2.fillConvexPoly(ov, pts, tuple(map(float, col)), cv2.LINE_AA)
            cv2.polylines(ov, [pts], True, (40, 30, 22), 2, cv2.LINE_AA); a = a * (1 - k) + ov * k
            a = D.paste(a, nm, 1230, y0 + 4 + 10 * (1 - k), k); a = D.paste(a, dt, 1470, y0 + 10 + 10 * (1 - k), k)
            if tag is not None and khl > 0: a = D.paste(a, tag, (x0 + x1) / 2 - tag.shape[1] / 2, y0 + (bh - tag.shape[0]) / 2 - 2, khl)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

class Survey:
    """Searching a murky bay: a boat crosses the surface towing a sensor; the sonar sweep reveals walls and blocks buried under sand."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.hd = header(spec.get('kicker', ''), spec['title'])
        bg = navy_bg(15); yy = np.arange(H, dtype=np.float32)[:, None, None]; self.sea0, self.bed = 330, 790
        water = np.array([22, 66, 84], np.float32) * (1 - (yy - self.sea0) / 900) + np.array([10, 30, 40], np.float32) * ((yy - self.sea0) / 900)
        sand = np.array([120, 104, 78], np.float32) * (1 - (yy - self.bed) / 600)
        self.bg = np.where(yy < self.sea0, bg, np.where(yy < self.bed, water, sand)).astype(np.float32)
        rng = np.random.default_rng(4); self.objs = [(int(x), int(w), int(h)) for x, w, h in
                                                     [(300, 160, 60), (560, 90, 110), (820, 240, 50), (1180, 120, 80), (1500, 200, 64)]]
        self.labels = [(L, D.pill(L['text'], 38, sub=L.get('sub'))) for L in spec.get('labels', [])]
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); t0 = tm(self.spec.get('sweep'), self.times, 0.5); L = self.spec.get('len', 6.0)
        bx = -150 + (W + 300) * sstep((t - t0) / L) if t > t0 else -150
        for x, w, h in self.objs:                                       # buried structures, revealed once the sweep has passed
            k = np.clip((bx - x) / 160, 0, 1); y = self.bed + 40
            cv2.rectangle(a, (x, y), (x + w, y + h), (60, 52, 42), -1)
            if k > 0:
                ov = a.copy(); cv2.rectangle(ov, (x, y), (x + w, y + h), ACC, 3, cv2.LINE_AA); a = a * (1 - k) + ov * k
        if -150 < bx < W + 150:                                         # the sonar cone
            g = np.zeros((H, W), np.float32)
            cv2.fillConvexPoly(g, np.array([[int(bx), self.sea0 + 10], [int(bx - 190), self.bed + 140], [int(bx + 190), self.bed + 140]], np.int32), 1.0, cv2.LINE_AA)
            g = cv2.GaussianBlur(g, (0, 0), 14) * (0.30 + 0.08 * math.sin(t * 9)); a = a + g[..., None] * np.array([120, 220, 255], np.float32) * 0.6
            hull = np.array([[bx - 110, self.sea0 - 34], [bx + 120, self.sea0 - 34], [bx + 90, self.sea0 + 6], [bx - 90, self.sea0 + 6]], np.int32)
            cv2.fillConvexPoly(a, hull, (235, 235, 240), cv2.LINE_AA); cv2.rectangle(a, (int(bx - 40), self.sea0 - 80), (int(bx + 30), self.sea0 - 34), (235, 235, 240), -1)
            cv2.line(a, (int(bx - 90), self.sea0), (int(bx - 260), self.sea0 + 120), (200, 200, 210), 2, cv2.LINE_AA)   # towed sensor
            cv2.ellipse(a, (int(bx - 270), self.sea0 + 126), (26, 9), 0, 0, 360, ACC, -1, cv2.LINE_AA)
        cv2.line(a, (0, self.sea0), (W, self.sea0), (150, 200, 220), 2, cv2.LINE_AA)
        for L_, spr in self.labels:
            k = sstep((t - tm(L_, self.times, 1.0)) / 0.4)
            if k > 0: a = D.paste(a, spr, L_['x'] * W - spr.shape[1] / 2, L_['y'] * H - spr.shape[0] / 2, k)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

class Boat:
    """Herodotus' Nile cargo boat (Hdt. 2.96), as found in Heracleion: short thick planks laid like brick courses, then the
    rudder passing down through a hole in the keel."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = navy_bg(17); self.hd = header(spec.get('kicker', ''), spec['title'])
        self.labels = [(L, D.pill(L['text'], 38, sub=L.get('sub'))) for L in spec.get('labels', [])]
        xs = np.linspace(-1, 1, 400); self.cx, self.y0 = W / 2, 470; self.hw, self.hd_ = 640, 260
        self.top = lambda u: self.y0 - 70 * u ** 4                       # sheer rises towards bow and stern
        self.bot = lambda u: self.y0 + self.hd_ * (1 - u ** 2) ** 0.8
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); cx, hw = self.cx, self.hw
        u = np.linspace(-0.995, 0.995, 300)
        outline = np.array([[cx + hw * v, self.top(v)] for v in u] + [[cx + hw * v, self.bot(v)] for v in u[::-1]], np.int32)
        mask = np.zeros((H, W), np.uint8); cv2.fillPoly(mask, [outline], 255)
        tp = tm(self.spec.get('planks'), self.times, 0.6); rows = 7
        ov = a.copy()
        for r in range(rows):                                              # courses of short planks, staggered like bricks
            k = sstep((t - tp - (rows - 1 - r) * 0.28) / 0.35)
            if k <= 0: continue
            y0 = int(self.y0 - 80 + r * 50); off = 0 if r % 2 == 0 else 60
            for x in range(int(cx - hw - 120) + off, int(cx + hw + 120), 120):
                cv2.rectangle(ov, (x + 3, y0 + 3), (x + 117, y0 + 47), (150 + 12 * (x // 120 % 3), 108, 66), -1)
                cv2.rectangle(ov, (x + 3, y0 + 3), (x + 117, y0 + 47), (70, 48, 30), 2)
            band = np.zeros((H, W), np.float32); band[y0:y0 + 50] = k
            m = (mask.astype(np.float32) / 255) * band; a = a * (1 - m[..., None]) + ov * m[..., None]
        cv2.polylines(a, [outline], True, (230, 220, 200), 3, cv2.LINE_AA)
        tr = tm(self.spec.get('rudder'), self.times, 1e9)
        if t > tr:                                                         # the rudder slides down through the keel
            k = sstep((t - tr) / 0.8); x = cx + hw * 0.62; ytop = self.top(0.62) - 160; ybot = self.bot(0.62) + 30 + 150 * k
            cv2.line(a, (int(x - 40), int(ytop)), (int(x), int(ybot - 120)), (205, 160, 100), 14, cv2.LINE_AA)
            blade = np.array([[x - 10, ybot - 130], [x + 30, ybot - 120], [x + 20, ybot], [x - 20, ybot - 10]], np.int32)
            cv2.fillConvexPoly(a, blade, (205, 160, 100), cv2.LINE_AA)
            cv2.circle(a, (int(x - 6), int(self.bot(0.62) - 4)), 16, ACC, 3, cv2.LINE_AA)
        for L, spr in self.labels:
            k = sstep((t - tm(L, self.times, 1.0)) / 0.4)
            if k > 0: a = D.paste(a, spr, L['x'] * W - spr.shape[1] / 2, L['y'] * H - spr.shape[0] / 2, k)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

class Tent:
    """The Pazyryk hemp kit (Rudenko, barrow 2): six poles over a bronze cauldron filled with stones, with charred hemp seeds."""
    def __init__(self, spec, times, cache=None):
        self.spec, self.times = spec, times; self.bg = navy_bg(19); self.hd = header(spec.get('kicker', ''), spec['title'])
        self.labels = [(L, D.pill(L['text'], 38, sub=L.get('sub'))) for L in spec.get('labels', [])]
    def frame(self, p, dur):
        t = p * dur; a = self.bg.copy(); cx, fy = W * 0.42, 900; apex = (cx, 250)
        cv2.line(a, (int(cx - 560), fy), (int(cx + 560), fy), (120, 110, 95), 3, cv2.LINE_AA)
        tp = tm(self.spec.get('poles'), self.times, 0.5)
        feet = [-420, -250, -90, 90, 250, 420]
        for i, dx in enumerate(feet):                                      # six poles meeting at the top
            k = sstep((t - tp - i * 0.18) / 0.4)
            if k <= 0: continue
            x0, y0 = cx + dx, fy; x1 = x0 + (apex[0] - x0) * k; y1 = y0 + (apex[1] - y0) * k
            cv2.line(a, (int(x0), y0), (int(x1), int(y1)), (196, 160, 112), 9, cv2.LINE_AA)
        tc = tm(self.spec.get('cover'), self.times, 1e9)
        if t > tc:                                                         # the felt covering, as a faint outline
            k = sstep((t - tc) / 0.6); ov = a.copy()
            cv2.fillConvexPoly(ov, np.array([[cx - 440, fy], [cx + 440, fy], apex], np.int32), (120, 96, 70), cv2.LINE_AA); a = a * (1 - 0.25 * k) + ov * 0.25 * k
        tk = tm(self.spec.get('cauldron'), self.times, 0.8); k = sstep((t - tk) / 0.5)
        if k > 0:
            ov = a.copy(); cv2.ellipse(ov, (int(cx), fy - 110), (120, 80), 0, 0, 180, (176, 126, 70), -1, cv2.LINE_AA)
            cv2.rectangle(ov, (int(cx - 120), fy - 120), (int(cx + 120), fy - 108), (196, 146, 86), -1)
            for dx in (-80, 0, 80): cv2.line(ov, (int(cx + dx), fy - 40), (int(cx + dx * 1.1), fy), (150, 106, 60), 10, cv2.LINE_AA)
            rng = np.random.default_rng(5)
            for _ in range(9): cv2.circle(ov, (int(cx + rng.uniform(-90, 90)), int(fy - 122 + rng.uniform(-14, 4))), int(rng.uniform(12, 20)), (110, 104, 98), -1, cv2.LINE_AA)
            a = a * (1 - k) + ov * k
        ts = tm(self.spec.get('seeds'), self.times, 1e9)
        if t > ts:                                                         # charred seeds and a little smoke
            k = sstep((t - ts) / 0.5); rng = np.random.default_rng(8)
            for _ in range(14): cv2.circle(a, (int(cx + rng.uniform(-80, 80)), int(fy - 128 + rng.uniform(-10, 4))), 4, (40, 30, 26), -1, cv2.LINE_AA)
            g = np.zeros((H, W), np.float32)
            for i in range(5):
                yy_ = fy - 160 - i * 70 - (t * 40) % 70; cv2.circle(g, (int(cx + 22 * math.sin(t * 1.3 + i)), int(yy_)), 34 + i * 8, 1.0, -1)
            g = cv2.GaussianBlur(g, (0, 0), 22) * 0.35 * k; a = a * (1 - g[..., None]) + 220 * g[..., None]
        for L, spr in self.labels:
            k = sstep((t - tm(L, self.times, 1.0)) / 0.4)
            if k > 0: a = D.paste(a, spr, L['x'] * W - spr.shape[1] / 2, L['y'] * H - spr.shape[0] / 2, k)
        a = draw_header(a, self.hd, t, 0.15)
        return src_line(a, self.spec, t)

KINDS.update({'pills': Pills2, 'inscription': Inscription, 'stack': Stack, 'survey': Survey, 'boat': Boat, 'tent': Tent})
