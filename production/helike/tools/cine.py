"""Engine v2 — the cinematic layer of the editor (used when film.json has "engine": 2).

What it adds over the v1 flat zoom-and-pan:
  * Layered 2.5D plates: each picture is split by its depth map into far / mid / near layers (plus a sky layer when
    there is open sky). The background hidden behind each nearer layer is filled in, so when the camera moves the near
    layers slide past and occlude the far ones, instead of the whole photo zooming as one sheet.
  * A perspective camera: dolly (near layers grow faster than far ones), lateral and vertical tracking with parallax,
    curved and two-stage paths (wide -> subject -> second subject), close-to-wide reveals, handheld noise for tension.
    The marked subject is kept inside the frame on every frame.
  * Atmosphere that belongs to the picture: drifting sky, depth haze, light shafts from the bright sky, dust in depth,
    rising embers and smoke over fire. Chosen from the grade and the shot description, never added everywhere.
  * Linked transitions: subject-matched dissolve, depth-mask reveal (far planes appear first), map-to-place zoom,
    whip pan, cut, layered dissolve.
  * Graphics: statistics and dates over the live picture, animated lower thirds, chapter openers and the film title
    over a moving picture, wide-screen bars on AI reconstructions so they are never mistaken for photographs.
  * Film finish: highlight bloom and halation, soft tone curve, vignette and grain.
"""
import math, zlib, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, SW, SH = 1920, 1080, 2304, 1296
_U, _V = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

