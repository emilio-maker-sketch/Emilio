"""Photo-documentary renderer for the POV series (no 3D): real images, sub-pixel Ken Burns, quick cuts, labels, clock.

python3 tools/film.py check                 # validate shots.json against the timeline (coverage, files)
python3 tools/film.py sheet out.jpg [step]  # contact sheet of frames every `step` seconds (default 6)
python3 tools/film.py render [--workers 4]  # build/film_video.mp4 (silent), rendered in parallel parts

shots.json: [{"s": global sentence index, "img": path | "clip": path, "a": [x0,y0,x1,y1], "b": [...],
              "kick": "", "title": "", "sub": "", "credit": "", "n": share of the sentence (default 1)}]
A shot runs from its sentence's start (minus LEADIN) to the next shot's start. Shots listed for the same sentence
split its time by their "n" weights. Chapter-card gaps get the card over the previous shot, darkened.
"""
import os, sys, json, math, subprocess, glob
import numpy as np, cv2
import momento_fx as MX
MOMENTO = os.environ.get('STYLE', 'momento') == 'momento'
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
LEADIN, XF, MAXHOLD = 0.12, 0.30, 5.2                      # cut slightly before the words; short dissolve between shots
FONTS = os.path.join(ROOT, '..', 'tollense', 'world', 'fonts')
F_K = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 22)
F_T = ImageFont.truetype(os.path.join(FONTS, 'InterDisplay-ExtraBold.otf'), 48)
F_S = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 23)
F_C = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 17)
F_CLK = ImageFont.truetype(os.path.join(FONTS, 'InterDisplay-ExtraBold.otf'), 30)
F_CLKS = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 18)
F_CIN = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 80)
F_BIG = ImageFont.truetype(os.path.join(FONTS, 'InterDisplay-Black.otf'), 190)
F_BIGS = ImageFont.truetype(os.path.join(FONTS, 'Inter-SemiBold.otf'), 34)
GOLD = (255, 198, 64)
TL = json.load(open(os.path.join(ROOT, 'build', 'timeline.json')))
SENTS = [(s[0], s[1], s[2], ci) for ci, c in enumerate(TL['chapters']) for p in c['paras'] for s in p['s']]
CLOCK = json.load(open(os.path.join(ROOT, 'clock.json'))) if os.path.exists(os.path.join(ROOT, 'clock.json')) else []
NUMW = 'ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN SIXTEEN'.split()

def ease(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0.0), 1.0))

# ---------------------------------------------------------------- shots -> timed segments
def segments():
    shots = json.load(open(os.path.join(ROOT, 'shots.json')))
    by = {}
    for sh in shots: by.setdefault(sh['s'], []).append(sh)
    seq = []
    for si in sorted(by):
        st, en = SENTS[si][0], SENTS[si][1]
        grp = by[si]; tot = sum(g.get('n', 1) for g in grp); t = st
        for g in grp:
            seq.append(dict(g, t0=t - LEADIN if t == st else t)); t += (en - st) * g.get('n', 1) / tot
    for i, g in enumerate(seq):
        g['t1'] = seq[i + 1]['t0'] if i + 1 < len(seq) else TL['total']
    if seq: seq[0]['t0'] = 0.0
    for i, g in enumerate(seq):                      # a clip never runs past its end: the next shot starts earlier
        if 'clip' in g and i + 1 < len(seq):
            mx = (clip_info(g['clip'])[1] - g.get('off', 0) - 0.05) / g.get('spd', 1.0)
            if g['t1'] - g['t0'] > mx: g['t1'] = g['t0'] + mx; seq[i + 1]['t0'] = g['t1']
    # Momento pacing floor: no flash shots. A still under 1.3 s (no caption) gives its time to a neighbour;
    # a new clip under 1.7 s takes the time of the uncaptioned still before it in the same sentence.
    def _cap(g): return any(g.get(k) for k in ('big', 'quote', 'kick', 'title'))
    k = 0
    while k < len(seq):
        g = seq[k]; d = g['t1'] - g['t0']
        if 'clip' in g and '/m' in g['clip'] and d < 1.7 and k > 0 and 'img' in seq[k - 1] and not _cap(seq[k - 1]) and seq[k - 1]['s'] == g['s']:
            g['t0'] = seq[k - 1]['t0']; del seq[k - 1]; k -= 1; continue
        if 'img' in g and d < 1.3 and _cap(g):
            if k + 1 < len(seq) and 'img' in seq[k + 1] and not _cap(seq[k + 1]):
                g['t1'] = seq[k + 1]['t1']; del seq[k + 1]; continue
            if k > 0 and 'img' in seq[k - 1] and not _cap(seq[k - 1]):
                g['t0'] = seq[k - 1]['t0']; del seq[k - 1]; k -= 1; continue
        if 'img' in g and d < 1.3 and not _cap(g) and 0 < k:
            seq[k - 1]['t1'] = g['t1']; del seq[k]; continue
        k += 1
    for i, g in enumerate(seq):
        if 'clip' in g and i + 1 < len(seq):
            mx = (clip_info(g['clip'])[1] - g.get('off', 0) - 0.05) / g.get('spd', 1.0)
            if g['t1'] - g['t0'] > mx: g['t1'] = g['t0'] + mx; seq[i + 1]['t0'] = g['t1']
    # retention: no still image holds longer than MAXHOLD; split it into reframed halves (alternate detail crops)
    out = []
    ALT = [[0.0, 0.0, 0.62, 0.62], [0.38, 0.38, 1.0, 1.0], [0.38, 0.0, 1.0, 0.62], [0.0, 0.38, 0.62, 1.0], [0.18, 0.18, 0.82, 0.82]]
    for k, g in enumerate(seq):
        d = g['t1'] - g['t0']
        if 'img' in g and d > MAXHOLD and not g.get('gfx'):
            parts = int(math.ceil(d / MAXHOLD)); step = d / parts
            for j in range(parts):
                h = dict(g, t0=g['t0'] + j * step, t1=g['t0'] + (j + 1) * step)
                if j:
                    a = ALT[(k + j) % len(ALT)]; cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
                    h['a'] = a; h['b'] = [cx - 0.27, cy - 0.27, cx + 0.27, cy + 0.27]
                    for key in ('kick', 'title', 'sub', 'big', 'bigsub', 'quote'): h.pop(key, None)
                    h['pz'] = 0.14 * j
                out.append(h)
        else: out.append(g)
    return out

