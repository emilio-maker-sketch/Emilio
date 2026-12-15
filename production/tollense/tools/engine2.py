"""Engine v2 for edit.py: direction pass, shot renderer and parallel renderer (film.json "engine": 2).

The narration, its timing and the cut points from edit.py's plan are kept exactly. This pass only decides how each
picture is filmed and joined:
  direct()  sequences: establishing -> subject -> detail per paragraph, moves chosen by role and tone, linked
            transitions, statistics merged onto the live picture, chapter openers and title over moving pictures,
            wide-screen bars on AI reconstructions, real footage where available.
  video()   renders each chapter in ~25 s segments on all cores, then joins them.
"""
import os, re, json, math, zlib, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
import edit as E
import cine as C
import docstyle as D
import docgfx as DG

W, H, FPS = E.W, E.H, E.FPS
PIC = ('still', 'vid', 'photo', 'detail', 'footage')
GFX = ('map', 'diagram', 'timeline')
F_CAP, F_SER, F_ITA = (os.path.join(E.FONTS, f) for f in (E.CAP, E.SER, E.ITA))
FILM = json.load(open(os.path.join(E.ROOT, 'film.json')))
STYLE = FILM.get('style', 'cinema')            # 'doc' = the clean explainer house style of production/REFERENCE_ANALYSIS.md
FMAPS = json.load(open(os.path.join(E.ROOT, 'flatmaps.json'))) if os.path.exists(os.path.join(E.ROOT, 'flatmaps.json')) else {}
DOCGFX = json.load(open(os.path.join(E.ROOT, 'docgfx.json'))) if os.path.exists(os.path.join(E.ROOT, 'docgfx.json')) else {}
STAT_FONTS = (D.F_BLACK, D.F_MED) if STYLE == 'doc' else (F_CAP, F_ITA)

TONES = {'tension': r'\b(destroy\w*|burn\w*|enemy|war|collapse|fire|attack\w*|sack\w*|kill\w*|never rebuilt|disaster|fled|invad\w*)\b',
         'discovery': r'\b(found|struck|discover\w*|uncover\w*|cracked|decipher\w*|dug|excavat\w*|realis\w*|announc\w*|turned out|identified|read)\b',
         'wonder': r'\b(rich|wealth\w*|largest|great|palace|harbour|empire|thousands|capital|temples?)\b',
         'mystery': r'\b(forgotten|nobody|no one|lost|vanish\w*|cannot be read|unknown|question|why|myth|legend)\b'}
def tone_of(text):
    sc = {k: len(re.findall(v, text, re.I)) for k, v in TONES.items()}
    k = max(sc, key=lambda k: (sc[k], ['explain', 'mystery', 'wonder', 'discovery', 'tension'].index(k)))
    return k if sc[k] else 'explain'

EXTERIOR = r'ruin|city|field|desert|harbour|coast|valley|gorge|hill|mound|pyramid|wall|site|plain|gate|enclosure|stelae|caldera|palace|town|bay|island|forest'
FLAT = r'tablet|inscription|document|manuscript|page|codex|drawing|seal\b|relief|painting|portrait|stele|vase painting|fresco|plan\b|map of'

def places():
    p = os.path.join(E.ROOT, 'places.json'); return json.load(open(p)) if os.path.exists(p) else {}
def place_of(text, G):
    t = text.lower()
    for g, names in G.items():
        if any(re.search(r'(?<![a-z])' + re.escape(n.lower()) + r'(?![a-z])', t) for n in names): return g
    return None

def is_ai(x): return bool(x['kind'] in ('still', 'vid') or (x.get('lt') and 'AI' in x['lt'][1]))