def sstep(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def glide(p):
    """Camera timing: starts and ends gently but never stops dead (a held camera reads as a still photo)."""
    p = min(1.0, max(0.0, p)); return 0.3 * p + 0.7 * sstep(p)

# ------------------------------------------------------------------ fill hidden background (push-pull pyramid)
def pushpull(img, valid, levels=7):
    """Fill pixels where valid==0 from their surroundings: smooth, fast, no seams (for revealed background strips)."""
    a = img.astype(np.float32); m = valid.astype(np.float32)
    pyr = []
    for _ in range(levels):
        pyr.append((a, m))
        if min(a.shape[:2]) < 8: break
        a = cv2.pyrDown(a * m[..., None]); mm = cv2.pyrDown(m)
        a = a / np.maximum(mm[..., None], 1e-4); m = (mm > 1e-3).astype(np.float32)
    up = pyr[-1][0]
    for a0, m0 in reversed(pyr[:-1]):
        up = cv2.resize(up, (a0.shape[1], a0.shape[0]), interpolation=cv2.INTER_LINEAR)
        up = a0 * m0[..., None] + up * (1 - m0[..., None])
    return up

def _soft(x, w):
    return np.clip(x / max(w, 1e-4) * 0.5 + 0.5, 0, 1)

class Plate:
    """A picture prepared for the 2.5D camera.

    Continuous surfaces (ground, walls, landscape) are moved with a smooth per-pixel depth warp: real perspective,
    no tearing. A clearly separate foreground object (a statue in front of a wall, a rock face in a gorge) is cut out as
    its own layer and slides over the background, with the background behind it filled in.
    """
    def __init__(self, img, dep, tgt, grade='neutral', desc='', seed=0, sky_ok=True):
        self.img = img; self.tgt = list(tgt); self.grade = grade; self.seed = seed
        d = dep.astype(np.float32)
        lo, hi = float(np.percentile(d, 2)), float(np.percentile(d, 98)); spread = max(hi - lo, 1e-3)
        self.flat = (hi - lo) < 0.22                  # a tablet, a painting, a document: one plane, no fake parallax
        dn = np.clip((d - lo) / spread, 0, 1)         # 0 = far, 1 = near
        self.dn = dn
        self.fg = None; bg = img; bgd = dn
        if not self.flat:
            m = (dn > 0.62).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(m)
            if n > 1:
                i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); obj = (lab == i).astype(np.uint8); area = obj.mean()
                ring = cv2.dilate(obj, np.ones((41, 41), np.uint8)) - obj
                gin = float(dn[obj > 0].mean()) if obj.any() else 0; gout = float(dn[ring > 0].mean()) if ring.any() else 1
                touches_bottom = obj[-6:, :].mean() > 0.5        # ground running out of the bottom edge is not an object
                if 0.04 < area < 0.55 and gin - gout > 0.28 and not touches_bottom:
                    al = cv2.GaussianBlur(cv2.dilate(obj, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2.5)
                    hole = cv2.dilate(obj, np.ones((25, 25), np.uint8))
                    bg = pushpull(img, 1 - hole).astype(np.uint8)
                    bgd = pushpull(np.repeat(dn[..., None], 3, 2), 1 - hole)[..., 0]
                    self.fg = (img, (al * 255).astype(np.uint8), float(dn[obj > 0].mean()))
        self.bg = bg; self.bgd_small = cv2.resize(bgd.astype(np.float32), (SW // 4, SH // 4))
        self.dsmall = cv2.resize(dn.astype(np.float32), (SW // 4, SH // 4))
        # sky: open, bright, smooth, far, sky-coloured, connected to the top edge, outdoors only
        self.sky = None; self.rays = None
        if sky_ok and not self.flat:
            g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
            tex = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), 6)
            rgb = img.astype(np.float32)
            skyish = (rgb[..., 2] >= rgb[..., 0] - 8) | (g > 0.8)
            cand = ((g > 0.42) & (tex < 0.012) & (dn < 0.25) & skyish).astype(np.uint8); cand[int(SH * 0.62):] = 0
            n, lab = cv2.connectedComponents(cand); top = set(np.unique(lab[0, :])) - {0}
            sky = np.isin(lab, list(top)).astype(np.float32) if top else np.zeros_like(g)
            if sky.mean() > 0.06:
                sm = cv2.GaussianBlur(sky, (0, 0), 9)
                self.sky = (pushpull(bg, (sky > 0.5).astype(np.float32)).astype(np.uint8), (sm * 255).astype(np.uint8))
                br = np.clip((g - np.percentile(g[sky > 0.5], 85)) * 6, 0, 1) * sky
                sm4 = cv2.resize(br, (SW // 4, SH // 4)); acc = np.zeros_like(sm4); ys, xs = np.nonzero(sm4 > 0.3)
                if len(xs):
                    cx, cy = xs.mean(), ys.mean()
                    for i in range(1, 16):
                        sc = 1 + i * 0.045; M = np.array([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]], np.float32)
                        acc += cv2.warpAffine(sm4, M, sm4.shape[::-1]) * (1 - i / 17)
                    self.rays = cv2.resize(cv2.GaussianBlur(acc / 8, (0, 0), 3), (SW, SH))
        self.layers = [1] + ([1] if self.fg else [])
        # points of interest for long shots: detailed areas away from the marked subject
        g4 = cv2.cvtColor(cv2.resize(img, (SW // 8, SH // 8), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
        e = cv2.GaussianBlur(np.abs(cv2.Laplacian(g4, cv2.CV_32F)), (0, 0), 6)
        hh, ww = e.shape; yy, xx = np.mgrid[0:hh, 0:ww]
        e *= ((xx > ww * 0.15) & (xx < ww * 0.85) & (yy > hh * 0.15) & (yy < hh * 0.85))
        self.pois = []; taken = [tuple(self.tgt)]
        for _ in range(3):
            for (tx, ty) in taken: e *= np.clip(np.hypot(xx / ww - tx, yy / hh - ty) / 0.22, 0, 1)
            if e.max() <= 0: break
            yv, xv = np.unravel_index(np.argmax(e), e.shape); pt = (xv / ww, yv / hh); self.pois.append(pt); taken.append(pt)

    def _maps(self, cam):
        """Per-pixel source coordinates for the depth warp, computed at quarter resolution (depth is smooth)."""
        w4, h4 = W // 4, H // 4
        u = (np.arange(w4, dtype=np.float32) * 4 + 2)[None, :]; v = (np.arange(h4, dtype=np.float32) * 4 + 2)[:, None]
        base = (W / SW) * cam['z']
        x = cam['cx'] + cam['px'] * 0.5 + (u - W / 2) / (base * (1 + cam['dolly'] * 0.5)) + 0 * v
        y = cam['cy'] + cam['py'] * 0.5 + (v - H / 2) / (base * (1 + cam['dolly'] * 0.5)) + 0 * u
        for _ in range(2):
            dd = cv2.remap(self.bgd_small, (x / 4).astype(np.float32), (y / 4).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            s = base * (1 + cam['dolly'] * dd)
            x = cam['cx'] + cam['px'] * dd + (u - W / 2) / s; y = cam['cy'] + cam['py'] * dd + (v - H / 2) / s
        return x.astype(np.float32), y.astype(np.float32)

    def render(self, cam, sky_t=0.0, blur=0.0, living=None, t=0.0):
        """cam: cx, cy (view centre, canvas px), z (zoom), dolly (perspective), px, py (parallax pan, canvas px for the nearest plane)."""
        src = self.bg
        if self.sky is not None:                    # the sky drifts slowly behind everything
            tex, sm = self.sky; shift = sky_t * SW * 0.02
            moved = cv2.warpAffine(tex, np.array([[1, 0, -shift], [0, 1, 0]], np.float32), (SW, SH), borderMode=cv2.BORDER_REFLECT)
            a = (sm.astype(np.float32) / 255)[..., None]; src = (src * (1 - a) + moved * a).astype(np.uint8)
        if living is not None: src = living.apply(src, t)
        x4, y4 = self._maps(cam)
        mx = cv2.resize(x4, (W, H), interpolation=cv2.INTER_LINEAR); my = cv2.resize(y4, (W, H), interpolation=cv2.INTER_LINEAR)
        out = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        self.dout = cv2.resize(cv2.remap(self.dsmall, x4 / 4, y4 / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (W, H))
        base = (W / SW) * cam['z']; self._far_M = np.array([[base, 0, W / 2 - (cam['cx']) * base], [0, base, H / 2 - cam['cy'] * base]], np.float32)
        if self.fg is not None:
            rgb, al, k = self.fg; s = base * (1 + cam['dolly'] * k)
            M = np.array([[s, 0, W / 2 - (cam['cx'] + cam['px'] * k) * s], [0, s, H / 2 - (cam['cy'] + cam['py'] * k) * s]], np.float32)
            lay = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
            aa = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)[..., None] / 255
            out = out * (1 - aa) + lay * aa
        if blur > 0.3: out = cv2.GaussianBlur(out, (0, 0), blur)
        return out

    def screen_of(self, cam, fx, fy, k=0.5):
        s = (W / SW) * cam['z'] * (1 + cam['dolly'] * k)
        return W / 2 + (fx * SW - (cam['cx'] + cam['px'] * k)) * s, H / 2 + (fy * SH - (cam['cy'] + cam['py'] * k)) * s

# ------------------------------------------------------------------ camera paths
MOVES = ('dolly_in', 'dolly_out', 'track', 'crane', 'reveal', 'arc', 'reframe', 'handheld', 'rack', 'scan')

def camera2(move, p, dur, tgt, seed, tgt2=None, flat=False, align=None, pois=None, shake=0.0):
    """A camera position for progress p (0..1) through the shot. Every path is aimed at the marked subject."""
    r = np.random.default_rng(seed); side = -1 if tgt[0] < 0.5 else 1
    if abs(tgt[0] - 0.5) < 0.05: side = 1 if r.random() < 0.5 else -1
    e = glide(p); fx, fy = tgt[0] * SW, tgt[1] * SH; c0x, c0y = SW / 2, SH / 2
    rate = min(1.0, max(0.45, dur / 8.0))         # short shots move less far, long shots move further: speed stays steady
    lerp = lambda a, b, t: a + (b - a) * t
    cam = {'z': 1.0, 'dolly': 0.0, 'px': 0.0, 'py': 0.0, 'cx': c0x, 'cy': c0y, 'blur': 0.0}
    par = 0 if flat else 1
    if move == 'dolly_in':
        cam.update(z=1.0 + 0.07 * rate * e, dolly=0.16 * rate * e * par, cx=lerp(c0x, fx, 0.55 * e), cy=lerp(c0y, fy, 0.45 * e), px=side * 40 * (e - 0.5) * par)
    elif move == 'dolly_out':
        cam.update(z=1.0 + 0.07 * rate * (1 - e), dolly=0.16 * rate * (1 - e) * par, cx=lerp(c0x, fx, 0.55 * (1 - e)), cy=lerp(c0y, fy, 0.45 * (1 - e)), px=-side * 40 * (e - 0.5) * par)
    elif move == 'track':
        cam.update(z=1.07, dolly=0.05 * par, cx=fx - side * SW * 0.05 * rate + side * SW * 0.10 * rate * e, cy=lerp(c0y, fy, 0.3), px=side * 90 * rate * (e - 0.5) * par)
    elif move == 'crane':
        cam.update(z=1.06 + 0.03 * e, dolly=0.07 * e * par, cx=lerp(c0x, fx, 0.35), cy=lerp(fy + SH * 0.07, fy - SH * 0.02, e), py=-60 * rate * (e - 0.5) * par)
    elif move == 'reveal':                          # close on the subject, then the camera pulls back to show where it is
        cam.update(z=lerp(1.32, 1.02, e), dolly=lerp(0.10, 0.0, e) * par, cx=lerp(fx, lerp(c0x, fx, 0.25), e), cy=lerp(fy, lerp(c0y, fy, 0.2), e), px=side * 30 * e * par)
    elif move == 'arc':
        cam.update(z=1.03 + 0.06 * e, dolly=0.12 * rate * e * par, cx=lerp(fx - side * SW * 0.06, fx, e), cy=lerp(fy + SH * 0.05, fy, e), px=side * 80 * rate * (e - 0.5) * par, py=-40 * (e - 0.5) * par)
    elif move == 'reframe' and tgt2:                # settle on the first subject, then glide to the second
        g2x, g2y = tgt2[0] * SW, tgt2[1] * SH; e1 = sstep(p / 0.45); e2 = sstep((p - 0.5) / 0.5)
        cam.update(z=1.08 + 0.05 * e1 + 0.03 * e2, dolly=0.08 * par * (e1 + e2) / 2, cx=lerp(lerp(c0x, fx, 0.6 * e1), g2x, 0.6 * e2), cy=lerp(lerp(c0y, fy, 0.5 * e1), g2y, 0.5 * e2), px=side * 60 * (p - 0.5) * par)
    elif move == 'explore' and pois:                # a long look at one picture: wide -> subject -> details -> subject, no cuts
        stops = [(c0x, c0y, 1.0), (fx, fy, 1.2)]
        for i, (px_, py_) in enumerate(pois[:max(1, int(round(dur / 6.5)) - 1)]):
            stops.append((px_ * SW, py_ * SH, 1.16 + 0.04 * (i % 2)))
        stops.append((lerp(c0x, fx, 0.6), lerp(c0y, fy, 0.6), 1.08))
        n = len(stops) - 1; q = glide(p) * n; i = min(int(q), n - 1); f = q - i
        P = [stops[max(0, i - 1)], stops[i], stops[i + 1], stops[min(n, i + 2)]]
        cr = lambda a, b, c, d, t: 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
        cx_, cy_, z_ = (cr(P[0][j], P[1][j], P[2][j], P[3][j], f) for j in range(3))
        cam.update(z=max(1.0, z_), dolly=0.06 * par * (z_ - 1) / 0.2, cx=cx_, cy=cy_, px=side * 50 * (p - 0.5) * par)
        fx, fy = cx_, cy_                           # the subject of this moment is wherever the camera is looking
    elif move == 'handheld':
        t = p * dur
        sh = lambda f, ph: math.sin(t * f + ph)
        cam.update(z=1.08 + 0.04 * e, dolly=0.06 * e * par, cx=lerp(c0x, fx, 0.4) + 7 * sh(1.3, 1) + 4 * sh(3.1, 2) + 2 * sh(7.3, 3), cy=lerp(c0y, fy, 0.35) + 5 * sh(1.7, 4) + 3 * sh(4.3, 5), px=side * 40 * (e - 0.5) * par)
    elif move == 'rack':                            # flat close-up: pull focus in while pushing gently
        cam.update(z=1.02 + 0.09 * rate * e, cx=lerp(c0x, fx, 0.6 * e), cy=lerp(c0y, fy, 0.5 * e), blur=max(0.0, 9 * (1 - p / 0.22)))
    elif move == 'scan':                            # across an inscription or document, as a reader's eye would
        cam.update(z=1.16, cx=fx - side * SW * 0.07 + side * SW * 0.14 * e, cy=lerp(c0y, fy, 0.6))
    else:
        cam.update(z=1.0 + 0.06 * rate * e, dolly=0.1 * rate * e * par, cx=lerp(c0x, fx, 0.4 * e), cy=lerp(c0y, fy, 0.35 * e))
    if shake > 0:                                   # tension: a nervous operator
        t = p * dur; cam['cx'] += shake * (7 * math.sin(t * 1.3 + 1) + 4 * math.sin(t * 3.1 + 2)); cam['cy'] += shake * (5 * math.sin(t * 1.7 + 4) + 3 * math.sin(t * 4.3 + 5))
        if shake >= 0.9:                            # an earthquake: fast, uneven jolts
            cam['cx'] += 9 * math.sin(t * 21.7) + 5 * math.sin(t * 37.3 + 1); cam['cy'] += 7 * math.sin(t * 19.1 + 2) + 4 * math.sin(t * 33.9)
    if align is not None:                           # matched cut: start where the last shot's subject was, then let go
        k = 1 - sstep(min(1.0, p * dur / align[2]))
        cam['cx'] += align[0] * k; cam['cy'] += align[1] * k
    # keep the view inside the picture and the subject inside the frame
    s = (W / SW) * cam['z']; hw, hh = W / (2 * s), H / (2 * s)
    cam['cx'] = min(max(cam['cx'], fx - hw * 0.78), fx + hw * 0.78); cam['cy'] = min(max(cam['cy'], fy - hh * 0.75), fy + hh * 0.75)
    m = 60 + abs(cam['px']) + abs(cam['py'])
    cam['cx'] = min(max(cam['cx'], hw + m * 0.5), SW - hw - m * 0.5); cam['cy'] = min(max(cam['cy'], hh + m * 0.5), SH - hh - m * 0.5)
    return cam

# ------------------------------------------------------------------ atmosphere
_NOISE = {}
def noise_field(seed, scale=96):
    k = (seed % 5, scale)
    if k not in _NOISE:
        r = np.random.default_rng(seed % 5)
        n = sum(cv2.resize(r.random((H // (scale // m) + 3, W // (scale // m) + 3)).astype(np.float32), (W * 2, H), interpolation=cv2.INTER_CUBIC) / m for m in (1, 2, 4))
        n = cv2.GaussianBlur(n, (0, 0), 6); _NOISE[k] = (n - n.min()) / (n.max() - n.min())
    return _NOISE[k]

HAZE = {'dawn': (205, 196, 200), 'dusk': (214, 168, 130), 'warm': (226, 196, 150), 'gold': (230, 196, 140), 'desert': (232, 206, 160),
        'sea': (190, 206, 220), 'ash': (150, 140, 132), 'night': (70, 84, 112), 'green': (180, 200, 180), 'fire': (120, 80, 60), 'neutral': (200, 196, 188)}

class Atmos:
    """Per-shot atmosphere, chosen from the grade and what the shot shows."""
    def __init__(self, plate, grade, desc, kind, seed):
        d = (desc or '').lower(); self.seed = seed; self.grade = grade
        exterior = plate.sky is not None or any(w in d for w in ('ruin', 'city', 'field', 'desert', 'harbour', 'coast', 'valley', 'gorge', 'hill', 'mound', 'pyramid', 'wall', 'site', 'plain'))
        interior = any(w in d for w in ('room', 'archive', 'museum', 'tablet', 'statuette', 'case', 'chamber', 'tomb', 'relief', 'mask', 'seal', 'portrait', 'jar', 'box'))
        self.haze = 0.0 if plate.flat else (0.16 if grade in ('dawn', 'dusk', 'ash', 'night') else 0.09 if exterior else 0.0)
        self.rays = plate.rays is not None and grade in ('dawn', 'dusk', 'warm', 'gold', 'desert')
        self.fire = grade in ('ash', 'fire') or any(w in d for w in ('burning', 'fire', 'flames'))
        self.dust = (interior and grade in ('gold', 'candle', 'warm', 'neutral') and not plate.flat) or grade == 'candle'
        self.col = np.array(HAZE.get(grade, HAZE['neutral']), np.float32)
        r = np.random.default_rng(seed); n = 70
        self.pp = r.uniform(0, 1, (n, 2)) * [W, H]; self.pv = r.normal(0, 1, (n, 2)) * [5, 3] + [2, -1]
        self.ps = r.uniform(1.0, 3.2, n); self.pk = r.uniform(0.2, 1.0, n); self.ph = r.uniform(0, 6.3, n)

    def apply(self, a, plate, cam, t, p):
        if self.haze > 0:
            nf = noise_field(self.seed); off = int(t * 14) % W
            fog = nf[:, off:off + W] if off + W <= nf.shape[1] else nf[:, :W]
            far = np.clip(1 - plate.dout, 0, 1) ** 1.6
            m = (far * (0.7 + 0.6 * fog) * self.haze)[..., None]
            a = a * (1 - m) + self.col * m
        if self.rays and plate.rays is not None:
            R = cv2.warpAffine(plate.rays.astype(np.float32), plate._far_M, (W, H))
            a = a + (R * (0.55 + 0.12 * math.sin(t * 0.7 + self.seed % 7)))[..., None] * np.array([255, 236, 200], np.float32) * 0.5
        if self.dust or self.fire:
            col = np.array([255, 150, 60] if self.fire else [255, 236, 205], np.float32)
            for (x, y), (vx, vy), s, k, ph in zip(self.pp, self.pv, self.ps, self.pk, self.ph):
                if self.fire: vy = -30 - 50 * k; vx = vx * 2
                cx = (x + vx * t - cam['px'] * k * 0.8 + 10 * math.sin(t * 0.5 + ph)) % W
                cy = (y + vy * t - cam['py'] * k * 0.8 + 8 * math.cos(t * 0.4 + ph)) % H
                rr = s * (1 + k); R = int(rr * 3) + 1; x0, y0 = int(cx) - R, int(cy) - R
                if x0 < 0 or y0 < 0 or x0 + 2 * R + 1 > W or y0 + 2 * R + 1 > H: continue
                yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
                amp = (0.9 if self.fire else 0.35) * k * (0.6 + 0.4 * math.sin(t * 2.1 + ph))
                a[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1] += (np.exp(-(xx * xx + yy * yy) / (2 * rr * rr)) * amp)[..., None] * col
            if self.fire:                         # smoke drifting up across the top of the frame
                nf = noise_field(self.seed + 2, 128); off = int(t * 22) % W
                sm = nf[:, off:off + W] if off + W <= nf.shape[1] else nf[:, :W]
                sm = np.roll(sm, -int(t * 30) % H, axis=0) * np.clip(1.2 - _V / H * 1.6, 0, 1)
                a = a * (1 - sm[..., None] * 0.35) + np.array([40, 34, 32], np.float32) * sm[..., None] * 0.35
        return a

# ------------------------------------------------------------------ transitions
def transition2(A, B, p, kind, seed, Bdep=None, info=None):
    e = sstep(p)
    if kind == 'cut': return B
    if kind in ('dissolve', 'match'):
        return A * (1 - e) + B * e
    if kind == 'layered':                           # both images keep moving through the mix
        za = 1 + 0.03 * e; zb = 1.03 - 0.03 * e
        Aw = cv2.warpAffine(A, np.array([[za, 0, W / 2 * (1 - za)], [0, za, H / 2 * (1 - za)]], np.float32), (W, H), borderMode=cv2.BORDER_REFLECT)
        Bw = cv2.warpAffine(B, np.array([[zb, 0, W / 2 * (1 - zb)], [0, zb, H / 2 * (1 - zb)]], np.float32), (W, H), borderMode=cv2.BORDER_REFLECT)
        return Aw * (1 - e) + Bw * e
    if kind == 'depth' and Bdep is not None:        # the new place appears plane by plane, far first
        m = np.clip((e * 1.7 - Bdep * 0.9) / 0.8, 0, 1)[..., None]          # smooth, graded: the distance resolves first
        return A * (1 - m) + B * m
    if kind == 'whip':
        side = 1 if seed % 2 else -1; sh = int(W * 0.45 * e) * side; k = int(10 + 120 * math.sin(math.pi * p))
        a = np.roll(A, sh, axis=1); b = np.roll(B, sh - side * int(W * 0.45), axis=1)
        mix = a * (1 - e) + b * e
        return cv2.blur(mix, (k | 1, 1))
    if kind == 'mapzoom' and info is not None:     # dive from the map marker into the place
        fx, fy = info; za = 1 + 1.6 * e ** 1.6
        Aw = cv2.warpAffine(A, np.array([[za, 0, fx * W * (1 - za)], [0, za, fy * H * (1 - za)]], np.float32), (W, H), borderMode=cv2.BORDER_REFLECT)
        if e > 0.2: Aw = cv2.GaussianBlur(Aw, (0, 0), 1 + 10 * e)
        zb = 1.25 - 0.25 * e
        Bw = cv2.warpAffine(B, np.array([[zb, 0, W / 2 * (1 - zb)], [0, zb, H / 2 * (1 - zb)]], np.float32), (W, H), borderMode=cv2.BORDER_REFLECT)
        if e < 0.7: Bw = cv2.GaussianBlur(Bw, (0, 0), 0.3 + 8 * (1 - e / 0.7))
        k = sstep((p - 0.35) / 0.4)
        return Aw * (1 - k) + Bw * k
    if kind == 'thennow':                           # a lit seam sweeps across: the past on one side, the place today on the other
        xl = W * (1.08 - 1.16 * e); m = np.clip((_U - xl) / 30, 0, 1)[..., None]
        out = A * m + B * (1 - m)
        glow = np.exp(-((_U - xl) / 18) ** 2) * math.sin(math.pi * p)
        return out + glow[..., None] * np.array([255, 214, 150], np.float32) * 0.9
    if kind == 'flash':
        mix = A * (1 - e) + B * e; k = math.sin(math.pi * p) ** 2
        return mix + k * 190 * np.array([1.0, 0.9, 0.75], np.float32)
    if kind == 'dip':
        return A * max(0, 1 - 2 * p) if p < 0.5 else B * sstep(2 * p - 1)
    return A * (1 - e) + B * e

# ------------------------------------------------------------------ finish
_GR = None
def finish2(f, t, lb=0.0):
    global _GR
    if _GR is None:
        r = np.random.default_rng(3); _GR = [cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(6)]
        rr = np.hypot((_U - W / 2) / (W / 2), (_V - H / 2) / (H / 2)); finish2.vig = (1 - 0.36 * np.clip(rr - 0.4, 0, 1) ** 1.5)[..., None].astype(np.float32)
    a = np.clip(f, 0, 255)
    small = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip((small - 185) / 70, 0, 1) * small
    bloom = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 9), (W, H))
    a = a + bloom * np.array([0.30, 0.20, 0.14], np.float32)                  # bloom with a warm halation edge
    x = a / 255; x = x + 0.045 * np.sin(2 * math.pi * x) * (x < 1)            # gentle film S-curve
    a = (0.018 + 0.982 * np.clip(x, 0, 1.2)) * 255
    a = np.where(a > 225, 225 + (a - 225) * 0.45, a)                         # highlight roll-off
    a = a * finish2.vig + _GR[int(t * 30) % 6][..., None] * 5.0
    if lb > 0: bar = int(round(132 * lb)); a[:bar] = 0; a[H - bar:] = 0
    return np.clip(a, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ graphics
def _font(path, s): return ImageFont.truetype(path, s)

def sprite(text, fpath, size, fill, track=0, stroke=0):
    f = _font(fpath, size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    widths = [d.textlength(c, font=f) for c in text]; tw = int(sum(widths) + track * max(0, len(text) - 1)) + 40
    asc, desc = f.getmetrics(); im = Image.new('RGBA', (tw, asc + desc + 30), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    x = 20
    for c, wc in zip(text, widths):
        dd.text((x, 15), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 8, 6, 215) if stroke else None); x += wc + track
    return np.asarray(im, np.float32)

def paste(a, spr, x, y, alpha=1.0, reveal=1.0):
    """Composite a sprite at (x, y) (top-left), with a soft left-to-right reveal."""
    h, w = spr.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return a
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * alpha
    if reveal < 1:
        xs = (np.arange(x0 - x, x1 - x, dtype=np.float32) / w)[None, :, None]
        al = al * np.clip((reveal * 1.25 - xs) / 0.25, 0, 1)
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al
    return a

def gradient_band(a, side='left', strength=0.62, width=0.62):
    xs = (_U / W) if side == 'left' else (1 - _U / W)
    m = np.clip(1 - xs / width, 0, 1) ** 1.3 * strength
    m = np.maximum(m, np.clip((_V / H - 0.62) / 0.38, 0, 1) ** 2 * strength * 0.7) if side == 'lower' else m
    return a * (1 - m[..., None])

class LowerThird:
    def __init__(self, name, role, fonts):
        cap, ita = fonts
        self.n = sprite(name.upper(), cap, 40, (242, 232, 208, 255), track=4)
        self.r = sprite(role, ita, 38, (226, 212, 184, 255))
        self.wide = max(self.n.shape[1], self.r.shape[1])
    def draw(self, a, t):
        """t: seconds since the lower third started (it holds about 5.5 s)."""
        if t < 0 or t > 6.2: return a
        out = sstep((6.2 - t) / 0.6)
        x, y = 118, H - 318
        band = np.clip(1 - (_U - x + 40) / (self.wide + 260), 0, 1) * np.clip((_V - (y - 30)) / 60, 0, 1) * np.clip((y + 190 - _V) / 60, 0, 1)
        a = a * (1 - (band * 0.66 * out * sstep(t / 0.5))[..., None])
        ln = sstep((t - 0.1) / 0.6) * out; L = int(110 * ln)
        if L > 2: cv2.line(a, (x + 20, y + 74), (x + 20 + L, y + 74), (196, 150, 62), 3, cv2.LINE_AA)
        a = paste(a, self.n, x, y - 6 + 8 * (1 - sstep((t - 0.25) / 0.5)), out * sstep((t - 0.25) / 0.5), reveal=sstep((t - 0.25) / 0.7))
        a = paste(a, self.r, x, y + 82 + 10 * (1 - sstep((t - 0.6) / 0.5)), out * sstep((t - 0.6) / 0.5))
        return a

class StatOverlay:
    """A date or number over the live picture: left-hand dark band, a gold rule that draws, the figure, the label."""
    def __init__(self, text, label, fonts):
        self.text, self.label, self.fonts = text, label, fonts
        self.lab = sprite(label, fonts[1], 58, (244, 236, 214, 255), stroke=4)
        self.cache = {}
    def figure(self, s):
        if s not in self.cache:
            size = 172 if len(s) < 12 else 120 if len(s) < 22 else 84
            self.cache[s] = sprite(s, self.fonts[0], size, (246, 222, 166, 255), track=4, stroke=2)
        return self.cache[s]
    def draw(self, a, p, shown, side='left'):
        """side='right' when a lower third already holds the left of the frame."""
        a = gradient_band(a, side, 0.86 * sstep(p / 0.12), 0.74)
        fig = self.figure(shown); wmax = max(fig.shape[1], self.lab.shape[1], 260)
        x = 150 if side == 'left' else W - 150 - wmax; y = H / 2 - fig.shape[0] + 26
        a = paste(a, fig, x, y + 18 * (1 - sstep(p / 0.18)), sstep(p / 0.14))
        L = int(220 * sstep((p - 0.12) / 0.2))
        if L > 2: cv2.line(a, (int(x + 20), int(H / 2 + 40)), (int(x + 20 + L), int(H / 2 + 40)), (200, 156, 64), 4, cv2.LINE_AA)
        a = paste(a, self.lab, x, H / 2 + 58 + 10 * (1 - sstep((p - 0.2) / 0.2)), sstep((p - 0.2) / 0.2))
        return a

class TitleText:
    """Chapter opener or film title over a moving picture: kicker, rule, name revealed left to right, a light sweep."""
    def __init__(self, kicker, name, fonts, big=False):
        cap, ser = fonts
        self.k = sprite(kicker, cap, 34 if not big else 40, (196, 160, 98, 255), track=14)
        self.n = sprite(name, ser if not big else cap, 108 if not big else 112, (240, 228, 200, 255), track=2 if big else 0)
    def draw(self, a, t, dur):
        fin = sstep((dur - t) / 0.8); a = a * (1 - 0.42 * fin * sstep(t / 0.8))
        cx = W / 2; y = H / 2 - 40
        a = paste(a, self.k, cx - self.k.shape[1] / 2, y - 118, fin * sstep((t - 0.2) / 0.6))
        L = int(260 * sstep((t - 0.4) / 0.8)) * fin
        if L > 2:
            cv2.line(a, (int(cx - L), int(y - 40)), (int(cx + L), int(y - 40)), (176, 134, 56), 2, cv2.LINE_AA)
        a = paste(a, self.n, cx - self.n.shape[1] / 2, y - 22, fin, reveal=sstep((t - 0.5) / 1.2))
        sw = (t - 1.2) / 1.6                       # a soft light sweep across the name, once
        if 0 < sw < 1:
            band = np.exp(-((_U - (cx - self.n.shape[1] / 2 + sw * self.n.shape[1])) / 90) ** 2) * np.exp(-((_V - (y + self.n.shape[0] / 2 - 22)) / 70) ** 2)
            a = a + (band * 60 * fin)[..., None] * np.array([1.0, 0.92, 0.75], np.float32)
        return a

# ------------------------------------------------------------------ living pictures (region simulation)
class Living:
    """Makes the parts of a picture that move in life move: water ripples and glints, flames flicker and climb,
    smoke rolls, vegetation sways. Regions are found from colour, depth and the shot description, and only animated
    when the description says they are there (a blue wall is not the sea)."""
    def __init__(self, img, dn, desc, grade, sky=None):
        d = (desc or '').lower(); f = img.astype(np.float32) / 255; r, g, b = f[..., 0], f[..., 1], f[..., 2]
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32); S, V = hsv[..., 1] / 255, hsv[..., 2] / 255
        skym = (sky[1].astype(np.float32) / 255) if sky is not None else 0
        def keep(m, min_area):
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(m); out = np.zeros(m.shape, np.float32)
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] > min_area * m.size: out[lab == i] = 1
            return out
        self.water = self.fire = self.smoke = self.veg = None
        if re.search(r'\b(sea|harbour|bay|river|nile|coast|lake|lagoon|shore|ships?)\b', d) or grade == 'sea':
            m = keep((b > r + 0.06) & (b >= g - 0.06) & (S > 0.22) & (V > 0.18), 0.01)
            m = m * (1 - skym) if np.ndim(skym) else m
            if m.mean() > 0.02: self.water = cv2.GaussianBlur(m, (0, 0), 3)
        if re.search(r'\b(burning|fire|flames|blaze)\b', d) or grade == 'fire':
            m = ((r > 0.72) & (r - g > 0.10) & (g > b + 0.02) & (V > 0.7)).astype(np.float32)
            if m.mean() > 0.003: self.fire = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 4)
            gg = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
            tex = cv2.GaussianBlur(np.abs(cv2.Laplacian(gg, cv2.CV_32F)), (0, 0), 5)
            sm = (S < 0.35) & (V > 0.08) & (V < 0.6) & (tex < 0.02) & (dn < 0.45) & (np.arange(img.shape[0])[:, None] < img.shape[0] * 0.5)
            sm = keep(sm, 0.01)
            if sm.mean() > 0.03: self.smoke = cv2.GaussianBlur(sm, (0, 0), 12)
        if re.search(r'\b(field|grass|garden|forest|trees?|reeds|palms?|savanna|meadow|ruins|site)\b', d):
            m = keep((g > r + 0.02) & (g > b + 0.04) & (S > 0.2) & (dn > 0.25), 0.004)
            if m.mean() > 0.01: self.veg = cv2.GaussianBlur(m, (0, 0), 4) * np.clip(dn, 0, 1)
        self.any = any(x is not None for x in (self.water, self.fire, self.smoke, self.veg))
        if self.any:
            q = lambda m: cv2.resize(m, (img.shape[1] // 4, img.shape[0] // 4)) if m is not None else None
            self.q = {k: q(getattr(self, k)) for k in ('water', 'fire', 'smoke', 'veg')}
            h4, w4 = img.shape[0] // 4, img.shape[1] // 4
            self.yy, self.xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
            self.dn4 = cv2.resize(dn.astype(np.float32), (w4, h4))
        self.shape = img.shape

    def apply(self, src, t):
        if not self.any: return src
        x, y = self.xx, self.yy; dx = np.zeros_like(x); dy = np.zeros_like(x); q = self.q
        if q['water'] is not None:                   # swell and ripples, larger close to the camera
            amp = (0.6 + 1.4 * self.dn4) * q['water']
            dx += amp * (0.6 * np.sin(0.21 * x + 1.3 * t + 0.8 * np.sin(0.11 * y + 0.7 * t)) + 0.4 * np.sin(0.37 * x - 2.1 * t))
            dy += amp * (0.8 * np.sin(0.43 * y - 1.7 * t + 0.5 * np.sin(0.09 * x + t)) + 0.3 * np.sin(0.61 * y + 2.9 * t))
        if q['fire'] is not None:                    # flames lick upward and flicker sideways
            dy += q['fire'] * (1.6 + 1.2 * np.sin(0.5 * y + 7.3 * t + np.sin(0.3 * x))) * -1.0
            dx += q['fire'] * 1.4 * np.sin(0.4 * y - 6.1 * t + 0.2 * x)
        if q['smoke'] is not None:                   # smoke rolls slowly upward and drifts
            dx += q['smoke'] * (3.0 * np.sin(0.05 * y - 0.35 * t + np.sin(0.04 * x + 0.2 * t)) + 1.6 * t)
            dy += q['smoke'] * (2.5 * np.sin(0.06 * x + 0.3 * t) + 1.2 * t)
        if q['veg'] is not None:                     # wind through grass and leaves
            dx += q['veg'] * 0.9 * np.sin(1.6 * t + 0.05 * x + 0.03 * y) * (0.5 + 0.5 * np.sin(0.4 * t + 0.01 * x))
        H_, W_ = self.shape[:2]
        mx = cv2.resize(x * 4 + 2 + dx * 4, (W_, H_)); my = cv2.resize(y * 4 + 2 + dy * 4, (W_, H_))
        out = cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        if q['fire'] is not None:
            fl = cv2.resize(q['fire'], (W_, H_)) * (0.14 * np.sin(9.1 * t) + 0.09 * np.sin(13.7 * t + 1) + 0.06)
            out *= (1 + fl)[..., None]; out *= 1 + 0.025 * math.sin(7.7 * t) * math.sin(3.1 * t + 2)
        if q['water'] is not None:                   # moving sparkles where the light hits the water
            sp = np.clip((np.sin(0.9 * x + 3.1 * t) * np.sin(0.7 * y - 2.3 * t + 0.4 * x) - 0.86) * 7, 0, 1) * q['water'] * (0.3 + self.dn4)
            out += cv2.resize(sp, (W_, H_))[..., None] * np.array([90, 88, 80], np.float32)
        return np.clip(out, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ 3D map flight
def find_marker(canvas):
    """The gold location dot(s) the map generator draws."""
    c = canvas.astype(np.int16); m = (np.abs(c[..., 0] - 176) < 34) & (np.abs(c[..., 1] - 132) < 30) & (np.abs(c[..., 2] - 52) < 30)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    pts = [(cen[i][0] / canvas.shape[1], cen[i][1] / canvas.shape[0]) for i in range(1, n) if 30 < st[i, cv2.CC_STAT_AREA] < 4000
           and 0.6 < st[i, cv2.CC_STAT_WIDTH] / max(1, st[i, cv2.CC_STAT_HEIGHT]) < 1.6]
    return pts

def map_flight(canvas, p, target, many=False):
    """Fly over the map: begin tilted toward the horizon, high and wide, then descend and level out over the place."""
    Hc, Wc = canvas.shape[:2]; e = glide(p); tilt = 1 - sstep((p - 0.25) / 0.6)
    tx, ty = target[0] * Wc, target[1] * Hc
    if many: half_w = lerp_(0.62, 0.42, e) * Wc
    else: half_w = lerp_(0.62, 0.20, e) * Wc
    half_h = half_w * H / W
    cx = lerp_(Wc / 2, tx, e * (0.6 if many else 1.0)); cy = lerp_(Hc / 2 + Hc * 0.08, ty, e * (0.6 if many else 1.0))
    far = 1 + 0.65 * tilt                        # the far (top) edge of the view covers more ground
    up = half_h * (1 + 0.5 * tilt)
    src = np.float32([[cx - half_w * far, cy - up], [cx + half_w * far, cy - up], [cx + half_w, cy + half_h], [cx - half_w, cy + half_h]])
    dst = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    M = cv2.getPerspectiveTransform(src, dst)
    out = cv2.warpPerspective(canvas, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if tilt > 0.02:                              # haze toward the horizon
        hz = np.clip(1 - _V / (H * 0.45), 0, 1) ** 1.6 * 0.55 * tilt
        out = out * (1 - hz[..., None]) + np.array([214, 204, 182], np.float32) * hz[..., None]
    return out
def lerp_(a, b, t): return a + (b - a) * t
