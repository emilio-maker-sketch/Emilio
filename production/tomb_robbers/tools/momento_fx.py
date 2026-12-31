"""Momento-class look for film.py (see production/MOMENTO_SYSTEM.md).

- grade: desaturated teal/amber split tone, vignette, fine grain, drifting dust
- lower thirds: italic serif (EB Garamond) names/places, small sans honesty kicker, slide-up fade
- pop text: compact white sans number/word over the picture (scale-in, optional count-up, red for deaths), italic serif sub
- annotations drawn on the picture: dimension box, red pencil circle, X, arrow, numbered markers, underline
- chapter title: bold serif place-style title with a warm light-leak flash
"""
import os, math, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, '..', 'tollense', 'world', 'fonts')
def _f(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght is not None:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
SERIF_I = lambda s, w=500: _f('EBGaramond-Italic.ttf', s, w)
SERIF = lambda s, w=500: _f('EBGaramond.ttf', s, w)
SANS_B = lambda s: _f('InterDisplay-Black.otf', s)
SANS = lambda s: _f('Inter-SemiBold.otf', s)
WHITE, CREAM, RED, GOLD = (255, 255, 255), (242, 232, 210), (214, 48, 38), (232, 184, 76)

def ease_out_back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.4; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0.0), 1.0))

# ------------------------------------------------------------------ grade + grain + dust
_V = {}
def _vig():
    if 'v' not in _V:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _V['v'] = (1 - 0.38 * np.clip(r - 0.45, 0, 1) ** 1.3)[..., None].astype(np.float32)
        rng = np.random.default_rng(7)
        _V['grain'] = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] for _ in range(6)]
        dust = np.zeros((H * 2, W), np.float32)
        for _ in range(170):
            x, y, s = rng.integers(0, W), rng.integers(0, H * 2), rng.uniform(1.2, 3.6)
            cv2.circle(dust, (int(x), int(y)), int(s), float(rng.uniform(0.35, 1.0)), -1, cv2.LINE_AA)
        _V['dust'] = cv2.GaussianBlur(dust, (0, 0), 1.6)
    return _V
def grade(f, t, strength=1.0):
    V = _vig(); x = f / 255.0
    lum = (x[..., 0:1] * 0.114 + x[..., 1:2] * 0.587 + x[..., 2:3] * 0.299)
    x = lum + (x - lum) * 0.86                                    # desaturate ~14%
    ws, wh = (1 - lum) ** 2, lum ** 2
    x = x + ws * np.array([0.045, 0.012, -0.025], np.float32) * strength + wh * np.array([-0.035, 0.004, 0.03], np.float32) * strength
    x = np.clip((x - 0.5) * 1.07 + 0.5, 0, 1)
    x = x * V['v']
    g = V['grain'][int(t * 24) % 6]; x = x + g * 0.018
    off = int((t * 14) % H); d = V['dust'][off:off + H]; dx = int(8 * math.sin(t * 0.3))
    d = np.roll(d, dx, axis=1)[..., None]
    x = 1 - (1 - x) * (1 - d * 0.10)                              # screen-blend dust motes
    return np.clip(x, 0, 1) * 255

# ------------------------------------------------------------------ helpers
def _rgba_to_layer(im):
    a = np.array(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3:4] / 255
def comp(f, layer, k=1.0):
    rgb, al = layer; al = al * k
    return f * (1 - al) + rgb * al
def _shadowed(im, blur=10, op=0.85):
    a = np.array(im)[..., 3].astype(np.float32); sh = cv2.GaussianBlur(a, (0, 0), blur) * op
    base = np.zeros((H, W, 4), np.uint8); base[..., 3] = np.clip(sh, 0, 255).astype(np.uint8)
    return Image.alpha_composite(Image.fromarray(base, 'RGBA'), im)