# ---------------------------------------------------------------- image cache
_IMG = {}
def img(path):
    if path not in _IMG:
        im = cv2.imread(os.path.join(ROOT, path), cv2.IMREAD_COLOR)
        if im is None: raise SystemExit(f'missing image {path}')
        h, w = im.shape[:2]; s = min(1.0, 3200 / max(h, w))
        if s < 1: im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        _IMG[path] = im
        if len(_IMG) > 40: _IMG.pop(next(iter(_IMG)))
    return _IMG[path]

def rect16x9(r, iw, ih):
    x0, y0, x1, y1 = r[0] * iw, r[1] * ih, r[2] * iw, r[3] * ih
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > 16 / 9: h = w * 9 / 16
    else: w = h * 16 / 9
    w = min(w, iw, ih * 16 / 9)
    h = w * 9 / 16
    cx, cy = min(max(cx, w / 2), iw - w / 2), min(max(cy, h / 2), ih - h / 2)
    return cx, cy, w

_CLIP = {}; _CINFO = {}
def clip_info(path):
    if path not in _CINFO:
        c = cv2.VideoCapture(os.path.join(ROOT, path)); fps = c.get(cv2.CAP_PROP_FPS) or 30; n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release()
        _CINFO[path] = (fps, n / fps)
    return _CINFO[path]
_LAST = {}
def clip_frame(path, k):
    cap = _CLIP.get(path)
    if cap is None or cap[1] != k:
        if cap is None or cap[1] > k: cap = [cv2.VideoCapture(os.path.join(ROOT, path)), 0]
        while cap[1] < k: cap[0].grab(); cap[1] += 1
        _CLIP[path] = cap
    ok, fr = cap[0].read(); cap[1] += 1
    if ok:
        if fr.shape[1] != W: fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_LANCZOS4)
        if '/stock/' in path:   # Pexels footage is often flat/log-like: lift contrast and saturation to sit with the AI clips
            f = fr.astype(np.float32); f = (f - 118.0) * 1.2 + 118.0
            g_ = f.mean(axis=2, keepdims=True); f = g_ + (f - g_) * 1.15
            fr = np.clip(f, 0, 255).astype(np.uint8)
        _LAST[path] = fr; return fr
    return _LAST.get(path, np.zeros((H, W, 3), np.uint8))

