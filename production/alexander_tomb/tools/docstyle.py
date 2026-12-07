"""The "doc" house style (film.json "style": "doc"), modelled on the reference analysis (production/REFERENCE_ANALYSIS.md).

Clean modern explainer graphics instead of parchment and serif cards:
  FlatMap       flat map (bright land, deep sea), pulsing markers, white label pills with leader lines, a camera
                that moves from the wide view to the place being named
  ContextCard   "◆ CONTEXT" fact card, lower left, with its source line
  PunchTitle    a key line of the narration in big condensed capitals over the picture
  ChapterTitle  kicker + big capitals over moving footage, with a light flare
  LowerThird2   place / name and a second line (date, "today", collection); never an "AI" label
  Watermark     channel name, top right
  finish_doc    clean warm grade: no grain, no bars, light vignette, teal shadows and warm highlights
"""
import os, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'fonts')
F_BLACK, F_XB, F_BOLD, F_SEMI, F_MED, F_REG = (os.path.join(FD, f) for f in ('InterDisplay-Black.otf', 'InterDisplay-ExtraBold.otf', 'Inter-Bold.otf', 'Inter-SemiBold.otf', 'Inter-Medium.otf', 'Inter-Regular.otf'))
ACCENT = (245, 184, 61)                  # AncientMysteries amber
NAVY = (14, 18, 44)
LAND, LAND_EDGE, SEA = (124, 205, 128), (232, 246, 226), (34, 94, 214)
_U, _V = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