# ------------------------------------------------------------------ lower third (italic serif)
_LT = {}
def lower_third(g, k):
    key = (g.get('kick', ''), g.get('title', ''), g.get('sub', ''), g.get('credit', ''))
    if key not in _LT:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        # name card: bold italic serif (Momento), bottom-left so it clears the border of framed archival prints
        x, y = 104, H - 92
        if key[2]: d.text((x, y), key[2], font=SERIF_I(32), fill=CREAM + (235,), anchor='ls'); y -= 46
        if key[1]:
            ft = SERIF_I(66, 680)
            while d.textlength(key[1], font=ft) > W - 420 and ft.size > 40: ft = SERIF_I(ft.size - 4, 680)
            d.text((x, y), key[1], font=ft, fill=WHITE + (255,), anchor='ls'); y -= 70
        if key[0]:
            cx = x
            for ch in key[0].upper(): d.text((cx, y), ch, font=SANS(17), fill=GOLD + (255,), anchor='ls'); cx += d.textlength(ch, font=SANS(17)) + 5
        im = _shadowed(im, 9, 0.9)
        if key[3]:
            d = ImageDraw.Draw(im); tw = d.textlength(key[3], font=SANS(16)); d.text((W - 36 - tw, H - 36), key[3], font=SANS(16), fill=(235, 228, 215, 170))
        _LT[key] = _rgba_to_layer(im)
    rgb, al = _LT[key]
    dy = int((1 - k) * 14)
    if dy: rgb = np.roll(rgb, dy, axis=0); al = np.roll(al, dy, axis=0)
    return rgb, al

# ------------------------------------------------------------------ pop text (replaces full-screen big cards)
def _countup(text, p):
    m = re.match(r'^([~≈]?)([\d,\.]+)(.*)$', text)
    if not m: return text
    pre, num, suf = m.groups(); v = float(num.replace(',', ''))
    cur = v * min(1.0, p / 0.8)
    s = f'{int(round(cur)):,}' if (',' in num or v >= 1000) else (f'{cur:.1f}' if '.' in num else f'{int(round(cur))}')
    return pre + s + suf
def pop_layer(g, t):
    p = t - g['t0']; text = g['big']; sub = g.get('bigsub', '')
    if g.get('count') and p < 0.85: text = _countup(text, p)
    col = RED if g.get('red') else WHITE
    fb = SANS_B(118); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    while d.textlength(text, font=fb) > W - 240 and fb.size > 50: fb = SANS_B(fb.size - 8)
    num = bool(re.match(r'^[~≈]?\d', text))
    pos = g.get('pos') or ([0.73, 0.27] if num else [0.5, 0.56])   # numbers sit top-right like Momento's counters
    cx, cy = pos[0] * W, pos[1] * H
    d.text((cx, cy), text, font=fb, fill=col + (255,), anchor='ms')
    if sub: d.text((cx, cy + 58), sub, font=SERIF_I(42), fill=CREAM + (255,), anchor='ms')
    im = _shadowed(im, 14, 0.95)
    s = 0.86 + 0.14 * ease_out_back(p / 0.28)
    rgb, al = _rgba_to_layer(im)
    if abs(s - 1) > 1e-3:
        M = np.array([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]], np.float32)
        rgb = cv2.warpAffine(rgb, M, (W, H)); al = cv2.warpAffine(al[..., 0], M, (W, H))[..., None]
    k = ease(p / 0.2) * (1 - ease((t - (g['t1'] - 0.3)) / 0.3))
    return rgb, al, k