def direct(data):
    items = sorted(data['items'], key=lambda x: x['start']); G = places()
    narr = {os.path.basename(f)[:-5]: E.load(f) for f in __import__('glob').glob(os.path.join(E.B, 'narration', '*.json'))}
    shots_meta = {s['id']: s for s in E.load(os.path.join(E.ROOT, 'shots.json'))}
    tone = {}
    for ch, n in narr.items():
        for pi, p in enumerate(n['paras']): tone[(ch, pi)] = tone_of(' '.join(s['text'] for s in p['sentences']))
    shots = [x for x in items if x['type'] == 'shot']
    for x in shots:
        if str(x.get('src', '')).endswith(('.webm', '.mp4')): x['kind'] = 'footage'; x['clip'] = x['src']
        elif x['kind'] in ('still', 'vid') and x.get('src'):   # a generated moving clip made from this reconstruction plays instead of the still
            mv = os.path.join(E.B, 'motion', os.path.splitext(os.path.basename(x['src']))[0] + '.mp4')
            if os.path.exists(mv): x['clip'] = mv
        if x.get('lt') and re.search(r'\bAI\b', x['lt'][1]): x.pop('lt')   # house rule: never an "AI" label on screen
        x['tone'] = tone.get((x['chapter'], x['para']), 'explain'); x['anchored'] = bool(shots_meta.get(x['sid'], {}).get('at'))
    # 1. statistics over the live picture: merge a statistic into the neighbouring shot that shows the same picture
    drop = set(); overlays = []
    for i, x in enumerate(shots):
        if x['kind'] != 'stat': continue
        nb = [y for y in (shots[i + 1] if i + 1 < len(shots) else None, shots[i - 1] if i else None)
              if y is not None and y['id'] not in drop and y['chapter'] == x['chapter'] and y['para'] == x['para'] and y['kind'] in PIC and y.get('src') == x.get('src')]
        if not nb: continue
        y = nb[0]
        if y['start'] > x['start']: y['dur'] += y['start'] - x['start']; y['start'] = x['start']; y['tr'] = x['tr']
        else: y['dur'] = max(y['dur'], x['start'] + x['dur'] - y['start'])
        drop.add(x['id']); overlays.append({'type': 'overlay', 'kind': 'stat', 'id': x['id'], 'chapter': x['chapter'], 'start': x['start'], 'dur': x['dur'], 'desc': x['desc']})
    shots = [x for x in shots if x['id'] not in drop]
    # 2. camera: by role in the paragraph and by tone
    alt = {'dolly_in': 'arc', 'arc': 'track', 'track': 'dolly_in', 'crane': 'dolly_in', 'reveal': 'dolly_in', 'dolly_out': 'track',
           'handheld': 'arc', 'rack': 'dolly_in', 'scan': 'rack', 'explore': 'explore'}
    prev_mv = None; last_in_ch = {}
    for x in shots:
        if x['kind'] in PIC or x['kind'] == 'stat': last_in_ch[x['chapter']] = x['id']
    for i, x in enumerate(shots):
        if x['kind'] not in PIC and x['kind'] != 'stat': prev_mv = None; continue
        d = x.get('desc', '').lower(); t = x['tone']
        first = not any(y['chapter'] == x['chapter'] and y['para'] == x['para'] and y['kind'] in PIC for y in shots[:i])
        if x['kind'] == 'footage' or x.get('clip'): mv = 'footage'
        elif x['dur'] > 11.5: mv = 'explore'
        elif re.search(FLAT, d): mv = 'scan' if (x['dur'] > 7.5 and re.search(r'tablet|inscription|drawing|codex|relief|seal', d)) else 'rack'
        elif t == 'tension': mv = 'handheld'
        elif first and x['size'] in ('EWS', 'WS'): mv = 'crane' if t in ('wonder', 'mystery') else 'track'
        elif t == 'discovery' and x['size'] in ('MS', 'CU'): mv = 'reveal'
        elif x['anchored']: mv = 'dolly_in'
        elif x['dur'] > 9: mv = 'arc'
        else: mv = ('dolly_in', 'track', 'arc')[zlib.crc32(x['id'].encode()) % 3]
        if last_in_ch.get(x['chapter']) == x['id'] and mv not in ('footage', 'scan', 'rack'): mv = 'dolly_out'
        if mv == prev_mv and mv != 'footage': mv = alt.get(mv, 'dolly_in')
        x['move'] = mv; prev_mv = mv
    # 3. transitions that link the shots
    prev = None
    for x in shots:
        t = x['tone']; ck = x['kind']; pk = prev['kind'] if prev else None
        if prev is None or prev['chapter'] != x['chapter']: x['tr'] = ['layered', 1.0]
        elif ck in GFX: x['tr'] = ['whip', 0.55]
        elif pk in ('map', 'diagram'): x['tr'] = ['mapzoom', 1.2]
        elif pk == 'timeline': x['tr'] = ['layered', 1.0]
        elif ck == 'card': x['tr'] = ['dip', 1.4]
        elif ck in PIC and pk in PIC and is_ai(x) != is_ai(prev) and place_of(x.get('desc', ''), G) and place_of(x.get('desc', ''), G) == place_of(prev.get('desc', ''), G):
            x['tr'] = ['thennow', 2.2]               # then and now: reconstruction <-> the place today, joined by a sweeping seam
        elif last_in_ch.get(x['chapter']) == x['id']: x['tr'] = ['layered', 1.4]
        elif prev['para'] != x['para']: x['tr'] = ['layered', 1.1]
        elif t == 'tension': x['tr'] = ['flash', 0.5] if re.search(r'burn|fire|destroy', x.get('desc', ''), re.I) else ['cut', 0.0]
        elif t == 'discovery' and x['anchored']: x['tr'] = ['depth', 1.0]
        else: x['tr'] = ['match', 0.8]
        x['lb'] = 1 if (x['kind'] in PIC and is_ai(x)) else 0
        prev = x
    # 4. chapter openers and the title over a moving picture
    out = [x for x in items if x['type'] != 'shot'] + shots + overlays
    for c in [x for x in out if x['type'] in ('card', 'title')]:
        if c['type'] == 'card':                     # a reconstruction from later in the chapter, so the opener is not the next shot again
            cands = [y for y in shots if y['chapter'] == c['chapter'] and y['kind'] in ('still', 'vid', 'photo')]
            bg = next((y for y in cands if y['kind'] in ('still', 'vid') and y['start'] > c['start'] + 30), None) or next((y for y in cands if y['start'] > c['start'] + 30), None) or (cands[0] if cands else None)
        else: bg = (next((y for y in shots if FILM.get('title_bg') and FILM['title_bg'] in str(y.get('src', ''))), None) or
                    next((y for y in reversed(shots) if y['start'] < c['start'] and y.get('clip') and y['chapter'] == c['chapter']), None)) or \
                   next((y for y in reversed(shots) if y['start'] < c['start'] and y['kind'] in ('still', 'photo', 'vid')), None)   # a moving picture under the title
        if bg: c['bg'] = {'id': bg['id'], 'grade': bg['grade'], 'desc': bg.get('desc', ''), 'clip': bg.get('clip'), 'clip_from': bg['start'], 'clip_dur': bg['dur'] + bg['tr'][1]}
        if bg and c['type'] == 'title' and FILM.get('title_bg') and FILM['title_bg'] in str(bg.get('src', '')): c['bg']['clip_from'] = c['start']   # a chosen title picture plays from its start
        tb = os.path.join(E.B, 'motion', str(FILM.get('title_bg')) + '.mp4')
        if c['type'] == 'title' and FILM.get('title_bg') and os.path.exists(tb) and not any(FILM['title_bg'] in str(y.get('src', '')) for y in shots):   # a clip made for the title alone
            c['bg'] = {'id': 'title', 'grade': 'dusk', 'desc': 'title background', 'clip': tb, 'clip_from': c['start'], 'clip_dur': c['dur']}
    if STYLE == 'doc':                          # the reference cuts hard on the rhythm of the voice; soft only into and out of graphics
        last_shot = None
        for x in shots:
            k = x['tr'][0]; pk = last_shot['kind'] if last_shot else None
            if last_shot is None or last_shot['chapter'] != x['chapter']: x['tr'] = ['dissolve', 0.8]
            elif x['kind'] in GFX or pk in GFX: x['tr'] = ['dissolve', 0.5]
            elif x['kind'] == 'card': x['tr'] = ['dissolve', 1.0]
            elif last_in_ch.get(x['chapter']) == x['id']: x['tr'] = ['dissolve', 0.9]
            else: x['tr'] = ['cut', 0.0]
            x['lb'] = 0
            if x['move'] == 'handheld': x['move'] = 'dolly_in'
            last_shot = x
        ov = os.path.join(E.ROOT, 'overlays.json')
        voices = [v for v in items if v['type'] == 'voice']
        for o in (json.load(open(ov)) if os.path.exists(ov) else []):
            n = narr.get(o['chapter']); vs = [v for v in voices if v['chapter'] == o['chapter']]
            if not n or o['para'] >= len(n['paras']) or o['para'] >= len(vs): continue
            ta = E.word_time(n['paras'][o['para']], o['at'])
            if ta is None: raise SystemExit(f"overlay anchor {o['at']!r} is not in the narration")
            out.append(dict(o, type='overlay', id=f"ov-{o['chapter'].split('_')[0]}-{o['para']}-{o['kind']}", start=round(vs[o['para']]['start'] + ta - 0.1, 3)))
        for x in shots:                          # graphics timed to the words: each "at" phrase -> seconds from the shot's start
            spec = DOCGFX.get(x.get('gfx') or x['sid'])
            if not spec: continue
            n = narr[x['chapter']]; vs = [v for v in voices if v['chapter'] == x['chapter']]; x['times'] = {}
            for ph in DG.all_phrases(spec):
                ta = E.word_time(n['paras'][x['para']], ph)
                if ta is None: raise SystemExit(f"{x['id']}: graphic anchor {ph!r} is not in paragraph {x['para']}")
                x['times'][ph] = round(vs[x['para']]['start'] + ta - x['start'], 3)
    data['items'] = sorted(out, key=lambda x: (x['start'], x['type'] != 'card'))
    data['engine'] = 2
    return data

def prep(chs):
    os.makedirs(E.PREP, exist_ok=True)
    items = [x for x in E.load(os.path.join(E.B, 'timeline.json'))['items'] if x['type'] == 'shot' and (not chs or x['chapter'] in chs)]
    for it in items:
        if it['kind'] in ('footage', 'map', 'diagram', 'timeline', 'card'): continue
        if it['kind'] in ('stat', 'quote'): E.prep_image(it['id'], it['src'], it.get('crop'), it.get('bg_grade', it['grade']), focus=it.get('focus'))
        else: E.prep_item(it)
        print('prep', it['id'], flush=True)

# ------------------------------------------------------------------ rendering
NUM = re.compile(r'\d[\d,]*(?!\d|[\d,]*\s*(?:BC|AD|years|days|metres|m\b))')
def counted(text, p):
    e = C.sstep(p / 0.45)
    qty = re.match(r'(about|at least|more than|up to)\b', text.strip(), re.I); rng = re.search(r'\d\s*(to|-|–)\s*\d', text)
    def cnt(m):
        g = m.group()
        if rng or re.fullmatch(r'1\d{3}|20\d\d', g) or ('BC' in text or 'AD' in text or 'century' in text): return g
        return f"{int(round(int(g.replace(',', '')) * e)):,}"
    return NUM.sub(cnt, text)