def sstep(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def font(p, s): return ImageFont.truetype(p, s)

def rgba_text(text, fpath, size, fill, track=0.0, shadow=0):
    f = font(fpath, size); d = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    widths = [d.textlength(c, font=f) for c in text]; tw = int(sum(widths) + track * size * max(0, len(text) - 1)) + 2 * (shadow + 8)
    asc, desc = f.getmetrics(); h = asc + desc + 2 * (shadow + 8)
    im = Image.new('RGBA', (tw, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = shadow + 8
    for c, wc in zip(text, widths): dd.text((x, shadow + 8), c, font=f, fill=fill); x += wc + track * size
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = im.split()[3].filter(ImageFilter.GaussianBlur(shadow))
        sh.putalpha(a.point(lambda v: int(v * 0.75))); out = Image.alpha_composite(sh, im); return np.asarray(out, np.float32)
    return np.asarray(im, np.float32)

def paste(a, spr, x, y, alpha=1.0, scale=1.0):
    if alpha <= 0.002: return a
    if abs(scale - 1) > 1e-3: spr = cv2.resize(spr, (max(1, int(spr.shape[1] * scale)), max(1, int(spr.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = spr.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return a
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255 * alpha
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al; return a

def panel(w, h, r, fill, alpha):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill + (int(255 * alpha),))
    return np.asarray(im, np.float32)

def pill(text, size=30, fg=(20, 24, 40), bg=(255, 255, 255), pad=(22, 10), fpath=None, sub=None):
    f = font(fpath or F_SEMI, size); d = ImageDraw.Draw(Image.new('RGBA', (4, 4))); tw = int(d.textlength(text, font=f))
    sw = int(d.textlength(sub, font=font(F_MED, int(size * 0.62)))) if sub else 0
    w = max(tw, sw) + 2 * pad[0]; h = size + 2 * pad[1] + 6
    im = Image.new('RGBA', (w, h + (int(size * 0.62) + 10 if sub else 0)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,)); dd.text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm')
    if sub: dd.text((w / 2, h + 6), sub, font=font(F_MED, int(size * 0.62)), fill=(255, 255, 255, 235), anchor='mt', stroke_width=3, stroke_fill=(10, 20, 50, 200))
    return np.asarray(im, np.float32)

# ------------------------------------------------------------------ flat map
class FlatMap:
    """spec: {"bounds": [lon0, lon1, lat0, lat1], "target": [lon, lat] or null, "labels": [{"text", "lon", "lat", "sub", "at", "kind"}],
    "zoom": end zoom, "sea_labels": [{"text", "lon", "lat"}]}. Times in "at" are fractions of the shot."""
    def __init__(self, spec, cache):
        import maps as M
        self.spec = spec; lon0, lon1, lat0, lat1 = spec['bounds']; self.S = 2.4      # canvas = 2.4x the screen for sharp zooms
        CW, CH = int(W * self.S), int(H * self.S)
        if not os.path.exists(cache):
            M.W, M.H = CW, CH; P = M.Proj(lon0, lon1, lat0, lat1)
            im = Image.new('RGB', (CW, CH), SEA); d = ImageDraw.Draw(im)
            for ring in M.land():
                pts = [P(x, y) for x, y in ring]
                if all(p[0] < -200 or p[0] > CW + 200 for p in pts) or all(p[1] < -200 or p[1] > CH + 200 for p in pts): continue
                d.polygon(pts, fill=LAND, outline=LAND_EDGE, width=max(2, int(3 * self.S)))
            g = np.asarray(im, np.float32); yy = np.linspace(-1, 1, CH)[:, None]; g *= (1 - 0.10 * yy ** 2)[..., None]   # soft depth shading
            Image.fromarray(g.clip(0, 255).astype(np.uint8)).save(cache)
            json.dump({'proj': [P.lon0, P.lat1, P.cos, P.s, P.ox, P.oy]}, open(cache + '.json', 'w'))
        self.img = np.asarray(Image.open(cache).convert('RGB')); pr = json.load(open(cache + '.json'))['proj']
        self.proj = lambda lon, lat: (pr[4] + (lon - pr[0]) * pr[2] * pr[3], pr[5] + (pr[1] - lat) * pr[3])
        self.labels = []
        for L in spec.get('labels', []):
            kind = L.get('kind', 'place')
            if kind == 'num': spr = pill(L['text'], 26, fg=(20, 20, 30), bg=ACCENT, pad=(12, 6), fpath=F_BOLD)
            else: spr = pill(L['text'], 34, sub=L.get('sub'))
            self.labels.append((L, spr, self.proj(L['lon'], L['lat'])))
        self.sea = [(rgba_text(L['text'], F_SEMI if L.get('dark') else F_MED, 32, (30, 60, 40, 230) if L.get('dark') else (220, 232, 255, 200), track=0.08 if L.get('dark') else 0.25),
                     self.proj(L['lon'], L['lat'])) for L in spec.get('sea_labels', [])]
        self.legend = None
        if spec.get('legend'):
            rows = spec['legend']; h = 40 + 46 * len(rows); im = Image.new('RGBA', (470, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([0, 0, 469, h - 1], 16, fill=NAVY + (215,))
            for i, r_ in enumerate(rows):
                n, _, name = r_.partition('  '); y = 22 + 46 * i
                dd.rounded_rectangle([20, y, 64, y + 32], 16, fill=ACCENT + (255,)); dd.text((42, y + 16), n, font=font(F_BOLD, 20), fill=(20, 20, 30, 255), anchor='mm')
                dd.text((80, y + 16), name, font=font(F_SEMI, 25), fill=(245, 245, 250, 255), anchor='lm')
            self.legend = np.asarray(im, np.float32)
        self.target = self.proj(*spec['target']) if spec.get('target') else (self.img.shape[1] / 2, self.img.shape[0] / 2)

    def frame(self, p, dur):
        e = sstep(p * 1.15); Hc, Wc = self.img.shape[:2]
        z0, z1 = 1.0, self.spec.get('zoom', 2.0)
        z = z0 + (z1 - z0) * e
        cx = Wc / 2 + (self.target[0] - Wc / 2) * e; cy = Hc / 2 + (self.target[1] - Hc / 2) * e
        s = z / self.S; hw, hh = W / (2 * s), H / (2 * s)
        cx = min(max(cx, hw), Wc - hw); cy = min(max(cy, hh), Hc - hh)
        M = np.array([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]], np.float32)
        a = cv2.warpAffine(self.img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR).astype(np.float32)
        scr = lambda q: (q[0] * s + M[0, 2], q[1] * s + M[1, 2])
        for spr, q in self.sea:
            x, y = scr(q)
            if not (spr.shape[1] / 2 < x < W - spr.shape[1] / 2 and 40 < y < H - 40): continue
            a = paste(a, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, 0.85 * sstep((p - 0.1) / 0.15))
        t = p * dur
        for L, spr, q in self.labels:
            ta = L.get('at', 0.2) * dur; k = sstep((t - ta) / 0.35)
            if k <= 0: continue
            x, y = scr(q)
            ph = ((t - ta) * 0.8) % 1                # pulse
            cv2.circle(a, (int(x), int(y)), int(12 + (18 if L.get('kind') == 'num' else 40) * ph), ACCENT, 2 if L.get('kind') == 'num' else 3, cv2.LINE_AA) if ph < 0.95 else None
            cv2.circle(a, (int(x), int(y)), 11, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(a, (int(x), int(y)), 8, ACCENT, -1, cv2.LINE_AA)
            if L.get('kind') == 'num':
                ox, oy = L.get('off', [0, 0])
                if ox or oy: cv2.line(a, (int(x), int(y)), (int(x + ox * k), int(y + oy * k)), (255, 255, 255), 2, cv2.LINE_AA)
                a = paste(a, spr, x + ox - spr.shape[1] / 2, y + oy - spr.shape[0] - (14 if not (ox or oy) else -spr.shape[0] / 2 + spr.shape[0] / 2 + 10), k, 0.85 + 0.15 * k); continue
            dx, dy = L.get('off', [40, -70])
            cv2.line(a, (int(x), int(y)), (int(x + dx * k), int(y + dy * k)), (255, 255, 255), 2, cv2.LINE_AA)
            a = paste(a, spr, x + dx - (spr.shape[1] if dx < 0 else 0) * 1.0, y + dy - spr.shape[0] / 2 + (0 if dy < 0 else 0), k, 0.85 + 0.15 * k)
        if self.legend is not None:
            k = sstep((p - 0.55) / 0.12); a = paste(a, self.legend, W - self.legend.shape[1] - 70 + 50 * (1 - k), H - self.legend.shape[0] - 60, k)
        return a

# ------------------------------------------------------------------ cards and titles
class ContextCard:
    def __init__(self, text, source):
        f = font(F_REG, 30); d = ImageDraw.Draw(Image.new('RGBA', (4, 4))); lines, cur = [], ''
        for wd in text.split():
            if d.textlength((cur + ' ' + wd).strip(), font=f) > 700: lines.append(cur); cur = wd
            else: cur = (cur + ' ' + wd).strip()
        lines.append(cur)
        h = 70 + 42 * len(lines) + 46; w = 780
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle([0, 0, w - 1, h - 1], 14, fill=(10, 14, 30, 200)); dd.rectangle([0, 14, 5, h - 14], fill=ACCENT + (255,))
        dd.text((28, 22), '◆  CONTEXT', font=font(F_BOLD, 22), fill=ACCENT + (255,))
        for i, ln in enumerate(lines): dd.text((28, 62 + 42 * i), ln, font=f, fill=(244, 244, 248, 255))
        dd.text((28, 70 + 42 * len(lines)), 'SOURCE: ' + source, font=font(F_MED, 19), fill=(170, 176, 196, 255))
        self.spr = np.asarray(im, np.float32)
    def draw(self, a, t, dur):
        k = min(sstep(t / 0.45), sstep((dur - t) / 0.45))
        return paste(a, self.spr, W - 90 - self.spr.shape[1] + 60 * (1 - k), H - 120 - self.spr.shape[0], k)   # lower right: the lower third owns the lower left

class PunchTitle:
    def __init__(self, text):
        mk = lambda s_, px: rgba_text(s_, F_BLACK, px, (255, 255, 255, 255), track=0.02, shadow=10)
        T = text.upper(); maxw = W - 280                      # always inside the frame, with a wide safe margin
        spr = mk(T, 104)
        if spr.shape[1] > maxw:
            px = int(104 * maxw / spr.shape[1])
            if px >= 80: spr = mk(T, px)
            else:                                             # too long for one line: two balanced lines
                w = T.split(); cut = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
                l1, l2 = ' '.join(w[:cut]), ' '.join(w[cut:]); px = 96
                while px > 56 and max(mk(l1, px).shape[1], mk(l2, px).shape[1]) > maxw: px -= 4
                a1, a2 = mk(l1, px), mk(l2, px); ww = max(a1.shape[1], a2.shape[1]); gap = -int(px * 0.12)
                spr = np.zeros((a1.shape[0] + a2.shape[0] + gap, ww, 4), a1.dtype)
                spr[:a1.shape[0], (ww - a1.shape[1]) // 2:(ww - a1.shape[1]) // 2 + a1.shape[1]] = a1
                y2 = a1.shape[0] + gap; reg = spr[y2:y2 + a2.shape[0], (ww - a2.shape[1]) // 2:(ww - a2.shape[1]) // 2 + a2.shape[1]]
                np.maximum(reg, a2, out=reg)
        self.spr = spr
    def draw(self, a, t, dur):
        k = min(sstep(t / 0.4), sstep((dur - t) / 0.5)); a = a * (1 - 0.55 * k)
        s = 1.04 - 0.04 * sstep(t / 1.2)
        return paste(a, self.spr, W / 2 - self.spr.shape[1] * s / 2, H / 2 - self.spr.shape[0] * s / 2, k, s)

class ChapterTitle:
    def __init__(self, kicker, title, big=False):
        self.k = rgba_text(kicker.upper(), F_BOLD, 30, ACCENT + (255,), track=0.32, shadow=6)
        mk = lambda s_, px: rgba_text(s_, F_BLACK, px, (255, 255, 255, 255), track=0.01, shadow=12)
        T = title.upper(); maxw = W - 280; base = 150 if not big else 132   # always inside the frame
        spr = mk(T, base)
        if spr.shape[1] > maxw:
            px = int(base * maxw / spr.shape[1])
            if px >= 104: spr = mk(T, px)
            else:                                             # too long for one line: two balanced lines
                w = T.split(); cut = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
                l1, l2 = ' '.join(w[:cut]), ' '.join(w[cut:]); px = base
                while px > 64 and max(mk(l1, px).shape[1], mk(l2, px).shape[1]) > maxw: px -= 4
                a1, a2 = mk(l1, px), mk(l2, px); ww = max(a1.shape[1], a2.shape[1]); gap = -int(px * 0.12)
                spr = np.zeros((a1.shape[0] + a2.shape[0] + gap, ww, 4), a1.dtype)
                spr[:a1.shape[0], (ww - a1.shape[1]) // 2:(ww - a1.shape[1]) // 2 + a1.shape[1]] = a1
                y2 = a1.shape[0] + gap; reg = spr[y2:y2 + a2.shape[0], (ww - a2.shape[1]) // 2:(ww - a2.shape[1]) // 2 + a2.shape[1]]
                np.maximum(reg, a2, out=reg)
        self.t = spr
    def draw(self, a, t, dur):
        k = min(sstep((t - 0.2) / 0.6), sstep((dur - t) / 0.7)); a = a * (1 - 0.38 * min(sstep(t / 0.6), sstep((dur - t) / 0.7)))
        cy = H / 2
        a = paste(a, self.k, W / 2 - self.k.shape[1] / 2, cy - self.t.shape[0] / 2 - self.k.shape[0] + 6, k)
        a = paste(a, self.t, W / 2 - self.t.shape[1] / 2, cy - self.t.shape[0] / 2 + 10, k, 1.03 - 0.03 * sstep(t / 1.5))
        L = int(140 * sstep((t - 0.5) / 0.6) * k)
        if L > 2: cv2.line(a, (int(W / 2 - L), int(cy + self.t.shape[0] / 2 + 10)), (int(W / 2 + L), int(cy + self.t.shape[0] / 2 + 10)), ACCENT, 4, cv2.LINE_AA)
        fx = (t - 0.4) / 1.4                     # a lens flare streak passes once
        if 0 < fx < 1:
            xc = -200 + (W + 400) * fx; band = np.exp(-((_V - cy) / 6) ** 2) * np.exp(-((_U - xc) / 500) ** 2) + 0.6 * np.exp(-(((_U - xc) ** 2 + (_V - cy) ** 2) / (90 ** 2)))
            a = a + (band * 120 * math.sin(math.pi * fx))[..., None] * np.array([1.0, 0.85, 0.6], np.float32)
        return a

class LowerThird2:
    def __init__(self, name, role):
        self.n = rgba_text(name.upper(), F_BOLD, 34, (255, 255, 255, 255), track=0.06, shadow=5)
        self.r = rgba_text(role, F_MED, 28, (226, 228, 236, 255), shadow=5)   # no "AI" tags on screen (house rule); reconstructions are disclosed in the description
    def draw(self, a, t):
        if t < 0 or t > 6.0: return a
        k = min(sstep(t / 0.45), sstep((6.0 - t) / 0.5)); x = 96 - 40 * (1 - k); y = H - 230
        reg = a[int(y) - 20:int(y) + 130, 60:760]
        if reg.size and reg.mean() > 140:            # a bright picture (a drawing, a pale wall): a soft dark backing keeps the caption readable
            yy, xx = np.mgrid[0:H - int(y) + 60, 0:900].astype(np.float32)
            m = np.clip(1 - xx / 900, 0, 1) ** 1.2 * np.clip(yy / 80, 0, 1) * 0.62 * k
            a[int(y) - 60:, :900] *= (1 - m[..., None])
        cv2.rectangle(a, (int(x), int(y + 14)), (int(x + 6), int(y + 104)), ACCENT, -1) if k > 0.5 else None
        a = paste(a, self.n, x + 14, y, k); a = paste(a, self.r, x + 22, y + 62, k)
        return a

class Stamp:
    """Place and time stamp, top left: small amber kicker with a thin rule, the date in white, typed on (Documentario style)."""
    def __init__(self, place, when):
        self.k = rgba_text(place.upper(), F_BOLD, 27, ACCENT + (255,), track=0.20, shadow=8)
        self.when = when.upper()
        self.full = rgba_text(self.when, F_BOLD, 44, (255, 255, 255, 255), track=0.06, shadow=6)
    def draw(self, a, t, dur=5.2):
        if t < 0 or t > dur: return a
        k = min(sstep(t / 0.4), sstep((dur - t) / 0.5)); x, y = 96, 92
        a[:300, :1200] *= (1 - 0.62 * k * np.clip(1 - np.mgrid[0:300, 0:1200][1] / 1200, 0, 1)[..., None] ** 0.7 * np.clip(1 - np.mgrid[0:300, 0:1200][0] / 300, 0, 1)[..., None] ** 0.7)
        a = paste(a, self.k, x, y, k)
        rl = int(60 + 220 * sstep((t - 0.1) / 0.6)); ly = int(y + self.k.shape[0] + 6); ln = a.copy(); cv2.line(ln, (x + 4, ly), (x + 4 + rl, ly), ACCENT, 2, cv2.LINE_AA); a = a * (1 - k) + ln * k
        n = max(0, min(len(self.when), int((t - 0.35) / 0.045)))   # typed on, letter by letter
        if n:
            frac = n / len(self.when); w = int(self.full.shape[1] * frac) if n < len(self.when) else self.full.shape[1]
            a = paste(a, self.full[:, :max(1, w)], x, y + self.k.shape[0] + 16, k)
        return a

class QuoteCard:
    """A quotation over the picture: white text centred low, wrapped to at most ~40 characters a line, with its source line."""
    def __init__(self, q, src):
        import textwrap
        size = 64 if len(q) <= 60 else 52 if len(q) <= 130 else 44
        lines = textwrap.wrap(q, 40 if size == 64 else 52 if size == 52 else 60)
        self.lines = [rgba_text(l, F_BOLD, size, (255, 255, 255, 255), shadow=10) for l in lines]
        self.s = rgba_text(src.upper(), F_SEMI, 24, ACCENT + (255,), track=0.18, shadow=5)
        self.lh = int(size * 1.22)
    def draw(self, a, t, dur):
        if t < 0.4: return a
        k = min(sstep((t - 0.4) / 0.7), sstep((dur - t) / 0.5)); n = len(self.lines)
        y = min(H * 0.62, H - 90 - self.s.shape[0] - n * self.lh)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= (1 - 0.5 * k * np.clip((yy - (y / H - 0.15)) / 0.6, 0, 1))
        for i, l in enumerate(self.lines):
            a = paste(a, l, W / 2 - l.shape[1] / 2, y + i * self.lh + 16 * (1 - k), k)
        a = paste(a, self.s, W / 2 - self.s.shape[1] / 2, y + n * self.lh + 14, k)
        return a

class Watermark:
    def __init__(self, text='ANCIENT WORLD FILES'):
        self.spr = rgba_text('◆ ' + text, F_BOLD, 22, (255, 255, 255, 170), track=0.18, shadow=4)
    def draw(self, a): return paste(a, self.spr, W - self.spr.shape[1] - 48, 40, 0.9)

_VIG = None
def finish_doc(f, t):
    global _VIG
    if _VIG is None:
        rr = np.hypot((_U - W / 2) / (W / 2), (_V - H / 2) / (H / 2)); _VIG = (1 - 0.16 * np.clip(rr - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)
    a = np.clip(f, 0, 255) / 255
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    a = a + (1 - lum) * np.array([-0.018, 0.004, 0.030], np.float32) * (1 - lum) + lum * lum * np.array([0.030, 0.012, -0.022], np.float32)   # teal shadows, warm highlights
    a = a + 0.05 * np.sin(2 * math.pi * a) * (a < 1)                         # clean S-curve
    small = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = np.clip((small - 0.80) / 0.2, 0, 1) * small
    a = a + cv2.resize(cv2.GaussianBlur(hi, (0, 0), 8), (W, H)) * 0.18      # gentle bloom
    a = np.clip(a * _VIG, 0, 1) * 255
    return a.astype(np.uint8)