# ------------------------------------------------------------------ annotations drawn on the picture
def ann_layer(g, t):
    anns = g.get('ann') or []
    if not anns: return None
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); drew = False
    for a in anns:
        p = t - (g['t0'] + a.get('t', 0.25))
        if p < 0: continue
        drew = True; col = (RED if a.get('red', True) else WHITE) + (255,)
        k = a['k']
        if k == 'box':
            x0, y0, x1, y1 = [v * s for v, s in zip(a['r'], (W, H, W, H))]; e = ease_out_back(p / 0.45)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * min(e, 1.02), (y1 - y0) / 2 * min(e, 1.02)
            d.rectangle([cx - hw, cy - hh, cx + hw, cy + hh], outline=WHITE + (255,), width=4)
            if a.get('label') and p > 0.35: d.text((cx, cy - hh - 18), a['label'], font=SANS(34), fill=WHITE + (255,), anchor='ms')
        elif k == 'circle':
            cx, cy, r = a['c'][0] * W, a['c'][1] * H, a['rad'] * H; e = min(1.0, p / 0.5)
            pts = [(cx + r * 1.12 * math.cos(th) * (1 + 0.04 * math.sin(3 * th)), cy + r * 0.92 * math.sin(th)) for th in np.linspace(-0.6, -0.6 + 2 * math.pi * 1.08 * e, 80)]
            if len(pts) > 1: d.line(pts, fill=col, width=7, joint='curve')
        elif k == 'x':
            cx, cy, s = a['c'][0] * W, a['c'][1] * H, a.get('s', 0.08) * H; e1, e2 = min(1, p / 0.18), min(1, max(0, (p - 0.18) / 0.18))
            d.line([(cx - s, cy - s), (cx - s + 2 * s * e1, cy - s + 2 * s * e1)], fill=col, width=12)
            if e2 > 0: d.line([(cx + s, cy - s), (cx + s - 2 * s * e2, cy - s + 2 * s * e2)], fill=col, width=12)
        elif k == 'arrow':
            (ax, ay), (bx, by) = [(v[0] * W, v[1] * H) for v in (a['a'], a['b'])]; e = min(1, p / 0.4)
            ex, ey = ax + (bx - ax) * e, ay + (by - ay) * e; d.line([(ax, ay), (ex, ey)], fill=col, width=7)
            if e >= 1:
                ang = math.atan2(by - ay, bx - ax)
                for s_ in (2.6, -2.6): d.line([(bx, by), (bx + 34 * math.cos(ang + s_), by + 34 * math.sin(ang + s_))], fill=col, width=7)
            if a.get('label'): d.text((ax, ay - 16), a['label'], font=SANS(36), fill=WHITE + (255,), anchor='ms')
        elif k == 'markers':
            for i, (mx, my) in enumerate(a['pts']):
                q = p - i * a.get('step', 0.35)
                if q < 0: break
                r = 26 * ease_out_back(q / 0.25); X, Y = mx * W, my * H
                d.ellipse([X - r, Y - r, X + r, Y + r], fill=(RED if a.get('red', True) else WHITE) + (235,), outline=WHITE + (255,), width=3)
                if r > 18: d.text((X, Y + 1), str(i + 1), font=SANS(28), fill=WHITE + (255,), anchor='mm')
        elif k == 'underline':
            x0, x1, y = a['x0'] * W, a['x1'] * W, a['y'] * H; e = min(1, p / 0.4)
            d.line([(x0, y), (x0 + (x1 - x0) * e, y + 4 * math.sin(e * 6))], fill=col, width=7)
        elif k == 'label':
            if p > 0: d.text((a['c'][0] * W, a['c'][1] * H), a['text'], font=SERIF_I(a.get('size', 46)), fill=WHITE + (255,), anchor='mm')
    if not drew: return None
    im = _shadowed(im, 6, 0.8)
    return _rgba_to_layer(im)

# ------------------------------------------------------------------ chapter title + light leak
_CH = {}
def chapter_layer(num, title):
    key = (num, title)
    if key not in _CH:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        tt = title.title().replace("'S ", "'s ").replace("Dna", "DNA").replace("Didn'T", "Didn't")
        f = SERIF(104, 600)
        while d.textlength(tt, font=f) > W - 260: f = SERIF(f.size - 6, 600)
        d.text((W / 2, H / 2 + 20), tt, font=f, fill=WHITE + (255,), anchor='ms')
        lab = f'CHAPTER {num}'; cx = W / 2 - (sum(d.textlength(c, font=SANS(19)) + 8 for c in lab) - 8) / 2
        for c in lab: d.text((cx, H / 2 - 92), c, font=SANS(19), fill=GOLD + (255,)); cx += d.textlength(c, font=SANS(19)) + 8
        d.line([(W / 2 - 70, H / 2 + 58), (W / 2 + 70, H / 2 + 58)], fill=GOLD + (255,), width=3)
        _CH[key] = _rgba_to_layer(_shadowed(im, 14, 0.95))
    return _CH[key]
_LL = {}
def light_leak(k):
    if 'l' not in _LL:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W * 0.05) / (W * 0.55)) ** 2 + ((yy - H * 0.35) / (H * 0.8)) ** 2)
        _LL['l'] = np.clip(1 - r, 0, 1)[..., None] ** 1.5 * np.array([60, 150, 255], np.float32)
    return _LL['l'] * k

# ------------------------------------------------------------------ big-word captions as timed stacks (29-30 Dec fix)
# A caption is no longer tied to one shot: it holds at least POP_MIN seconds, and words that come within
# POP_JOIN seconds of each other build up as lines of one caption (max 3) instead of flashing one after another.
POP_MIN, POP_JOIN, POP_GAP, POP_MAXLINES = 3.0, 6.0, 1.2, 4
_NUM = re.compile(r'^[~≈]?[\d,]+(\+| kg| IN \d+)?$')   # pure figures go top-right; '30s OR 40s?' is a phrase

