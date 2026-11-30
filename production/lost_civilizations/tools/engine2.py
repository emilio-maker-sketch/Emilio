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

W, H, FPS = E.W, E.H, E.FPS
PIC = ('still', 'vid', 'photo', 'detail', 'footage')
GFX = ('map', 'diagram', 'timeline')
F_CAP, F_SER, F_ITA = (os.path.join(E.FONTS, f) for f in (E.CAP, E.SER, E.ITA))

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

def is_ai(x): return x['kind'] in ('still', 'vid') or (x.get('lt') and 'AI' in x['lt'][1])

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
            x['tr'] = ['match', 1.6]                 # then and now: reconstruction <-> the place today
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
        else: bg = next((y for y in reversed(shots) if y['start'] < c['start'] and y['kind'] in ('still', 'photo', 'vid')), None)
        if bg: c['bg'] = {'id': bg['id'], 'grade': bg['grade'], 'desc': bg.get('desc', '')}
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

class Shot2:
    def __init__(self, it, prev=None):
        self.it = it; k = it['kind']; self.seed = zlib.crc32(it['id'].encode()); self.plate = self.atm = self.lt = None
        self.gfx = self.clip = self.title = self.stat = None; self.align = None
        if k in ('still', 'vid', 'photo', 'detail', 'stat') and not it.get('clip'):
            z = np.load(os.path.join(E.PREP, it['id'].replace('#', '_') + '.npz'))
            d = it.get('desc', '').lower(); ext = bool(re.search(EXTERIOR, d))
            self.plate = C.Plate(z['img'], z['depth'].astype(np.float32), z['target'], it['grade'], d, self.seed, sky_ok=ext)
            self.atm = C.Atmos(self.plate, it['grade'], d, k, self.seed)
            if it['tr'][0] == 'match' and prev is not None and prev.get('kind') in PIC and prev.get('kind') != 'footage':
                pa = C.camera2(prev['move'], 1.0, prev['dur'], _target(prev['id']), zlib.crc32(prev['id'].encode()))
                sa = screen_xy(pa, *_target(prev['id']))
                cb = C.camera2(it['move'], 0.0, it['dur'], self.plate.tgt, self.seed, flat=self.plate.flat)
                sb = screen_xy(cb, *self.plate.tgt); s = (W / E.SW) * cb['z']
                self.align = ((sb[0] - sa[0]) / s, (sb[1] - sa[1]) / s, it['tr'][1] + 1.2)
        if k == 'stat': self.stat = C.StatOverlay(it['desc'].split('::')[0].strip(), (it['desc'].split('::') + [''])[1].strip(), (F_CAP, F_ITA))
        if it.get('clip'):
            self.clip = self._decode(it['clip'], it.get('clip_in', 0.0), it['dur'] + 1.5)
            self.speed = min(1.0, len(self.clip) / max(1, (it['dur'] + it['tr'][1]) * FPS))   # an AI clip shorter than its shot is slowed, frames blended
        if k in ('map', 'diagram'): self.gfx = E.prime_layers(E.load_gfx(it.get('gfx') or it['sid']))
        if k == 'timeline': self.gfx = E.prime_layers(E.timeline_spec(it['desc']))
        if k == 'card': self.cards = E.text_card(it['desc'], it['id'])
        if it.get('lt'): self.lt = C.LowerThird(*it['lt'], (F_CAP, F_ITA))

    def _decode(self, path, t0, dur):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.2f}', '-t', f'{dur:.2f}', '-i', path, '-vf',
                              f'fps={FPS},scale={int(W*1.08)}:{int(H*1.08)}:force_original_aspect_ratio=increase,crop={int(W*1.08)}:{int(H*1.08)}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(-1, int(H * 1.08), int(W * 1.08), 3)

    def frame(self, lt, t_abs):
        it = self.it; k = it['kind']; ts = t_abs - it['start']
        if self.plate is not None:
            mv = it['move'] if k != 'stat' else 'dolly_in'
            cam = C.camera2(mv, lt, it['dur'], self.plate.tgt, self.seed, flat=self.plate.flat, align=self.align, pois=self.plate.pois,
                            shake=0.6 if (it.get('tone') == 'tension' and mv == 'explore') else 0.0)
            fr = self.plate.render(cam, sky_t=ts / 10.0, blur=cam.get('blur', 0))
            fr = self.atm.apply(fr, self.plate, cam, ts, lt)
            if self.stat is not None: fr = self.stat.draw(fr, lt, counted(self.stat.text, lt))
        elif self.clip is not None:                 # real footage: its own motion, plus a slow push
            q = min(ts * FPS * self.speed, len(self.clip) - 1.001); i = int(q); f = q - i
            c = self.clip[i] if f < 0.02 else (self.clip[i].astype(np.float32) * (1 - f) + self.clip[i + 1].astype(np.float32) * f).astype(np.uint8)
            ch_, cw_ = c.shape[:2]; z = 1.0 + 0.06 * lt
            w_, h_ = int(cw_ / z), int(ch_ / z); x0, y0 = (cw_ - w_) // 2, (ch_ - h_) // 2
            fr = cv2.resize(c[y0:y0 + h_, x0:x0 + w_], (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        elif self.gfx is not None: fr = E.gfx_frame(self.gfx, lt).astype(np.float32)
        elif k == 'card':
            fr = np.zeros((H, W, 3), np.float32) + 8
            for i, L in enumerate(self.cards): fr = E.over(fr, L, E.ease((lt - 0.08 - 0.12 * i) / 0.12))
        else: fr = np.zeros((H, W, 3), np.float32)
        if self.lt is not None: fr = self.lt.draw(fr, ts - 0.9)
        return fr

class Title2:
    """Chapter opener / film title over the chapter's first picture (or the picture before the title), moving."""
    def __init__(self, it):
        self.it = it; bg = it.get('bg'); self.plate = None
        if bg:
            z = np.load(os.path.join(E.PREP, bg['id'].replace('#', '_') + '.npz'))
            self.plate = C.Plate(z['img'], z['depth'].astype(np.float32), z['target'], bg['grade'], bg['desc'], 7, sky_ok=bool(re.search(EXTERIOR, bg['desc'].lower())))
            self.atm = C.Atmos(self.plate, bg['grade'], bg['desc'], 'photo', 7)
        if it['type'] == 'title': self.tt = C.TitleText(E.TITLE[1].upper(), E.TITLE[0], (F_CAP, F_SER), big=True)
        else: self.tt = C.TitleText('   '.join(it['line1'].split()), E.nice_title(it['line2']), (F_CAP, F_SER))
    def frame(self, t_abs):
        it = self.it; ts = t_abs - it['start']; p = ts / it['dur']
        if self.plate is not None:
            cam = C.camera2('dolly_in', p, it['dur'], self.plate.tgt, 7, flat=self.plate.flat)
            fr = self.plate.render(cam, sky_t=ts / 10, blur=3.5 * (1 - C.sstep((p - 0.55) / 0.45)))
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
    for a, b in zip(shots, shots[1:]): a['end'] = max(a['end'], b['start'] + b['tr'][1])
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
    ovs = {x['id']: x for x in items if x['type'] == 'overlay'}; stat_ov = {}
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
        for o in ovs.values():
            host = next((x for x in shots if x['start'] <= o['start'] + 0.01 < x['start'] + x['dur']), None)
            o_in = max(o['start'], host['start'] + host['tr'][1] + 0.2) if host else o['start']   # appear once the picture has arrived
            if o_in <= t < o['start'] + o['dur']:
                so = stat_ov.setdefault(o['id'], C.StatOverlay(o['desc'].split('::')[0].strip(), (o['desc'].split('::') + [''])[1].strip(), (F_CAP, F_ITA)))
                pp = (t - o_in) / max(1.0, o['start'] + o['dur'] - o_in); fade = C.sstep((o['start'] + o['dur'] - t) / 0.6)
                side = 'right' if (host and host.get('lt') and t - host['start'] < 7.4) else 'left'   # keep clear of the lower third
                acc = acc * (1 - fade) + so.draw(acc.copy(), pp, counted(so.text, pp), side) * fade
        gfx_on = any(x['type'] == 'shot' and x['kind'] in GFX and x['start'] <= t for x in act[-1:])
        lb = 0.0 if gfx_on else lb_at(t, shots)
        fin = C.finish2(acc, t, lb)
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
    with ProcessPoolExecutor(max_workers=4) as ex:
        for r in ex.map(render_segment, tasks): print('segment', os.path.basename(r), flush=True)
    for ch, parts in joins.items():
        lst = os.path.join(E.PARTS, ch + '.segs.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(E.PARTS, ch + '.mp4')], check=True)
        for p in parts: os.remove(p)
        print('rendered', ch, flush=True)

# ------------------------------------------------------------------ sound design (stereo)
import cues as _cues
BEDS2 = [('waves.wav', r'\b(sea|harbour|coast|ships?|bay|shore)\b', 0.22), ('wind.wav', r'\b(field|plough|ruins?|site|desert|plain|hill|mound|valley|gorge|today|enclosure|pyramids?|stelae|walls?)\b', 0.16),
         ('fire.wav', r'\b(burning|fire|flames)\b', 0.30), ('rumble.wav', r'\b(burning|fire|eruption|destroy\w*)\b', 0.22),
         ('crowd.wav', r'\b(courtyard|merchants|market|crowd|traders|workers)\b', 0.13), ('room.wav', r'\b(archive|scribes|museum|tablet|statuette|case|seal|portrait|relief|mask|vase)\b', 0.10),
         ('scratch.wav', r'\b(scribes|stylus)\b', 0.20)]

def sound_design():
    """build/music2.json: music cues by chapter (changing at paragraph starts), beds that follow the pictures, hits that follow the cuts,
    risers and a low hit into short reveal lines with the music pulled back, a signature sting on each chapter opener."""
    data = E.load(os.path.join(E.B, 'timeline.json')); items = data['items']; D = data['duration']
    shots = [x for x in items if x['type'] == 'shot']; voices = [x for x in items if x['type'] == 'voice']
    chs = sorted({x['chapter'] for x in items if 'chapter' in x})
    cues = []
    for c in chs:
        its = [x for x in items if x.get('chapter') == c and 'dur' in x]; a = min(x['start'] for x in its); b = max(x['start'] + x['dur'] for x in its)
        tr = _cues.TRACKS.get(c, ['Long Note One']); starts = [v['start'] for v in voices if v['chapter'] == c]
        bounds = [a] + [min(starts, key=lambda s: abs(s - (a + (b - a) * i / len(tr)))) - 1.0 for i in range(1, len(tr))] + [b]
        for i, t in enumerate(tr):
            cues.append({'file': t + '.mp3', 'start': round(bounds[i] - (2.5 if i else 0), 2), 'end': round(bounds[i + 1] + 2.5, 2), 'gain': 0.8, 'fade_in': 3, 'fade_out': 4})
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
    for o in [y for y in items if y['type'] == 'overlay']: hits.append((o['start'] + 0.15, 'tick.wav', 0.30, -0.4))
    hits.sort(); kept, last = [], -9
    for t, f, g, pan in hits:
        f = f if f.endswith('.wav') else f + '.wav'
        if t - last >= 1.5 or f == 'tick.wav': kept.append({'file': f, 'start': round(t, 2), 'gain': g, 'pan': pan, 'hit': True}); last = t if f != 'tick.wav' else last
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
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '2', os.path.join(E.B, 'audio', 'mix.wav')], check=True)
    print('audio done (stereo)', f'{D/60:.1f} min')