def shot_frame(g, t):
    if 'clip' in g:
        fps, _ = clip_info(g['clip'])
        return clip_frame(g['clip'], int(round(((t - g['t0']) * g.get('spd', 1.0) + g.get('off', 0)) * fps))).astype(np.float32)
    if g.get('gfx'):
        src = img(g['img']); e = ease((t - g['t0']) / max(0.5, g['t1'] - g['t0'])); z = 1.0 + 0.045 * e
        M = np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]], np.float32)
        return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if g.get('pr', None) is True or g.get('crop') or (g.get('pr', None) is None and min(img(g['img']).shape[:2]) < 1100):
        return print_frame(g, t)
    src = img(g['img']); ih, iw = src.shape[:2]
    A = rect16x9(g.get('a', [0, 0, 1, 1]), iw, ih); B = rect16x9(g.get('b', g.get('a', [0.04, 0.04, 0.96, 0.96])), iw, ih)
    # never a near-static hold: at least ~12% zoom change plus a small drift over the shot
    r = B[2] / A[2]
    if 0.88 < r < 1.0: B = (B[0], B[1], A[2] * 0.88)
    elif 1.0 <= r < 1.12: B = (B[0], B[1], A[2] * 1.12) if A[2] * 1.12 <= min(iw, ih * 16 / 9) else (B[0], B[1], A[2] * 0.88)
    B = (min(max(B[0] + A[2] * 0.03, B[2] / 2), iw - B[2] / 2), B[1], B[2])
    e = ease((t - g['t0']) / max(0.5, g['t1'] - g['t0']))
    cx, cy, w = [a + (b - a) * e for a, b in zip(A, B)]
    s = W / w
    M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
    fr = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    return fr.astype(np.float32)

_PR = {}
def print_layers(path, crop=None):
    key = (path, tuple(crop) if crop else None)
    if key not in _PR:
        src = img(path)
        if crop:
            h0, w0 = src.shape[:2]; src = src[int(crop[1] * h0):int(crop[3] * h0), int(crop[0] * w0):int(crop[2] * w0)]
        ih, iw = src.shape[:2]
        sc = max(W / iw, H / ih); bgi = cv2.resize(src, (int(iw * sc) + 2, int(ih * sc) + 2))
        y0, x0 = (bgi.shape[0] - H) // 2, (bgi.shape[1] - W) // 2; bgi = bgi[y0:y0 + H, x0:x0 + W]
        bgi = cv2.GaussianBlur(bgi, (0, 0), 28).astype(np.float32) * 0.33
        fs = min(1460 / iw, 880 / ih); fw, fh = int(iw * fs), int(ih * fs)
        fg = cv2.resize(src, (fw, fh), interpolation=cv2.INTER_CUBIC if fs > 1 else cv2.INTER_AREA)
        b = 12; card = np.full((fh + 2 * b, fw + 2 * b, 3), (205, 222, 232), np.uint8); card[b:b + fh, b:b + fw] = fg
        _PR[key] = (bgi, card)
        if len(_PR) > 20: _PR.pop(next(iter(_PR)))
    return _PR[key]
def print_frame(g, t):
    bgi, card = print_layers(g['img'], g.get('crop')); e = ease((t - g['t0']) / max(0.5, g['t1'] - g['t0']))
    pz = g.get('pz', 0); z = 0.97 + pz + 0.07 * e; ch, cw = card.shape[:2]; dx = (e - 0.5) * 30 * (-1 if pz else 1)
    M = np.array([[z, 0, W / 2 - z * cw / 2 + dx], [0, z, H / 2 - z * ch / 2]], np.float32)
    fr = bgi.copy(); lay = cv2.warpAffine(card, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0))
    mask = cv2.warpAffine(np.ones((ch, cw), np.float32), M, (W, H))[..., None]
    sh = cv2.GaussianBlur(mask, (0, 0), 22)[..., None] * 0.6
    fr = fr * (1 - sh); fr = fr * (1 - mask) + lay.astype(np.float32) * mask
    return fr

# ---------------------------------------------------------------- look
_VIG = None
def grade(f, bw=False):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG = (1 - 0.32 * np.clip(r - 0.5, 0, 1) ** 1.4)[..., None].astype(np.float32)
    f = f / 255.0
    f = f * np.array([0.95, 0.99, 1.05], np.float32)          # BGR: warm
    f = 0.02 + f * 0.97
    f = np.clip((f - 0.5) * 1.06 + 0.5, 0, 1)
    return f * 255 * _VIG