def schedule_pops(seq, blockers):
    """seq: shots with t0/t1/big. blockers: sorted (t0, t1) spans where no caption may show (graphics, quotes, chapter cards).
    Returns a list of stacks {t0, t1, lines:[{text, sub, t, red, count}], pos} and a log of what was merged or dropped."""
    items = [g for g in seq if g.get('big')]
    stacks, log = [], []
    for g in items:
        it = dict(text=g['big'], sub=g.get('bigsub', ''), t=g['t0'], red=bool(g.get('red')), count=bool(g.get('count')))
        num = bool(_NUM.match(it['text']))
        cur = stacks[-1] if stacks else None
        if cur and it['text'] in [l['text'] for l in cur['lines']]:
            cur['want'] = max(cur['want'], it['t'] + POP_MIN); log.append(('dup-extend', it['text'], round(it['t'], 1))); continue
        if cur and not num and not cur['num'] and it['t'] - cur['lines'][-1]['t'] <= POP_JOIN and len(cur['lines']) < POP_MAXLINES:
            cur['lines'].append(it); cur['want'] = it['t'] + POP_MIN; log.append(('stack', it['text'], round(it['t'], 1))); continue
        stacks.append(dict(t0=it['t'], want=it['t'] + POP_MIN, lines=[it], num=num, pos=g.get('pos')))
    out = []
    for k, s in enumerate(stacks):
        if out and s['t0'] < out[-1]['t1'] + POP_GAP:              # too close to the previous caption: wait for it, or drop
            shift = out[-1]['t1'] + POP_GAP - s['t0']
            if shift > 1.5:
                log.append(('drop', s['lines'][0]['text'], round(s['t0'], 1))); continue
            s['t0'] += shift
            for l in s['lines']: l['t'] = max(l['t'], s['t0'])
            s['want'] = max(s['want'], s['lines'][-1]['t'] + POP_MIN)
        end = s['want']
        nxt = stacks[k + 1]['t0'] if k + 1 < len(stacks) else 1e9
        end = min(max(end, s['lines'][-1]['t'] + 2.4), max(nxt - POP_GAP, s['lines'][-1]['t'] + 2.4))
        for b0, b1 in blockers:                                    # never run into a graphic / quote / chapter card
            if s['t0'] < b0 < end: end = b0 - 0.1
            if b0 <= s['t0'] < b1: end = s['t0']
        if end - s['lines'][-1]['t'] < 1.8:
            log.append(('drop-blocked', s['lines'][0]['text'], round(s['t0'], 1))); continue
        s['t1'] = end; out.append(s)
    return out, log

def stack_layer(s, t):
    lines = [l for l in s['lines'] if t >= l['t']]
    if not lines: return None
    n = len(s['lines']); multi = n > 1
    num = s['num']
    pos = s.get('pos') or ([0.73, 0.27] if num else [0.5, 0.56 if not multi else 0.50])
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    size = 118 if not multi else 96
    fb = SANS_B(size)
    while max(d.textlength(l['text'], font=fb) for l in s['lines']) > W - 240 and fb.size > 50: fb = SANS_B(fb.size - 8)
    lh = fb.size * 1.18
    y0 = pos[1] * H - (n - 1) * lh / 2
    rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W, 1), np.float32)
    for j, l in enumerate(s['lines']):
        if t < l['t']: continue
        p = t - l['t']; text = _countup(l['text'], p) if l['count'] and p < 0.85 else l['text']
        li = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(li)
        cx, cy = pos[0] * W, y0 + j * lh
        ld.text((cx, cy), text, font=fb, fill=(RED if l['red'] else WHITE) + (255,), anchor='ms')
        if l['sub'] and not multi: ld.text((cx, cy + 58), l['sub'], font=SERIF_I(42), fill=CREAM + (255,), anchor='ms')
        li = _shadowed(li, 14, 0.95); r, a = _rgba_to_layer(li)
        sc = 0.86 + 0.14 * ease_out_back(p / 0.28)
        if abs(sc - 1) > 1e-3:
            M = np.array([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]], np.float32)
            r = cv2.warpAffine(r, M, (W, H)); a = cv2.warpAffine(a[..., 0], M, (W, H))[..., None]
        a = a * _ease(p / 0.25)
        rgb = rgb * (1 - a) + r * a; al = al + a * (1 - al)
    k = 1 - _ease((t - (s['t1'] - 0.35)) / 0.35)
    return rgb, al, k

def _ease(x):
    x = min(max(x, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * x)
