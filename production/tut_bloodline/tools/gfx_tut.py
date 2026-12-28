"""Graphics for the Tutankhamun film -> build/gfx/<name>.png (1920x1080).

Family tree states (built up wedding by wedding), the inbreeding "red line" scale, the two-keys gene diagram,
the Abydos king list with the missing kings. All names and numbers follow research.md (T2, T15-T19, T23).
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'gfx'); os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(ROOT, '..', 'tollense', 'world', 'fonts')
def F(name, s): return ImageFont.truetype(os.path.join(FONTS, name), s)
CIN, CINs = F('Cinzel.ttf', 38), F('Cinzel.ttf', 30)
INT, INTs, INTb = F('Inter-SemiBold.otf', 24), F('Inter-SemiBold.otf', 20), F('InterDisplay-ExtraBold.otf', 64)
BLACK = F('InterDisplay-Black.otf', 120)
W, H = 1920, 1080
GOLD, RED, CREAM, DIM = (232, 184, 76), (226, 64, 46), (240, 230, 210), (150, 135, 110)

_BGC = None
def bg():
    global _BGC
    if _BGC is None:
        random.seed(3); im = Image.new('RGB', (W, H)); px = im.load()
        for y in range(H):
            for x in range(0, W, 2):
                r = math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
                k = max(0.0, 1 - 0.55 * r ** 1.6); n = random.randint(-5, 5)
                c = (int(34 * k) + n + 8, int(27 * k) + n + 6, int(19 * k) + n + 4)
                px[x, y] = c; px[min(x + 1, W - 1), y] = c
        _BGC = im.filter(ImageFilter.GaussianBlur(1.2))
    return _BGC.copy()

def spaced(d, xy, txt, font, fill, sp=6, anchor='l'):
    w = sum(d.textlength(ch, font=font) + sp for ch in txt) - sp
    x, y = xy
    if anchor == 'm': x -= w / 2
    for ch in txt: d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + sp
    return w

# ------------------------------------------------------------------ family tree
NODES = {
 # Ahmose group
 'AH': ('AHMOSE I', 'king', 700, 330), 'AN': ('AHMOSE-NEFERTARI', 'his sister', 1220, 330), 'A1': ('AMENHOTEP I', 'their son', 960, 650),
 # Thutmose group
 'Q': ('QUEEN AHMOSE', 'chief wife', 560, 230), 'T1': ('THUTMOSE I', 'king', 960, 230), 'MU': ('MUTNOFRET', 'lesser wife', 1360, 230),
 'HAT': ('HATSHEPSUT', 'daughter', 660, 520), 'T2': ('THUTMOSE II', 'son', 1260, 520), 'IS': ('ISET', 'minor wife', 1640, 520),
 'NFR': ('NEFERURE', 'a daughter', 860, 820), 'T3': ('THUTMOSE III', 'a son', 1450, 820),
 # Amarna group
 'YU': ('YUYA', 'courtier', 1080, 120), 'TH': ('THUYA', 'his wife', 1420, 120), 'A3': ('AMENHOTEP III', 'king', 700, 300), 'TI': ('TIYE', 'Great Royal Wife', 1250, 300),
 'NT': ('NEFERTITI', 'Great Royal Wife', 330, 520), 'K55': ('KV55 MAN', 'probably Akhenaten', 760, 520), 'YL': ('YOUNGER LADY', 'name unknown', 1250, 520),
 'ANK': ('ANKHESENAMUN', 'daughter', 520, 740), 'TUT': ('TUTANKHAMUN', 'son', 1000, 740), 'DT': ('TWO DAUGHTERS', 'stillborn', 760, 950),
}
# edges: ('m', a, b, kind) marriage; ('c', (a, b) or a, child) descent
TREES = {
 'ahmose': dict(nodes=['AH', 'AN', 'A1'], m=[('AH', 'AN', 'sib')], c=[(('AH', 'AN'), 'A1')], box=('AMENHOTEP I', 25), cap='BROTHER + SISTER'),
 'thut_a': dict(nodes=['Q', 'T1', 'MU', 'HAT', 'T2'], m=[('Q', 'T1', ''), ('T1', 'MU', '')], c=[(('Q', 'T1'), 'HAT'), (('T1', 'MU'), 'T2')]),
 'thut_b': dict(nodes=['Q', 'T1', 'MU', 'HAT', 'T2'], m=[('Q', 'T1', ''), ('T1', 'MU', ''), ('HAT', 'T2', 'half')], c=[(('Q', 'T1'), 'HAT'), (('T1', 'MU'), 'T2')], cap='HALF-BROTHER + HALF-SISTER'),
 'thut_c': dict(nodes=['Q', 'T1', 'MU', 'HAT', 'T2', 'IS', 'NFR', 'T3'], m=[('Q', 'T1', ''), ('T1', 'MU', ''), ('HAT', 'T2', 'half'), ('T2', 'IS', '')],
                c=[(('Q', 'T1'), 'HAT'), (('T1', 'MU'), 'T2'), (('HAT', 'T2'), 'NFR'), (('T2', 'IS'), 'T3')], hi=['T3'], cap='SAME KING, TWO WIVES'),
 'am3': dict(nodes=['YU', 'TH', 'A3', 'TI'], m=[('YU', 'TH', ''), ('A3', 'TI', '')], c=[(('YU', 'TH'), 'TI')], cap='A QUEEN FROM OUTSIDE THE ROYAL FAMILY', box=('THEIR CHILDREN', 0)),
 'am3_kids': dict(nodes=['YU', 'TH', 'A3', 'TI', 'K55', 'YL'], m=[('YU', 'TH', ''), ('A3', 'TI', '')], c=[(('YU', 'TH'), 'TI'), (('A3', 'TI'), 'K55'), (('A3', 'TI'), 'YL')]),
 'tut': dict(nodes=['YU', 'TH', 'A3', 'TI', 'K55', 'YL', 'TUT'], m=[('YU', 'TH', ''), ('A3', 'TI', ''), ('K55', 'YL', 'sib')],
             c=[(('YU', 'TH'), 'TI'), (('A3', 'TI'), 'K55'), (('A3', 'TI'), 'YL'), (('K55', 'YL'), 'TUT')], hi=['TUT'], box=('TUTANKHAMUN', 25), cap='BROTHER + SISTER (DNA, 2010)'),
 'tut_ank': dict(nodes=['YU', 'TH', 'A3', 'TI', 'NT', 'K55', 'YL', 'TUT', 'ANK'], m=[('YU', 'TH', ''), ('A3', 'TI', ''), ('K55', 'YL', 'sib'), ('NT', 'K55', ''), ('ANK', 'TUT', 'half')],
                 c=[(('YU', 'TH'), 'TI'), (('A3', 'TI'), 'K55'), (('A3', 'TI'), 'YL'), (('K55', 'YL'), 'TUT'), (('NT', 'K55'), 'ANK')], hi=['TUT', 'ANK'], cap='HALF-BROTHER + HALF-SISTER'),
 'tut_dt': dict(nodes=['YU', 'TH', 'A3', 'TI', 'NT', 'K55', 'YL', 'TUT', 'ANK', 'DT'], m=[('YU', 'TH', ''), ('A3', 'TI', ''), ('K55', 'YL', 'sib'), ('NT', 'K55', ''), ('ANK', 'TUT', 'half')],
                c=[(('YU', 'TH'), 'TI'), (('A3', 'TI'), 'K55'), (('A3', 'TI'), 'YL'), (('K55', 'YL'), 'TUT'), (('NT', 'K55'), 'ANK'), (('ANK', 'TUT'), 'DT')], hi=['DT'],
                cap='MOTHER UNCERTAIN (POSSIBLY ANKHESENAMUN)'),
}
TREES['tut_full'] = dict(TREES['tut_dt'], hi=[], cap='')

def node_box(d, key, hi=False, ghost=False):
    name, sub, x, y = NODES[key]
    tw = max(d.textlength(name, font=CIN), d.textlength(sub, font=INTs)) + 56
    col = RED if hi else GOLD
    fill = (22, 17, 12) if not ghost else (22, 17, 12)
    d.rounded_rectangle([x - tw / 2, y - 44, x + tw / 2, y + 44], 10, fill=fill, outline=col if not ghost else DIM, width=3 if hi else 2)
    d.text((x, y - 14), name, font=CIN, fill=CREAM if not ghost else DIM, anchor='mm')
    d.text((x, y + 22), sub, font=INTs, fill=(GOLD if not hi else (255, 150, 130)) if not ghost else DIM, anchor='mm')
    return tw

def tree(name):
    T = TREES[name]; im = bg(); d = ImageDraw.Draw(im)
    pos = {k: NODES[k][2:] for k in T['nodes']}
    # marriages
    mids = {}
    for a, b, kind in T.get('m', []):
        (xa, ya), (xb, yb) = pos[a], pos[b]
        col = RED if kind in ('sib', 'half') else GOLD
        y = (ya + yb) / 2
        d.line([(xa, y - 5), (xb, y - 5)], fill=col, width=4); d.line([(xa, y + 5), (xb, y + 5)], fill=col, width=4)
        mx = (xa + xb) / 2; mids[(a, b)] = (mx, y)
        if kind == 'sib': lab = 'BROTHER + SISTER'
        elif kind == 'half': lab = 'HALF-SIBLINGS'
        else: lab = ''
        if lab:
            w = sum(d.textlength(ch, font=INTs) + 4 for ch in lab)
            d.rounded_rectangle([mx - w / 2 - 12, y - 64, mx + w / 2 + 8, y - 30], 8, fill=(60, 16, 12))
            spaced(d, (mx, y - 60), lab, INTs, (255, 205, 190), 4, 'm')
    for par, ch in T.get('c', []):
        mx, my = mids.get(par, pos[par] if isinstance(par, str) else (0, 0))
        cx, cy = pos[ch]
        ym = (my + cy - 44) / 2 + 10
        d.line([(mx, my + 6), (mx, ym)], fill=GOLD, width=3); d.line([(mx, ym), (cx, ym)], fill=GOLD, width=3); d.line([(cx, ym), (cx, cy - 46)], fill=GOLD, width=3)
    for k in T['nodes']: node_box(d, k, hi=k in T.get('hi', []))
    if T.get('box'):
        who, v = T['box']; col = RED if v >= 25 else GOLD
        x0, y0 = 1460 if name != 'ahmose' else 1430, 760 if name not in ('am3', 'ahmose') else 600
        d.rounded_rectangle([x0, y0, x0 + 400, y0 + 190], 14, fill=(16, 12, 9), outline=col, width=4)
        spaced(d, (x0 + 26, y0 + 22), 'INBREEDING', INTs, GOLD, 5)
        d.text((x0 + 26, y0 + 52), f'{v}%' if v else 'NEAR 0%', font=INTb, fill=col)
        d.text((x0 + 26, y0 + 140), who.title() if who != 'TUTANKHAMUN' else 'Tutankhamun', font=INTs, fill=CREAM)
    if T.get('cap'):
        spaced(d, (W / 2, H - 70), T['cap'], INT, GOLD, 7, 'm')
    im.save(os.path.join(OUT, f'tree_{name}.png'))

# ------------------------------------------------------------------ red-line scale
SCALE = [('MOST PEOPLE', 0.0, 'close to 0%'), ('FIRST COUSINS', 6.25, 'about 6%'), ('UNCLE + NIECE', 12.5, '12.5%'), ('BROTHER + SISTER', 25.0, '25%')]
def scale(n, red=False, extra=None):
    im = bg(); d = ImageDraw.Draw(im)
    x0, x1, y = 220, 1700, 640
    def X(v): return x0 + (x1 - x0) * v / 30.0
    spaced(d, (W / 2, 150), 'THE INBREEDING COEFFICIENT', INT, GOLD, 8, 'm')
    d.text((W / 2, 210), 'the chance that both copies of a gene come from the same ancestor', font=INTs, fill=CREAM, anchor='mm')
    d.line([(x0, y), (x1, y)], fill=(200, 180, 140), width=4)
    for v in range(0, 31, 5):
        d.line([(X(v), y - 12), (X(v), y + 12)], fill=(200, 180, 140), width=3); d.text((X(v), y + 40), f'{v}%', font=INTs, fill=DIM, anchor='mm')
    for i, (lab, v, txt) in enumerate(SCALE[:n]):
        col = RED if v >= 25 else GOLD; x = X(v); top = y - 120 - (i % 2) * 120
        d.line([(x, top + 40), (x, y - 14)], fill=col, width=3); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col)
        d.text((x, top - 6), lab, font=INT, fill=CREAM, anchor='mm'); d.text((x, top + 24), txt, font=INTs, fill=col, anchor='mm')
    if red:
        x = X(25); d.line([(x, 280), (x, 900)], fill=RED, width=6)
        spaced(d, (x, 920), 'THE RED LINE', INT, RED, 7, 'm')
    if extra:
        for lab, v, txt in extra:
            x = X(v); d.ellipse([x - 14, y - 14, x + 14, y + 14], outline=CREAM, width=4)
            d.text((x + 40, y + 120), lab, font=INT, fill=CREAM, anchor='lm'); d.text((x + 40, y + 154), txt, font=INTs, fill=GOLD, anchor='lm')
            d.line([(x, y + 14), (x + 30, y + 120)], fill=CREAM, width=2)
    return im

# ------------------------------------------------------------------ two keys (gene copies)
def keys(state):
    im = bg(); d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 160), 'EVERY GENE COMES IN TWO COPIES', INT, GOLD, 8, 'm')
    for i, (lab, x) in enumerate([('FROM YOUR MOTHER', 620), ('FROM YOUR FATHER', 1300)]):
        broken = (state >= 2 and i == 0) or state >= 3
        col = RED if broken else GOLD
        # a simple key: ring + shaft + teeth
        d.ellipse([x - 150, 400, x - 30, 520], outline=col, width=12)
        d.line([(x - 30, 460), (x + 170, 460)], fill=col, width=16)
        d.line([(x + 120, 460), (x + 120, 510)], fill=col, width=14); d.line([(x + 160, 460), (x + 160, 500)], fill=col, width=14)
        if broken:
            d.line([(x + 40, 420), (x + 80, 500)], fill=(14, 10, 8), width=18)
            d.text((x + 10, 600), 'BROKEN', font=INT, fill=RED, anchor='mm')
        else:
            d.text((x + 10, 600), 'WORKS', font=INT, fill=GOLD, anchor='mm')
        d.text((x + 10, 330), lab, font=INT, fill=CREAM, anchor='mm')
    msg = {1: '', 2: 'one broken copy: the other one does the job', 3: 'the same broken copy from the same ancestor: no backup'}[state]
    if msg: d.text((W / 2, 820), msg, font=INT, fill=CREAM if state == 2 else (255, 170, 150), anchor='mm')
    return im

# ------------------------------------------------------------------ Abydos king list
KINGS = ['AMENHOTEP II', 'THUTMOSE IV', 'AMENHOTEP III', 'AKHENATEN', 'SMENKHKARE', 'TUTANKHAMUN', 'AY', 'HOREMHEB', 'RAMESSES I', 'SETI I']
GONE = {'AKHENATEN', 'SMENKHKARE', 'TUTANKHAMUN', 'AY'}
def kinglist(state):
    im = bg(); d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 140), 'THE ABYDOS KING LIST', INT, GOLD, 8, 'm')
    d.text((W / 2, 200), 'temple of Seti I · the last names on the list', font=INTs, fill=CREAM, anchor='mm')
    shown = [k for k in KINGS if state == 0 or k not in GONE] if state < 2 else KINGS
    xs = 110; gap = 20; bw = (W - 2 * xs - gap * (len(KINGS) - 1)) / len(KINGS)
    for i, k in enumerate(KINGS):
        x = xs + i * (bw + gap); gone = k in GONE
        if state == 1 and gone: continue
        if state == 2 and gone:
            d.rounded_rectangle([x, 380, x + bw, 760], bw / 2, outline=(90, 70, 55), width=3)
            d.text((x + bw / 2, 570), k.replace(' ', '\n'), font=F('Inter-SemiBold.otf', 19), fill=(120, 95, 75), anchor='mm', align='center')
            d.line([(x + 6, 760), (x + bw - 6, 380)], fill=RED, width=5)
            continue
        d.rounded_rectangle([x, 380, x + bw, 760], bw / 2, outline=GOLD, width=4, fill=(30, 23, 16))
        d.text((x + bw / 2, 570), k.replace(' ', '\n'), font=F('Inter-SemiBold.otf', 19), fill=CREAM, anchor='mm', align='center')
    if state == 1:
        d.text((W / 2, 870), 'after Amenhotep III comes Horemheb', font=INT, fill=GOLD, anchor='mm')
    if state == 2:
        d.text((W / 2, 870), 'four rulers left out', font=INT, fill=(255, 170, 150), anchor='mm')
    return im

# ------------------------------------------------------------------ cousin loops (Gabolde)
def cousins():
    im = bg(); d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 140), 'COUSINS MARRYING COUSINS, GENERATION AFTER GENERATION', INT, GOLD, 6, 'm')
    for g in range(3):
        y = 330 + g * 230
        for j, x in enumerate([560, 1360]):
            d.rounded_rectangle([x - 140, y - 40, x + 140, y + 40], 10, outline=GOLD, width=2, fill=(22, 17, 12))
            d.text((x, y), 'cousin', font=CINs, fill=CREAM, anchor='mm')
        d.line([(700, y - 5), (1220, y - 5)], fill=GOLD, width=4); d.line([(700, y + 5), (1220, y + 5)], fill=GOLD, width=4)
        if g < 2: d.line([(960, y + 6), (960, y + 120)], fill=GOLD, width=3); d.line([(560, y + 120), (1360, y + 120)], fill=GOLD, width=3); d.line([(560, y + 120), (560, y + 190)], fill=GOLD, width=3); d.line([(1360, y + 120), (1360, y + 190)], fill=GOLD, width=3)
    d.text((W / 2, 1010), 'can leave DNA that looks almost like a brother and a sister  (M. Gabolde)', font=INTs, fill=(255, 170, 150), anchor='mm')
    return im

if __name__ == '__main__':
    for t in TREES: tree(t)
    for n in range(1, 5): scale(n).save(os.path.join(OUT, f'scale_{n}.png'))
    scale(4, red=True).save(os.path.join(OUT, 'scale_red.png'))
    scale(4, red=True, extra=[('CHARLES II OF SPAIN', 25.4, '25.4%')]).save(os.path.join(OUT, 'scale_charles.png'))
    for s in (1, 2, 3): keys(s).save(os.path.join(OUT, f'keys_{s}.png'))
    for s in (0, 1, 2): kinglist(s).save(os.path.join(OUT, f'kings_{s}.png'))
    cousins().save(os.path.join(OUT, 'cousins.png'))
    print(sorted(os.listdir(OUT)))