def _target(sid):
    try: return list(np.load(os.path.join(E.PREP, sid.replace('#', '_') + '.npz'))['target'])
    except Exception: return [0.5, 0.45]

def screen_xy(cam, fx, fy, k=0.5):
    s = (W / E.SW) * cam['z'] * (1 + cam['dolly'] * k)
    return W / 2 + (fx * E.SW - (cam['cx'] + cam['px'] * k)) * s, H / 2 + (fy * E.SH - (cam['cy'] + cam['py'] * k)) * s

def gfx_canvas(spec, p):
    """The map at progress p on its full canvas, before any camera; plus the screen-fixed layers (titles) to put on top."""
    out = spec['base'].astype(np.float32).copy()
    for L in spec['layers']:
        if L['t'] == 'img':
            a = E.ease((p - L['a'][0]) / max(1e-6, L['a'][1] - L['a'][0]))
            if a <= 0 or L.get('fix') or L.get('bb') is None: continue
            y0, y1, x0, x1 = L['bb']; sb = L['sub']; al = sb[..., 3:4] / 255 * a
            out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - al) + sb[..., :3] * al
    o8 = out.clip(0, 255).astype(np.uint8)
    for L in spec['layers']:
        if L['t'] == 'route':
            pr = E.ease((p - L['a'][0]) / max(1e-6, L['a'][1] - L['a'][0]))
            if pr > 0: E.draw_polyline(o8, L['pts'], L['col'], pr, int(L.get('w', 9) * E.SW / 3840 * 1.6), L.get('dash'))
        elif L['t'] == 'pulse' and L['a'][0] <= p:
            x, y = L['xy'][0] * E.SW, L['xy'][1] * E.SH; ph = ((p - L['a'][0]) * 3) % 1
            ov = o8.copy(); cv2.circle(ov, (int(x), int(y)), int(10 + 60 * ph), tuple(int(c) for c in L['col']), 5, cv2.LINE_AA)
            o8 = cv2.addWeighted(ov, 1 - ph, o8, ph, 0); cv2.circle(o8, (int(x), int(y)), 11, tuple(int(c) for c in L['col']), -1, cv2.LINE_AA)
    fixed = [(L['full'], E.ease((p - L['a'][0]) / max(1e-6, L['a'][1] - L['a'][0]))) for L in spec['layers'] if L['t'] == 'img' and L.get('fix')]
    return o8, [(f, a) for f, a in fixed if a > 0]