# ---------------------------------------------------------------- overlays (cached RGBA layers)
_LT = {}
def lower_third(g):
    key = (g.get('kick', ''), g.get('title', ''), g.get('sub', ''), g.get('credit', ''))
    if key in _LT: return _LT[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if any(key[:3]):
        gr = np.zeros((H, W, 4), np.uint8); ramp = np.clip((np.arange(H) - H * 0.6) / (H * 0.4), 0, 1) ** 1.6
        gr[..., 3] = (ramp[:, None] * 140).astype(np.uint8); im = Image.alpha_composite(im, Image.fromarray(gr, 'RGBA')); d = ImageDraw.Draw(im)
        x, y = 115, H - 100; top = y
        for txt, f, col in [(key[2], F_S, (234, 223, 203, 255)), (key[1], F_T, (255, 255, 255, 255)), (key[0], F_K, GOLD + (255,))]:
            if not txt: continue
            if f is F_K:
                top -= 30; cx = x
                for ch in txt.upper(): d.text((cx, top), ch, font=f, fill=col); cx += d.textlength(ch, font=f) + 7
            else:
                top -= 58 if f is F_T else 32; d.text((x, top), txt, font=f, fill=col)
        d.rectangle([x - 22, top + 4, x - 19, y - 4], fill=GOLD + (255,))
    if key[3]:
        tw = d.textlength(key[3], font=F_C); d.text((W - 40 - tw, H - 40), key[3], font=F_C, fill=(235, 228, 215, 190))
    a = np.array(im).astype(np.float32); out = (a[..., 2::-1].copy(), a[..., 3:4] / 255)
    _LT[key] = out; return out

_BG = {}
def big_layer(text, sub):
    key = (text, sub)
    if key in _BG: return _BG[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fb = F_BIG; tw = d.textlength(text, font=fb)
    if tw > W - 200:
        fb = ImageFont.truetype(os.path.join(FONTS, 'InterDisplay-Black.otf'), int(190 * (W - 200) / tw)); tw = d.textlength(text, font=fb)
    d.text(((W - tw) / 2, H / 2 - 150 + (190 - fb.size) * 0.6), text, font=fb, fill=(255, 255, 255, 255))
    if sub:
        cx = W / 2 - (sum(d.textlength(ch, font=F_BIGS) + 9 for ch in sub.upper()) - 9) / 2
        for ch in sub.upper(): d.text((cx, H / 2 + 70), ch, font=F_BIGS, fill=GOLD + (255,)); cx += d.textlength(ch, font=F_BIGS) + 9
    a = np.array(im).astype(np.float32); sh = cv2.GaussianBlur(a[..., 3], (0, 0), 18)[..., None] / 255 * 0.9
    out = (a[..., 2::-1].copy(), a[..., 3:4] / 255, sh); _BG[key] = out; return out

_QT = {}
F_Q = ImageFont.truetype(os.path.join(FONTS, 'Cinzel.ttf'), 64)
def quote_layer(text):
    if text in _QT: return _QT[text]
    import textwrap
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines = textwrap.wrap(text, 34); y = H / 2 - len(lines) * 44
    for ln in lines:
        tw = d.textlength(ln, font=F_Q); d.text(((W - tw) / 2, y), ln, font=F_Q, fill=(250, 240, 220, 255)); y += 88
    d.rectangle([W / 2 - 60, y + 20, W / 2 + 60, y + 23], fill=GOLD + (255,))
    a = np.array(im).astype(np.float32); sh = cv2.GaussianBlur(a[..., 3], (0, 0), 16)[..., None] / 255 * 0.9
    out = (a[..., 2::-1].copy(), a[..., 3:4] / 255, sh); _QT[text] = out; return out

_CK = {}
def clock_layer(text, sub):
    key = (text, sub)
    if key in _CK: return _CK[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = 70, 56
    tw = max(d.textlength(text, font=F_CLK), d.textlength(sub, font=F_CLKS) if sub else 0)
    d.rounded_rectangle([x - 18, y - 12, x + tw + 22, y + (66 if sub else 44)], 10, fill=(12, 10, 8, 165))
    d.ellipse([x - 4, y + 13, x + 8, y + 25], fill=(230, 60, 40, 255));
    d.text((x + 18, y), text, font=F_CLK, fill=(255, 255, 255, 255))
    if sub: d.text((x + 18, y + 40), sub, font=F_CLKS, fill=GOLD + (255,))
    a = np.array(im).astype(np.float32); out = (a[..., 2::-1].copy(), a[..., 3:4] / 255); _CK[key] = out; return out

_CARD = {}
def card_layer(ci):
    if ci in _CARD: return _CARD[ci]
    c = TL['chapters'][ci]; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = 115, H // 2 - 70; cx = x
    for ch in f'CHAPTER {NUMW[ci]}': d.text((cx, y), ch, font=F_K, fill=GOLD + (255,)); cx += d.textlength(ch, font=F_K) + 12
    cx = x
    for ch in c['title']: d.text((cx, y + 36), ch, font=F_CIN, fill=(255, 255, 255, 255)); cx += d.textlength(ch, font=F_CIN) + 3
    d.rectangle([x, y + 150, cx, y + 153], fill=GOLD + (255,))
    a = np.array(im).astype(np.float32); sh = cv2.GaussianBlur(a[..., 3], (0, 0), 16) * 0.85
    out = (a[..., 2::-1].copy(), a[..., 3:4] / 255, sh[..., None] / 255, cx - x); _CARD[ci] = out; return out

def comp(f, layer, k=1.0):
    rgb, al = layer[0], layer[1] * k
    return f * (1 - al) + rgb * al

def clock_at(t):
    cur = None
    for c in CLOCK:
        if t >= c['t']: cur = c
    return cur

# ---------------------------------------------------------------- frame
SEG = None
POPS = []
def _pops_init():
    """Big words are scheduled on their own timeline (min hold, stacking, spacing), not per shot."""
    global POPS
    bl = [(g['t0'], g['t1']) for g in SEG if (g.get('gfx') or g.get('quote')) and not g.get('big')]
    for ci, c in enumerate(TL['chapters']):
        if ci and c['title'].upper() != 'CLOSE': bl.append((c['t0'] - TL['cgap'] - 0.3, c['t0'] + 2.0))
    POPS, log = MX.schedule_pops(SEG, sorted(bl))
    return log
def frame(t):
    global SEG
    if SEG is None: SEG = segments(); _pops_init()
    i = next((k for k, g in enumerate(SEG) if g['t0'] <= t < g['t1']), len(SEG) - 1)
    g = SEG[i]; f = shot_frame(g, t)
    if i + 1 < len(SEG) and t > SEG[i + 1]['t0'] - XF and 'clip' not in SEG[i + 1] and (not MOMENTO or SEG[i + 1].get('xf')):   # dissolve only where asked (Momento: hard cuts)
        k = ease((t - (SEG[i + 1]['t0'] - XF)) / XF); f = f * (1 - k) + shot_frame(SEG[i + 1], t) * k
    is_map = 'clip' in g and g['clip'].startswith('build/maps/')
    if MOMENTO:
        f = MX.grade(f, t, 0.6 if is_map else 1.0) if not g.get('gfx') else MX.grade(f, t, 0.3)
        al_ = MX.ann_layer(g, t)
        if al_ is not None: f = MX.comp(f, al_)
        st = next((s_ for s_ in POPS if s_['t0'] <= t < s_['t1']), None)
        if st is not None:
            lay = MX.stack_layer(st, t)
            if lay is not None:
                rgb, al, k = lay; f = f * (1 - 0.22 * k); f = f * (1 - al * k) + rgb * al * k
    else:
        f = grade(f) if not is_map else f
        if g.get('big'):
            k = ease((t - g['t0']) / 0.5) * (1 - ease((t - (g['t1'] - 0.35)) / 0.35))
            rgb, al, sh = big_layer(g['big'], g.get('bigsub', ''))
            f = f * (1 - 0.5 * k); f = f * (1 - sh * k); f = f * (1 - al * k) + rgb * al * k
    if g.get('quote'):
        k = ease((t - g['t0']) / 0.4) * (1 - ease((t - (g['t1'] - 0.3)) / 0.3))
        rgb, al, sh = quote_layer(g['quote'])
        f = f * (1 - 0.55 * k); f = f * (1 - sh * k); f = f * (1 - al * k) + rgb * al * k
    tin = min(1.0, (t - g['t0']) / 0.45)
    tout = 1 - ease((t - (g['t1'] - 0.45)) / 0.4)
    chk = 0.0
    for ci, c in enumerate(TL['chapters']):
        if ci and c['title'].upper() != 'CLOSE' and c['t0'] - TL['cgap'] - 0.3 <= t < c['t0'] + 2.0: chk = 1.0
    if any(g.get(k) for k in ('kick', 'title', 'sub', 'credit')):
        kk = ease(tin) * tout * (1 - chk)
        f = MX.comp(f, MX.lower_third(g, ease(tin)), kk) if MOMENTO else comp(f, lower_third(g), kk)
    for ci, c in enumerate(TL['chapters']):
        if ci == 0 or c['title'].upper() == 'CLOSE': continue
        a0 = c['t0'] - TL['cgap']
        if a0 <= t < c['t0'] + 1.8:
            k = ease((t - a0) / 0.5) * (1 - ease((t - c['t0'] - 1.3) / 0.5))
            if MOMENTO:
                f = f * (1 - 0.5 * k); f = MX.comp(f, MX.chapter_layer(ci, c['title']), k)
                lk = max(0.0, 1 - abs(t - a0 - 0.25) / 0.6); f = f + MX.light_leak(0.55 * lk)
            else:
                rgb, al, sh, uw = card_layer(ci)
                f = f * (1 - 0.45 * k) ; f = f * (1 - sh * k); f = f * (1 - al * k) + rgb * al * k
    ck = clock_at(t)
    if ck and not (ck.get('hide')):
        k = ease((t - ck['t']) / 0.4)
        f = comp(f, clock_layer(ck['text'], ck.get('sub', '')), 0.95 * k)
    if t < 0.6: f = f * ease(t / 0.6)
    if t > TL['total'] - 2.5: f = f * (1 - ease((t - (TL['total'] - 2.5)) / 2.0))
    return np.clip(f, 0, 255).astype(np.uint8)

def render_part(a, b, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'faster', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in range(a, b): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'check':
        seq = segments(); short = [(round(g['t0'], 1), round(g['t1'] - g['t0'], 2)) for g in seq if g['t1'] - g['t0'] < 1.0]
        longs = [(round(g['t0'], 1), round(g['t1'] - g['t0'], 1), g.get('img', g.get('clip'))) for g in seq if g['t1'] - g['t0'] > 7.0]
        miss = sorted({g.get('img') or g.get('clip') for g in seq if not os.path.exists(os.path.join(ROOT, g.get('img') or g.get('clip')))})
        cov = sorted(set(range(len(SENTS))) - {g['s'] for g in seq})
        print(f'{len(seq)} shots, mean {np.mean([g["t1"]-g["t0"] for g in seq]):.2f}s; sentences without own shot: {len(cov)}')
        print('missing files:', miss); print('short (<1s):', short[:20]); print('long (>7s):', longs[:40])
    elif cmd == 'sheet':
        out = sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 6
        ts = np.arange(1.0, TL['total'], step); tiles = []
        for t in ts:
            fr = cv2.resize(frame(t), (384, 216)); cv2.putText(fr, f'{int(t//60)}:{t%60:04.1f}', (6, 22), 0, 0.6, (0, 255, 255), 2); tiles.append(fr)
        while len(tiles) % 5: tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[k:k + 5]) for k in range(0, len(tiles), 5)]
        for n in range(0, len(rows), 8):
            cv2.imwrite(out.replace('.jpg', f'_{n//8:02d}.jpg'), np.vstack(rows[n:n + 8]), [cv2.IMWRITE_JPEG_QUALITY, 80])
        print('sheets', (len(rows) + 7) // 8)
    elif cmd == 'render':
        from multiprocessing import Pool
        wk = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 4
        N = int(round(TL['total'] * FPS)); parts = 16; bounds = [round(N * k / parts) for k in range(parts + 1)]
        os.makedirs(os.path.join(ROOT, 'build', 'parts'), exist_ok=True)
        jobs = [(bounds[k], bounds[k + 1], os.path.join(ROOT, 'build', 'parts', f'p{k:02d}.mp4')) for k in range(parts)]
        with Pool(wk, maxtasksperchild=1) as pool: pool.starmap(render_part, jobs)   # fresh process per part: clip readers and caches can't pile up
        def _frames(pth):
            try: return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', pth], capture_output=True, text=True).stdout.strip() or 0)
            except Exception: return 0
        for a, b, pth in jobs:                    # a worker killed for memory leaves a short part: redo it on its own
            if _frames(pth) != b - a:
                print('re-rendering short part', pth, _frames(pth), '/', b - a, flush=True); render_part(a, b, pth)
            assert _frames(pth) == b - a, pth
        lst = os.path.join(ROOT, 'build', 'parts', 'list.txt'); open(lst, 'w').write(''.join(f"file '{j[2]}'\n" for j in jobs))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(ROOT, 'build', 'film_video.mp4')], check=True)
        print('video', N, 'frames')