class Shot2:
    def __init__(self, it, prev=None):
        self.it = it; k = it['kind']; self.seed = zlib.crc32(it['id'].encode()); self.plate = self.atm = self.lt = None
        self.gfx = self.clip = self.title = self.stat = None; self.align = None
        if k in ('still', 'vid', 'photo', 'detail', 'stat') and not it.get('clip'):
            z = np.load(os.path.join(E.PREP, it['id'].replace('#', '_') + '.npz'))
            d = it.get('desc', '').lower(); ext = bool(re.search(EXTERIOR, d))
            self.fitted = bool(z['fitted']) if 'fitted' in z.files else False   # a tall picture shown whole over its own blurred copy
            self.plate = C.Plate(z['img'], z['depth'].astype(np.float32), z['target'], it['grade'], d, self.seed, sky_ok=ext)
            self.living = C.Living(self.plate.bg, self.plate.dn, d, it['grade'], self.plate.sky)
            self.atm = C.Atmos(self.plate, it['grade'], d, k, self.seed)
            if it['tr'][0] == 'match' and prev is not None and prev.get('kind') in PIC and prev.get('kind') != 'footage':
                pa = C.camera2(prev['move'], 1.0, prev['dur'], _target(prev['id']), zlib.crc32(prev['id'].encode()))
                sa = screen_xy(pa, *_target(prev['id']))
                cb = C.camera2(it['move'], 0.0, it['dur'], self.plate.tgt, self.seed, flat=self.plate.flat)
                sb = screen_xy(cb, *self.plate.tgt); s = (W / E.SW) * cb['z']
                self.align = ((sb[0] - sa[0]) / s, (sb[1] - sa[1]) / s, it['tr'][1] + 1.2)
        if k == 'stat': self.stat = C.StatOverlay(it['desc'].split('::')[0].strip(), (it['desc'].split('::') + [''])[1].strip(), STAT_FONTS)
        if it.get('clip'):
            self.clip = self._decode(it['clip'], it.get('clip_in', 0.0), it['dur'] + 1.5)
            self.speed = min(1.0, len(self.clip) / max(1, (it['dur'] + it['tr'][1]) * FPS))   # an AI clip shorter than its shot is slowed, frames blended
        self.flight = None; self.fmap = None
        gid = it.get('gfx') or it['sid']
        if STYLE == 'doc' and k in ('map', 'diagram') and gid in DOCGFX:
            os.makedirs(os.path.join(E.B, 'flatmaps'), exist_ok=True); self.fmap = DG.build(DOCGFX[gid], it.get('times', {}), os.path.join(E.B, 'flatmaps', gid + '.pro.jpg'))
        elif STYLE == 'doc' and k == 'map' and gid in FMAPS:
            os.makedirs(os.path.join(E.B, 'flatmaps'), exist_ok=True); self.fmap = D.FlatMap(FMAPS[gid], os.path.join(E.B, 'flatmaps', gid + '.png'))
        if k in ('map', 'diagram') and self.fmap is None:
            self.gfx = E.prime_layers(E.load_gfx(it.get('gfx') or it['sid']))
            if k == 'map':                           # a 3D flight over the map, toward the place it marks
                pts = C.find_marker(gfx_canvas(self.gfx, 1.0)[0].astype(np.uint8))
                if len(pts) == 1: self.flight = (pts[0], False)
                elif len(pts) > 1: self.flight = ((float(np.mean([q[0] for q in pts])), float(np.mean([q[1] for q in pts]))), True)
                else: self.flight = ((0.5, 0.5), True)
        if k == 'timeline': self.gfx = E.prime_layers(E.timeline_spec(it['desc']))
        if k == 'card': self.cards = E.text_card(it['desc'], it['id'])
        if it.get('lt'): self.lt = D.LowerThird2(*it['lt']) if STYLE == 'doc' else C.LowerThird(*it['lt'], (F_CAP, F_ITA))
        self.stamp = D.Stamp(*it['stamp']) if it.get('stamp') else None
        self.quote = D.QuoteCard(*it['quote']) if it.get('quote') else None

    def _decode(self, path, t0, dur):
        c = self.it.get('crop'); pre = (f'crop=iw*{c[2]-c[0]:.4f}:ih*{c[3]-c[1]:.4f}:iw*{c[0]:.4f}:ih*{c[1]:.4f},' if c else '')
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.2f}', '-t', f'{dur:.2f}', '-i', path, '-vf',
                              pre + f'fps={FPS},scale={int(W*1.08)}:{int(H*1.08)}:force_original_aspect_ratio=increase,crop={int(W*1.08)}:{int(H*1.08)}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(-1, int(H * 1.08), int(W * 1.08), 3)

    def frame(self, lt, t_abs):
        it = self.it; k = it['kind']; ts = t_abs - it['start']
        if self.plate is not None:
            mv = it['move'] if k != 'stat' else 'dolly_in'
            if getattr(self, 'fitted', False):   # a whole picture stays centred: a slow straight push, no sideways travel
                cam = C.camera2('dolly_in', lt, it['dur'], (0.5, 0.5), self.seed, flat=True)
            else: cam = C.camera2(mv, lt, it['dur'], self.plate.tgt, self.seed, flat=self.plate.flat, align=self.align, pois=self.plate.pois,
                            shake=0.9 if it.get('shake') else 0.6 if (it.get('tone') == 'tension' and mv == 'explore') else 0.0)
            fr = self.plate.render(cam, sky_t=ts / 10.0, blur=cam.get('blur', 0), living=self.living, t=ts)
            fr = self.atm.apply(fr, self.plate, cam, ts, lt)
            if self.stat is not None: fr = self.stat.draw(fr, lt, counted(self.stat.text, lt))
        elif self.clip is not None:                 # real footage: its own motion, plus a slow push
            q = min(ts * FPS * self.speed, len(self.clip) - 1.001); i = int(q); f = q - i
            c = self.clip[i] if f < 0.02 else (self.clip[i].astype(np.float32) * (1 - f) + self.clip[i + 1].astype(np.float32) * f).astype(np.uint8)
            ch_, cw_ = c.shape[:2]; e_ = C.sstep(0.15 + 0.85 * lt)                 # each clip gets its own gentle move on top of its motion
            mv = self.seed % 4; z = 1.0 + (0.07 * e_ if mv != 3 else 0.07 * (1 - e_))
            w_, h_ = int(cw_ / z), int(ch_ / z); sx = (cw_ - w_) // 2; sy = (ch_ - h_) // 2
            x0 = int(sx * (1 + (0.8 if mv == 1 else -0.8 if mv == 2 else 0) * (e_ - 0.5))); y0 = sy
            if it.get('shake') or it.get('move') == 'shake':          # the quake: a synthetic camera shake, only on the earthquake shots (Documentario)
                amp = 0.012 * cw_ * (0.6 + 0.4 * math.sin(ts * 1.7)); dx = int(amp * (math.sin(ts * 23.1) + 0.6 * math.sin(ts * 41.7 + 1)))
                dy = int(amp * 0.7 * (math.sin(ts * 19.3 + 2) + 0.5 * math.sin(ts * 37.9))); x0 = min(max(0, x0 + dx), cw_ - w_); y0 = min(max(0, y0 + dy), ch_ - h_)
            fr = cv2.resize(c[y0:y0 + h_, x0:x0 + w_], (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        elif self.fmap is not None: fr = self.fmap.frame(lt, it['dur'])
        elif self.gfx is not None:
            if k in ('map', 'diagram') and self.flight is not None:
                can, fixed = gfx_canvas(self.gfx, lt)
                fr = C.map_flight(can, lt, self.flight[0], self.flight[1])
                for L_, a_ in fixed: fr = E.over(fr, L_, a_)
            else: fr = E.gfx_frame(self.gfx, lt).astype(np.float32)
        elif k == 'card':
            fr = np.zeros((H, W, 3), np.float32) + 8
            for i, L in enumerate(self.cards): fr = E.over(fr, L, E.ease((lt - 0.08 - 0.12 * i) / 0.12))
        else: fr = np.zeros((H, W, 3), np.float32)
        if self.lt is not None: fr = self.lt.draw(fr, ts - 0.9)
        if self.stamp is not None: fr = self.stamp.draw(fr, ts - 0.3)
        if self.quote is not None: fr = self.quote.draw(fr, ts, it['dur'])
        return fr

class Title2:
    """Chapter opener / film title over the chapter's first picture (or the picture before the title), moving."""
    def __init__(self, it):
        self.it = it; bg = it.get('bg'); self.plate = None
        if bg and not bg.get('clip'):
            z = np.load(os.path.join(E.PREP, bg['id'].replace('#', '_') + '.npz'))
            self.plate = C.Plate(z['img'], z['depth'].astype(np.float32), z['target'], bg['grade'], bg['desc'], 7, sky_ok=bool(re.search(EXTERIOR, bg['desc'].lower())))
            self.atm = C.Atmos(self.plate, bg['grade'], bg['desc'], 'photo', 7)
            self.living = C.Living(self.plate.bg, self.plate.dn, bg['desc'], bg['grade'], self.plate.sky)
        self.clip = None
        if bg and bg.get('clip'):                    # continue the moving clip under the title, no jump back to a still
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', bg['clip'], '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
            self.clip = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
            self.speed = min(1.0, len(self.clip) / max(1, (bg['clip_dur'] + it['dur']) * FPS)); self.off = max(0.0, (it['start'] - bg['clip_from']) * FPS * self.speed)
            if it['type'] == 'title': self.speed = min(1.0, len(self.clip) / (it['dur'] * FPS)); self.off = 0.0   # the film title plays its clip from the start, never a frozen last frame   # an opener before its shot starts the clip from the beginning
        if it['type'] == 'title': self.tt = D.ChapterTitle(E.TITLE[1], E.TITLE[0], big=True) if STYLE == 'doc' else C.TitleText(E.TITLE[1].upper(), E.TITLE[0], (F_CAP, F_SER), big=True)
        elif STYLE == 'doc': self.tt = D.ChapterTitle(it['line1'], E.nice_title(it['line2']))
        else: self.tt = C.TitleText('   '.join(it['line1'].split()), E.nice_title(it['line2']), (F_CAP, F_SER))
    def frame(self, t_abs):
        it = self.it; ts = t_abs - it['start']; p = ts / it['dur']
        if self.clip is not None:
            q = min(max(0.0, self.off + ts * FPS * self.speed), len(self.clip) - 1.001); i = int(q); f = q - i
            fr = self.clip[i].astype(np.float32) * (1 - f) + self.clip[i + 1].astype(np.float32) * f
            if p < 0.6: fr = cv2.GaussianBlur(fr, (0, 0), 0.3 + 3.0 * (1 - C.sstep(p / 0.6)) * C.sstep(ts / 0.8))
            return self.tt.draw(fr, ts, it['dur'])
        if self.plate is not None:
            cam = C.camera2('dolly_in', p, it['dur'], self.plate.tgt, 7, flat=self.plate.flat)
            fr = self.plate.render(cam, sky_t=ts / 10, blur=3.5 * (1 - C.sstep((p - 0.55) / 0.45)), living=self.living, t=ts)
            fr = self.atm.apply(fr, self.plate, cam, ts, p)
        else: fr = np.zeros((H, W, 3), np.float32) + 8
        return self.tt.draw(fr, ts, it['dur'])

def lb_at(t, shots):
    cur = [x for x in shots if x['start'] <= t]
    if not cur: return 0.0
    c = cur[-1]; p = cur[-2] if len(cur) > 1 else None
    a = c.get('lb', 0); b = p.get('lb', 0) if p else a
    return b + (a - b) * C.sstep((t - c['start']) / 0.8)

def render_segment(task):
    ch, k0, k1, out = task[:4]; only = task[4] if len(task) > 4 else None
    data = E.load(os.path.join(E.B, 'timeline.json'))
    allsh = [x for x in data['items'] if x['type'] == 'shot']
    items = [x for x in data['items'] if x.get('chapter') == ch and x['type'] in ('shot', 'card', 'title', 'overlay')]
    t0 = min(x['start'] for x in items if x['type'] != 'overlay')
    for x in items: x['end'] = x['start'] + x['dur']
    shots = [x for x in items if x['type'] == 'shot']
    cards = [x for x in items if x['type'] in ('card', 'title')]
    for a, b in zip(shots, shots[1:]):
        gap = [c for c in cards if a['start'] < c['start'] <= b['start']]
        if gap: a['end'] = min(a['end'], gap[0]['start'] + 0.9)   # a title/card covers the gap: the shot before it must not show through as the title fades out
        else: a['end'] = max(a['end'], b['start'] + b['tr'][1])
    nxt = [x['start'] for x in data['items'] if x['type'] in ('shot', 'card') and x['start'] > t0 and x.get('chapter') != ch]
    t_end = min(nxt) if nxt else data['duration']
    if shots: shots[-1]['end'] = max(shots[-1]['end'], t_end)
    prev_of = {}
    for i, x in enumerate(allsh): prev_of[x['id']] = allsh[i - 1] if i else None
    cache = {}
    def get(it):
        key = it['id'] if it['type'] in ('shot', 'overlay') else it['type'] + it.get('line2', '')
        if key not in cache:
            cache[key] = Shot2(it, prev_of.get(it['id'])) if it['type'] == 'shot' else Title2(it) if it['type'] in ('card', 'title') else None
        return cache[key]
    p = None if only else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    ovs = {x['id']: x for x in items if x['type'] == 'overlay'}; stat_ov = {}; doc_ov = {}; WM = D.Watermark()
    for kf in (only if only else range(k0, k1)):
        t = t0 + kf / FPS
        act = sorted([x for x in items if x['type'] != 'overlay' and x['start'] <= t < x['end']], key=lambda x: x['start'])
        live = {x['id'] if x['type'] == 'shot' else x['type'] + x.get('line2', '') for x in act}
        for old in [k for k in cache if k not in live]: del cache[old]
        acc = None; last = None
        for it in act:
            if it['type'] == 'shot':
                sh = get(it); lt = min(1.0, (t - it['start']) / it['dur']); fr = sh.frame(lt, t)
                kind, L = it['tr']
                if acc is None or kind == 'cut' or L <= 0: acc = fr
                else:
                    pp = (t - it['start']) / L
                    if pp < 1:
                        info = None
                        if kind == 'mapzoom' and last is not None and last.gfx is not None:
                            f = last.gfx.get('focus') or [0.5, 0.5]; info = (0.5 + (f[0] - 0.5) * 0.6, 0.5 + (f[1] - 0.5) * 0.6)
                        dep = sh.plate.dout if sh.plate is not None else None
                        acc = C.transition2(acc, fr, pp, kind if (kind != 'mapzoom' or info) else 'layered', sh.seed, dep, info)
                    else: acc = fr
                last = sh
            else:
                fr = get(it).frame(t); a = min(1.0, (t - it['start']) / 0.9, (it['start'] + it['dur'] - t) / 0.9)
                acc = fr if acc is None else acc * (1 - max(0, a)) + fr * max(0, a)
        if acc is None: acc = np.zeros((H, W, 3), np.float32)
        for o in [o_ for o_ in ovs.values() if o_.get('kind') == 'stat']:
            host = next((x for x in shots if x['start'] <= o['start'] + 0.01 < x['start'] + x['dur']), None)
            o_in = max(o['start'], host['start'] + host['tr'][1] + 0.2) if host else o['start']   # appear once the picture has arrived
            if o_in <= t < o['start'] + o['dur']:
                so = stat_ov.setdefault(o['id'], C.StatOverlay(o['desc'].split('::')[0].strip(), (o['desc'].split('::') + [''])[1].strip(), STAT_FONTS))
                pp = (t - o_in) / max(1.0, o['start'] + o['dur'] - o_in); fade = C.sstep((o['start'] + o['dur'] - t) / 0.6)
                side = 'right' if (host and host.get('lt') and t - host['start'] < 7.4) else 'left'   # keep clear of the lower third
                acc = acc * (1 - fade) + so.draw(acc.copy(), pp, counted(so.text, pp), side) * fade
        gfx_on = any(x['type'] == 'shot' and x['kind'] in GFX and x['start'] <= t for x in act[-1:])
        lb = 0.0 if gfx_on else lb_at(t, shots)
        if STYLE == 'doc':
            for o in ovs.values():                   # context cards and punchline titles
                if o.get('kind') in ('context', 'punch') and o['start'] <= t < o['start'] + o['dur']:
                    g = doc_ov.setdefault(o['id'], D.ContextCard(o['text'], o['source']) if o['kind'] == 'context' else D.PunchTitle(o['text']))
                    acc = g.draw(acc, t - o['start'], o['dur'])
            fin = D.finish_doc(acc, t).astype(np.float32); fin = WM.draw(fin).clip(0, 255).astype(np.uint8)
        else: fin = C.finish2(acc, t, lb)
        if p is None: cv2.imwrite(os.path.join(E.B, f'test2_{ch}_{t:.1f}.jpg'), cv2.cvtColor(fin, cv2.COLOR_RGB2BGR)); continue
        p.stdin.write(fin.tobytes())
    if p is None: return None
    p.stdin.close(); p.wait(); return out

def frames(ch, times):
    data = E.load(os.path.join(E.B, 'timeline.json'))
    t0 = min(x['start'] for x in data['items'] if x.get('chapter') == ch and x['type'] in ('shot', 'card', 'title'))
    render_segment((ch, 0, 0, None, [int(round((t - t0) * FPS)) for t in times]))

def video(chs):
    data = E.load(os.path.join(E.B, 'timeline.json'))
    order = sorted({x['chapter'] for x in data['items'] if 'chapter' in x})
    if chs: order = [c for c in order if c in chs]
    tasks, joins = [], {}
    for ch in order:
        its = [x for x in data['items'] if x.get('chapter') == ch and x['type'] in ('shot', 'card', 'title')]
        t0 = min(x['start'] for x in its)
        nxt = [x['start'] for x in data['items'] if x['type'] in ('shot', 'card') and x['start'] > t0 and x.get('chapter') != ch]
        n = int(round(((min(nxt) if nxt else data['duration']) - t0) * FPS)); seg = 25 * FPS
        parts = []
        for i, k0 in enumerate(range(0, n, seg)):
            out = os.path.join(E.PARTS, f'{ch}.seg{i:02d}.mp4'); parts.append(out); tasks.append((ch, k0, min(n, k0 + seg), out))
        joins[ch] = parts
    os.makedirs(E.PARTS, exist_ok=True)
    def done(t):   # resume: a segment already on disk with the right length is kept
        if not os.path.exists(t[3]): return False
        r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', t[3]], capture_output=True, text=True)
        return r.stdout.strip().isdigit() and int(r.stdout.strip()) == t[2] - t[1]
    todo = [t for t in tasks if not done(t)]; print('segments to render:', len(todo), 'of', len(tasks), flush=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("RENDER_WORKERS", "4"))) as ex:
        for r in ex.map(render_segment, todo): print('segment', os.path.basename(r), flush=True)
    for ch, parts in joins.items():
        lst = os.path.join(E.PARTS, ch + '.segs.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(E.PARTS, ch + '.mp4')], check=True)
        for p in parts: os.remove(p)
        print('rendered', ch, flush=True)

# ------------------------------------------------------------------ sound design (stereo)
import cues as _cues
MOODS = {'tension': ['Dark Times', 'Ossuary 2 - Turn', 'Anguish'], 'mystery': ['Lightless Dawn', 'Long Note Two', 'Long Note Four', 'Ossuary 1 - A Beginning'],
         'wonder': ['Echoes of Time v2', 'Eternal Hope', 'Dreams Become Real', 'Lost Frontier'], 'discovery': ['Unwritten Return', 'Long Note One', 'Bittersweet'],
         'explain': ['Long Note Three', 'Ossuary 6 - Air', 'Ossuary 5 - Rest']}
MOOD_OF = {'tension': 'tension', 'mystery': 'mystery', 'wonder': 'wonder', 'discovery': 'discovery', 'explain': 'explain'}
BEDS2 = [('waves.wav', r'\b(sea|harbour|coast|ships?|bay|shore)\b', 0.22), ('wind.wav', r'\b(field|plough|ruins?|site|desert|plain|hill|mound|valley|gorge|today|enclosure|pyramids?|stelae|walls?)\b', 0.16),
         ('fire.wav', r'\b(burning|fire|flames)\b', 0.30), ('rumble.wav', r'\b(burning|fire|eruption|destroy\w*)\b', 0.22),
         ('crowd.wav', r'\b(courtyard|merchants|market|crowd|traders|workers)\b', 0.13), ('room.wav', r'\b(archive|scribes|museum|tablet|statuette|case|seal|portrait|relief|mask|vase)\b', 0.10),
         ('scratch.wav', r'\b(scribes|stylus)\b', 0.20), ('dig.wav', r'\b(excavat\w*|digging|trench|labourers? digging|picks)\b', 0.22),
         ('hooves.wav', r'\b(caravan|donkeys?)\b', 0.24), ('wind.wav', r'\b(fennel|gorge|aerial|mound)\b', 0.14), ('night.wav', r'\b(lamplight|desk lamp)\b', 0.10)]

def sound_design():
    """build/music2.json: music cues by chapter (changing at paragraph starts), beds that follow the pictures, hits that follow the cuts,
    risers and a low hit into short reveal lines with the music pulled back, a signature sting on each chapter opener."""
    data = E.load(os.path.join(E.B, 'timeline.json')); items = data['items']; D = data['duration']
    shots = [x for x in items if x['type'] == 'shot']; voices = [x for x in items if x['type'] == 'voice']
    chs = sorted({x['chapter'] for x in items if 'chapter' in x})
    paras_of = {}
    for x in shots: paras_of.setdefault((x['chapter'], x['para']), []).append(x)
    used = {}
    cues = []
    for c in chs:
        its = [x for x in items if x.get('chapter') == c and 'dur' in x]; a = min(x['start'] for x in its); b = max(x['start'] + x['dur'] for x in its)
        # music follows the story: a new cue only where the mood of the narration changes, chosen from that mood's tracks
        runs = []
        for (cc, pi), xs in sorted(paras_of.items(), key=lambda kv: kv[1][0]['start']):
            if cc != c: continue
            mood = MOOD_OF.get(xs[0]['tone'], 'explain'); s0 = xs[0]['start']
            if runs and runs[-1][0] == mood: continue
            runs.append([mood, s0])
        if not runs: runs = [['explain', a]]
        runs[0][1] = a
        merged = []                                  # a mood that lasts under ~40 s stays inside the music already playing
        for i, (mood, s0) in enumerate(runs):
            e0 = runs[i + 1][1] if i + 1 < len(runs) else b
            if merged and (e0 - s0 < (25 if mood == 'tension' else 40) or merged[-1][0] == mood): continue
            merged.append([mood, s0])
        runs = merged
        for i, (mood, s0) in enumerate(runs):
            e0 = runs[i + 1][1] if i + 1 < len(runs) else b
            lib = MOODS[mood]; pick = lib[used.get(mood, 0) % len(lib)]; used[mood] = used.get(mood, 0) + 1
            cues.append({'file': pick + '.mp3', 'start': round(s0 - (2.0 if i else 0), 2), 'end': round(e0 + 2.0, 2), 'gain': 0.8, 'fade_in': 2.5 if i else 3, 'fade_out': 3})
    title = [x for x in items if x['type'] == 'title']
    if title: cues.append({'file': 'Despair and Triumph.mp3', 'start': title[0]['start'] - 1.5, 'end': title[0]['start'] + 15, 'gain': 0.95, 'fade_in': 1.0, 'fade_out': 5})
    beds, hits, ducks = [], [], []
    for x in shots:
        d = x.get('desc', '').lower(); s0, s1 = x['start'], x['start'] + x['dur']
        for f, rx, g in BEDS2:
            if x['kind'] not in GFX and re.search(rx, d): beds.append({'file': f, 'start': round(s0, 2), 'end': round(s1 + 1.0, 2), 'gain': g})
        k, L = x['tr']
        if k == 'whip': hits.append((s0 - 0.25, 'whoosh.wav', 0.45, 0.6 if zlib.crc32(x['id'].encode()) % 2 else -0.6))
        elif k == 'mapzoom': hits.append((s0 - 0.2, 'whoosh.wav', 0.35, 0.0)); hits.append((s0 + 0.6, 'sub', 0.25, 0.0))
        elif k == 'flash': hits.append((s0 + 0.1, 'impact.wav', 0.65, 0.0))
        elif k == 'cut' and x['tone'] == 'tension': hits.append((s0, 'thud.wav', 0.30, 0.0))
        elif k == 'depth': hits.append((s0 - 1.6, 'swell.wav', 0.16, 0.0))
        if x['kind'] in ('map', 'diagram'): hits.append((s0 + 0.3, 'paper.wav', 0.22, -0.3))
        if x['kind'] == 'timeline':
            n = len([e for e in x['desc'].split(';') if e.strip()])
            for i in range(n): hits.append((s0 + x['dur'] * (0.12 + 0.55 * i / max(1, n - 1)), 'tick.wav', 0.30, -0.6 + 1.2 * i / max(1, n - 1)))
    for p in [x for x in items if x['type'] == 'voice']:
        if p['chapter'] and any(s['tone'] == 'tension' for s in shots if s['chapter'] == p['chapter'] and abs(s['start'] - p['start']) < 4):
            pass
    # tension paragraphs: a low drone under them
    paras = {}
    for x in shots: paras.setdefault((x['chapter'], x['para']), []).append(x)
    for (c, pi), xs in paras.items():
        if xs[0]['tone'] == 'tension': beds.append({'file': 'drone.wav', 'start': round(xs[0]['start'], 2), 'end': round(xs[-1]['start'] + xs[-1]['dur'], 2), 'gain': 0.20})
    # reveal lines: a short sentence after a longer one, in a discovery / tension / mystery paragraph
    narr = {os.path.basename(f)[:-5]: E.load(f) for f in __import__('glob').glob(os.path.join(E.B, 'narration', '*.json'))}
    for v in voices:
        ch = v['chapter']; pi = next((x['para'] for x in shots if x['chapter'] == ch and x['start'] <= v['start'] + 0.01), None)
        n = narr.get(ch); 
        if n is None: continue
        para = next((p for p in n['paras'] if os.path.join(E.ROOT, p['wav']) == v['wav']), None)
        if para is None: continue
        tn = next((x['tone'] for x in shots if x['chapter'] == ch and x['start'] <= v['start'] + 1 < x['start'] + x['dur']), 'explain')
        for a, b in zip(para['sentences'], para['sentences'][1:]):
            if len(b['text'].split()) <= 5 and len(a['text'].split()) >= 6 and tn in ('discovery', 'tension', 'mystery'):
                s = v['start'] + b['start']; e = v['start'] + b['end']
                ducks.append((s - 0.7, e + 1.2, 0.25)); hits.append((s - 2.6, 'swell.wav', 0.22, 0.0)); hits.append((s, 'sub.wav', 0.55, 0.0))
    for x in [y for y in items if y['type'] == 'card']: hits.append((x['start'] - 1.8, 'sting.wav', 0.55, 0.0))
    if title: hits.append((title[0]['start'], 'boom.wav', 0.85, 0.0))
    for o in [y for y in items if y['type'] == 'overlay']:
        if o.get('kind') == 'punch': hits.append((o['start'] + 0.05, 'sub.wav', 0.55, 0.0)); hits.append((o['start'] - 1.4, 'swell.wav', 0.16, 0.0))
        else: hits.append((o['start'] + 0.15, 'tick.wav', 0.30, -0.4))
    for x in shots:                                   # graphics: every element that appears is heard (labels pop, routes whoosh, cities flare)
        spec = DOCGFX.get(x.get('gfx') or x['sid'])
        if not spec: continue
        tms = x.get('times', {}); s0 = x['start']; e0 = s0 + x['dur']
        def at(el, dflt): return s0 + DG.tm(el, tms, dflt)
        for L in spec.get('places', []):
            t_ = at(L, 0.3)
            if s0 <= t_ < e0: hits.append((t_, 'flare.wav' if L.get('style') == 'fire' else 'pop.wav', 0.5 if L.get('style') == 'fire' else 0.35, 0.0))
            if L.get('style') == 'fire' and s0 <= t_ < e0: hits.append((t_, 'thud.wav', 0.35, 0.0))
        for R in spec.get('routes', []):
            t_ = at(R, 0.5)
            if s0 <= t_ < e0: hits.append((t_, 'whoosh.wav', 0.22, 0.3))
        for it_ in spec.get('items', []):
            t_ = at(it_, 0.8)
            if s0 <= t_ < e0: hits.append((t_, 'pop.wav', 0.3, 0.0))
        if spec['type'] == 'alphabet':
            t0_ = at(spec.get('signs'), 0.6); st_ = spec.get('step', 0.11)
            for i in range(0, 30, 2):
                if s0 <= t0_ + i * st_ < e0 and st_ > 0: hits.append((t0_ + i * st_, 'tickl.wav', 0.30, -0.6 + 1.2 * i / 29))
            if spec.get('latin'): hits.append((at(spec['latin'], 0.2), 'sub.wav', 0.45, 0.0))
        if spec['type'] == 'timeline' and spec.get('span'): hits.append((at(spec['span'], 2.0), 'swell.wav', 0.25, 0.0))
        if spec['type'] == 'map': beds.append({'file': 'drone.wav', 'start': round(s0, 2), 'end': round(e0 + 0.6, 2), 'gain': 0.08})
    for x in shots:                                   # moving pictures get their own spot effects
        d = x.get('desc', '').lower()
        if re.search(r'slab|levering', d): hits.append((x['start'] + 0.3, 'stone.wav', 0.55, 0.0))
        if re.search(r'flames|burning', d): hits.append((x['start'], 'flare.wav', 0.45, 0.0))
    hits.sort(); kept, last = [], -9
    for t, f, g, pan in hits:
        f = f if f.endswith('.wav') else f + '.wav'
        if t - last >= 1.5 or f in ('tick.wav', 'pop.wav', 'tickl.wav', 'flare.wav', 'thud.wav', 'whoosh.wav', 'stone.wav'): kept.append({'file': f, 'start': round(t, 2), 'gain': g, 'pan': pan, 'hit': True}); last = t if f not in ('tick.wav', 'pop.wav', 'tickl.wav', 'flare.wav', 'thud.wav', 'whoosh.wav', 'stone.wav') else last
    json.dump({'credit': 'Music by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0', 'cues': cues, 'sfx': beds + kept, 'ducks': ducks},
              open(os.path.join(E.ROOT, 'music.json'), 'w'), indent=1)
    print(len(cues), 'music cues,', len(beds), 'beds,', len(kept), 'hits,', len(ducks), 'reveal lines')

def read_stereo(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    a, sr = sf.read(path, dtype='float32', always_2d=True)
    if a.shape[1] == 1: a = np.repeat(a, 2, 1)
    a = a[:, :2]
    if sr != E.SR: a = resample_poly(a, E.SR, sr, axis=0).astype(np.float32)
    return a

def audio():
    """Stereo mix: the narration in the centre, unchanged; music in stereo, pulled under the voice and for reveal lines;
    ambience decorrelated left/right so it opens up around the voice; effects panned."""
    import soundfile as sf
    SR = E.SR; data = E.load(os.path.join(E.B, 'timeline.json')); D = data['duration']; n = int(D * SR) + SR
    voice = np.zeros(n, np.float32); music = np.zeros((n, 2), np.float32); amb = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32)
    for it in data['items']:
        if it['type'] == 'voice': a = E.read_mono(it['wav']) * 0.9; i = int(it['start'] * SR); voice[i:i + len(a)] += a[:n - i]
    # narration clean-up (OpenMontage sound-design guide, AI-voice chain): rumble cut, less boxiness, more presence,
    # gentle 3:1 compression so the level stays steady. The words and their timing are untouched.
    vtmp = os.path.join(E.B, 'audio', 'voice_dry.wav'); os.makedirs(os.path.dirname(vtmp), exist_ok=True); sf.write(vtmp, voice, SR)
    vout = os.path.join(E.B, 'audio', 'voice_proc.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vtmp, '-af',
                    'highpass=f=80,equalizer=f=500:t=q:w=1.2:g=-2.5,equalizer=f=3000:t=q:w=1.0:g=2,equalizer=f=7000:t=q:w=1.5:g=-1.5,'
                    'acompressor=threshold=-24dB:ratio=3:attack=5:release=80:makeup=2', '-ar', str(SR), '-ac', '1', vout], check=True)
    vp, _ = sf.read(vout, dtype='float32'); voice = np.zeros(n, np.float32); voice[:min(n, len(vp))] = vp[:n]
    mp = E.load(os.path.join(E.ROOT, 'music.json'))
    for cue in mp['cues']:
        a = read_stereo(os.path.join(E.B, 'music', cue['file'])); s, e = int(max(0, cue['start']) * SR), int(min(cue['end'], D) * SR)
        if s >= n or e <= s: continue
        L = e - s; reps = int(L / len(a)) + 1
        seg = np.concatenate([a] * reps)[:L] * cue.get('gain', 1.0)
        fi, fo = min(int(cue.get('fade_in', 2) * SR), L // 2), min(int(cue.get('fade_out', 3) * SR), L // 2)
        seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[L - fo:] *= np.linspace(1, 0, fo)[:, None]; music[s:s + L] += seg
    for cue in mp.get('sfx', []):
        a = E.read_mono(os.path.join(E.B, 'sfx', cue['file'])); s = int(cue['start'] * SR)
        if s >= n or s < 0: continue
        if cue.get('end'):
            e = int(min(cue['end'], D) * SR); L = e - s
            if L <= 0: continue
            reps = int(L / len(a)) + 2; loop = np.tile(a, reps)
            l = loop[:L].copy(); r = loop[len(a) // 3: len(a) // 3 + L].copy()          # decorrelated left / right
            f = min(int(1.2 * SR), L // 2); env = np.ones(L, np.float32); env[:f] = np.linspace(0, 1, f); env[L - f:] = np.linspace(1, 0, f)
            g = cue.get('gain', 0.3); amb[s:e, 0] += l * env * g; amb[s:e, 1] += r * env * g
        else:
            pan = cue.get('pan', 0.0); th = (pan + 1) * math.pi / 4; gl, gr = math.cos(th) * 1.414, math.sin(th) * 1.414
            L = min(len(a), n - s); g = cue.get('gain', 0.3); fx[s:s + L, 0] += a[:L] * g * gl; fx[s:s + L, 1] += a[:L] * g * gr
    env = np.convolve(np.abs(voice), np.ones(int(0.3 * SR), np.float32) / int(0.3 * SR), mode='same')
    duck = 1 - 0.72 * np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
    for a_, b_, depth in mp.get('ducks', []):          # reveal lines: the music steps back
        i0, i1 = int(max(0, a_) * SR), int(min(D, b_) * SR); duck[i0:i1] = np.minimum(duck[i0:i1], depth)
    duck = np.convolve(duck, np.ones(SR // 2, np.float32) / (SR // 2), mode='same')
    mix = voice[:, None] + music * (duck * 0.55)[:, None] + amb * (0.6 + 0.4 * duck)[:, None] + fx * (0.75 + 0.25 * duck)[:, None]
    os.makedirs(os.path.join(E.B, 'audio'), exist_ok=True); raw = os.path.join(E.B, 'audio', 'raw.wav'); sf.write(raw, mix, SR)
    # loudness: measure first, then ONE fixed gain (linear mode), so the level never rides up and down under the voice
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', ln, '-ar', str(SR), '-ac', '2', os.path.join(E.B, 'audio', 'mix.wav')], check=True)
    print('audio done (stereo)', f'{D/60:.1f} min')

# ------------------------------------------------------------------ the visual plan, written before the render
MOVE_WORDS = {'dolly_in': 'dolly in toward the subject (2.5D, perspective)', 'dolly_out': 'dolly out, releasing the scene', 'track': 'lateral tracking shot with parallax',
              'crane': 'crane move, rising over the scene', 'reveal': 'close on the subject, pulling back to reveal its setting', 'arc': 'diagonal arc toward the subject',
              'handheld': 'handheld, nervous operator', 'rack': 'rack focus onto the object, slow push', 'scan': 'reading scan across the surface',
              'explore': 'continuous exploring path: wide, subject, details', 'footage': 'moving footage (its own motion) with a slow push', 'gfx': '3D map flight toward the place'}
TR_WORDS = {'layered': 'layered dissolve (both pictures keep moving)', 'match': 'subject-matched dissolve', 'depth': 'depth reveal (the distance resolves first)',
            'whip': 'whip pan', 'mapzoom': 'dive from the map marker into the place', 'thennow': 'then-and-now seam wipe', 'flash': 'flash cut', 'cut': 'hard cut',
            'dip': 'dip to black', 'dissolve': 'dissolve'}
def write_plan(chs):
    data = E.load(os.path.join(E.B, 'timeline.json')); caps = E.load(os.path.join(E.B, 'captions.json')); mp = E.load(os.path.join(E.ROOT, 'music.json'))
    rv = E.REVIEW
    def said(a, b): return ' '.join(c[2] for c in caps if c[1] > a + 0.2 and c[0] < b - 0.2)
    def ts(t): m, s_ = divmod(int(t), 60); return f'{m:02d}:{s_:02d}'
    rows = ['# Visual plan — shot by shot', '', 'Generated by the engine from the narration (the source of truth) before rendering. The narration is never changed.', '',
            '| Time | Narration while on screen | Subject | Shot | Asset | Camera | Living picture | Into this shot | Sound | Verification |', '|---|---|---|---|---|---|---|---|---|---|']
    for x in data['items']:
        if x.get('chapter') not in chs or x['type'] == 'voice': continue
        a, b = x['start'], x['start'] + x.get('dur', 0)
        snd = sorted({c['file'][:-4] for c in mp['sfx'] if (c.get('end') and c['start'] < b and c['end'] > a) or (not c.get('end') and a - 0.5 <= c['start'] < b)})
        mus = sorted({c['file'][:-4] for c in mp['cues'] if c['start'] < b and c['end'] > a})
        sound = ', '.join(snd) + ('; music: ' + ', '.join(mus) if mus else '')
        if x['type'] == 'shot':
            src = os.path.basename(x.get('src') or x.get('gfx') or x.get('clip') or '') or ('map ' + (x.get('gfx') or x['sid']) if x['kind'] in GFX else '')
            key = E.rkey(x['src']) if x.get('src') else ''
            ver = (rv.get(key, {}).get('status', '') + ' — ' + rv.get(key, {}).get('note', '')[:90]) if key in rv else ('map: Natural Earth, labels in text register' if x['kind'] in GFX else '')
            lab = (' · caption: ' + ' / '.join(x['lt'])) if x.get('lt') else ''
            liv = ''
            if x['kind'] in ('still', 'photo', 'vid') and not x.get('clip'):
                try:                                 # what the engine actually found in this picture
                    z = np.load(os.path.join(E.PREP, x['id'].replace('#', '_') + '.npz')); d = x.get('desc', '').lower()
                    P = C.Plate(z['img'], z['depth'].astype(np.float32), z['target'], x['grade'], d, 1, sky_ok=bool(re.search(EXTERIOR, d)))
                    L = C.Living(P.bg, P.dn, d, x['grade'], P.sky); A = C.Atmos(P, x['grade'], d, x['kind'], 1)
                    bits = [n for n, v in (('water ripples', L.water), ('flames', L.fire), ('rolling smoke', L.smoke), ('swaying vegetation', L.veg), ('drifting sky', P.sky)) if v is not None]
                    bits += [n for n, v in (('depth haze', A.haze > 0), ('light shafts', A.rays), ('embers', A.fire), ('dust in the air', A.dust)) if v]
                    if P.fg is not None: bits.append('foreground layer separated')
                    liv = ', '.join(bits)
                except FileNotFoundError: liv = ''
            if x.get('clip'): liv = 'real motion (clip)'
            rows.append(f"| {ts(a)}–{ts(b)} | {said(a, b)[:160].replace('|', '/')} | {x.get('desc', '')[:90].replace('|', '/')}{lab} | {x['kind']}, {x.get('size', '')}{', wide-screen (AI reconstruction)' if x.get('lb') else ''} | {src} | {MOVE_WORDS.get(x['move'], x['move'])} | {liv} | {TR_WORDS.get(x['tr'][0], x['tr'][0])} | {sound} | {ver} |")
        elif x['type'] in ('card', 'title'):
            rows.append(f"| {ts(a)}–{ts(b)} | (music) | {'Film title' if x['type'] == 'title' else 'Chapter opener: ' + x.get('line1', '') + ' ' + x.get('line2', '')} over {x.get('bg', {}).get('desc', 'black')[:60]} | title | {x.get('bg', {}).get('id', '')} | slow dolly, focus pull | | crossfade | sting / boom | text from film.json and the script |")
        elif x['type'] == 'overlay':
            rows.append(f"| {ts(a)}–{ts(b)} | {said(a, b)[:120]} | Statistic over the live picture: {x['desc']} | overlay | | | | appears after the picture arrives | tick | text register |")
    out = os.path.join(E.ROOT, 'VISUAL_PLAN.md'); open(out, 'w').write('\n'.join(rows) + '\n'); print('wrote', out, len(rows) - 6, 'rows')
