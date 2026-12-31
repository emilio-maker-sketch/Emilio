"""Sentence-by-sentence visual plan for the tomb-robbery film -> shots.json for film.py.

Each entry: sentence index -> list of items. An item is a string id or a (id, {extra}) tuple.
  aNN      reconstruction clip build/clips/aNN.mp4 (4 s; slowed to at most 0.75x if its share is longer)
  p:name   real photo build/photos/name.jpg (credit from build/photos/credits.json)
  g:name   graphic build/gfx/name.png (gfx: slow push, no grade)
  m:name   map clip build/maps/name.mp4
Captions in extra: big/bigsub (scheduled by momento_fx.schedule_pops), title/sub/kick (lower third), quote.
Every caption shot must last >= 3 s; the builder checks it.
"""
import os, json, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, 'build', 'timeline.json')))
SENTS = [s for c in TL['chapters'] for p in c['paras'] for s in p['s']]
CHAP = [ci for ci, c in enumerate(TL['chapters']) for p in c['paras'] for s in p['s']]
def Q(t): return {'quote': t}
def B(t, sub=''): return {'big': t, 'bigsub': sub}
def L(title, sub='', kick=''): return {'title': title, 'sub': sub, 'kick': kick}
REAL = 'Real photograph'
P = {
 # ---- cold open
 0: ['a01', 'a02'], 1: ['a03'], 2: [], 3: [], 4: [], 5: [('a04', L('Amenpanefer', 'quarryman of the temple of Amun'))],
 6: ['t_tunnel', 'b01'], 7: ['a05'], 8: ['a06'], 9: [], 10: ['a07'], 11: ['a08'],
 12: ['a09', 'a10'], 13: [], 14: [('p:abbott', L('Papyrus Abbott', 'British Museum, EA 10221', REAL))],
 15: [('b02', B('1935', 'found inside a statue in Brussels')), 'b03'],
 16: [('g:title', {})], 17: [('g:mayors', {})], 18: ['a12'], 19: ['a13'], 20: ['a14'], 21: ['a15', 'a86'],
 # ---- city of the dead
 22: [('m:thebes', {})], 23: [], 24: [], 25: [],
 26: [('p:deirbahari', L('The Theban mountain', 'west bank, modern Luxor', 'Today')), 'a17', 'a18'], 27: [], 28: ['b08'], 29: ['a19'],
 30: [('S:a20', {**L('The Medjay', 'police of the necropolis'), 'a': [0.2, 0.25, 0.8, 0.85], 'b': [0.3, 0.3, 0.75, 0.75]})], 31: ['a27'],
 32: [('p:deirmedina', L('Deir el-Medina', 'the village of the tomb builders', 'Today'))], 33: ['a21'], 34: [],
 35: [('p:medinethabu', L('Medinet Habu', 'temple of Ramesses III, west bank', 'Today'))], 36: ['a22'], 37: [('m:north', {})],
 38: ['a23'], 39: ['a24'],
 # ---- two mayors
 40: [('g:mayors', {})], 41: [('a25', L('Paser', 'mayor of Thebes, east bank'))],
 42: [('a26', L('Pawero', 'mayor of the west bank and chief of the Medjay')), 'b09'], 43: [], 44: ['b15'],
 45: [('p:ramesses9', L('Ramesses IX', 'reigned about 1129–1111 BC', REAL))], 46: ['a28', 'b10'],
 47: [('a29', L('Khaemwaset', 'the vizier')), 'a30'], 48: ['b16'], 49: [('p:amenhotep1', L('Amenhotep I', 'buried about 400 years earlier', REAL))],
 50: ['b18'], 51: ['b13'], 52: ['a31'], 53: ['b19'],
 # ---- inspection
 54: [('m:dra', {}), 'b07'], 55: ['a32'], 56: [('g:ledger1', {})], 57: [],
 58: [('g:ledger2', {})], 59: ['a33'], 60: [], 61: ['g:ledger3'], 62: ['a34'], 63: [], 64: ['g:ledger4'],
 65: ['a35'], 66: ['a36'], 67: ['a37'], 68: ['a38'],
 69: [('g:tally10', {})], 70: [('g:ledger5', {'a': [0.15, 0.55, 0.85, 0.95], 'b': [0.2, 0.62, 0.8, 0.92]})], 71: [], 72: [('g:tally4', {})], 73: ['a39'], 74: ['a41'], 75: ['b22'], 76: ['a40'],
 77: ['g:ledger5'], 78: [], 79: ['b23', 'b24'],
 # ---- coppersmith
 80: [], 81: ['a42'], 82: [('p:vqueens', L('The Valley of the Queens', '"the Place of Beauty"', 'Today'))],
 83: [('a43', L('Peikharu', 'coppersmith'))], 84: ['b25'], 85: [('p:qv_isis', L('Tomb of Queen Isis', 'wife of Ramesses III', 'Today'))],
 86: ['a44'], 87: ['a45'], 88: ['a46', 'b26'], 89: ['a47', 'b28'], 90: ['b29'], 91: ['a48'],
 92: [('b30', B('BEATEN')), ('b31', B('NOSE AND EARS CUT OFF')), ('b35', B('IMPALED'))], 93: ['b27'],
 94: ['a49'], 95: [], 96: ['a50'],
 # ---- song of exultation
 97: [('p:abbott2', {})], 98: ['a51', 'a13', 'a52', 'b36'], 99: ['b39'], 100: [], 101: ['b37'], 102: ['a53'],
 103: ['a54'], 104: [('p:abbott2', {'a': [0.5, 0.05, 1.0, 0.95], 'b': [0.55, 0.15, 0.95, 0.85]})],
 105: [('b40', Q('"What you were making today was no demonstration at all, but your song of exultation."'))],
 106: [('b41', Q('"You have rejoiced over me at the very door of my house."'))], 107: ['b42', 'b20'],
 108: [('a55', L('Userkhepesh', 'workman of the necropolis'))], 109: ['b43'], 110: [('b44', Q('"protected and ensured for eternity"'))],
 111: [('a56', Q('"Your deeds belie your words."'))], 112: ['b45'], 113: ['b38', 'b46'], 114: [], 115: ['a57'],
 # ---- court
 116: ['a58'], 117: ['b47'], 118: [('p:karnak', L('Karnak', 'temple of Amun, east bank', 'Today'))], 119: ['a59', 'a60'],
 120: ['a61'], 121: [], 122: ['a62'], 123: ['b17'], 124: [], 125: ['a29'], 126: [], 127: ['a63'], 128: [],
 129: [('a64', B('PLACED IN THE WRONG'))], 130: ['a65'], 131: ['a66'], 132: [], 133: [('p:abbott', {'a': [0.0, 0.05, 0.5, 0.95], 'b': [0.05, 0.15, 0.45, 0.85]})], 134: [],
 135: [('g:peet', {})], 136: ['a67'], 137: [('b49', Q('"...whether by bribes or by some less expensive method we cannot tell"'))],
 138: ['H:b49'], 139: ['a68'], 140: [('g:paser_fade', {})], 141: [('g:paser_fade', {'a': [0.3, 0.02, 0.85, 0.8], 'b': [0.38, 0.06, 0.78, 0.6]})], 142: ['a69'],
 # ---- confession
 143: ['b51'], 144: ['b21'], 145: [('g:years', {})], 146: ['a70'], 147: [], 148: ['b52'],
 149: [('g:roster1', {})], 150: [('g:roster2', {})], 151: [('g:roster3', {})], 152: [('g:roster4', {})], 153: [('g:roster5', {})],
 154: [('g:roster6', {})], 155: [('g:roster7', {})], 156: [('a71', L('Amenpanefer', 'quarryman of the temple of Amun')), 'g:roster8'],
 157: ['b54'], 158: [('p:amherst', {})],
 159: ['a72', 'a73', 'a06', 'a74'], 160: ['b57'], 161: ['a76'], 162: ['H:a76'], 163: ['a77'],
 164: ['b59'], 165: [('a78', B('8 SHARES', 'one for each man'))], 166: ['H:a78'], 167: ['a79'], 168: ['b60'],
 169: [('b53', B('THE SAME STORY'))], 170: ['a80', 'a81'], 171: ['b63'], 172: [('g:split', {'a': [0.0, 0.12, 0.52, 0.88], 'b': [0.03, 0.18, 0.49, 0.82]}), ('g:split', {'a': [0.48, 0.12, 1.0, 0.88], 'b': [0.51, 0.18, 0.97, 0.82]})],
 # ---- twenty deben
 173: ['b55'], 174: ['b64'], 175: ['a82', 'a83'], 176: ['a84'], 177: ['a85'],
 178: [('a86', B('20 DEBEN', 'more than 1.8 kg of gold'))], 179: ['b65'], 180: ['a87'], 181: ['a88'],
 182: ['a89', 'b66'], 183: [], 184: [], 185: ['b48'], 186: ['b68'], 187: ['a90'], 188: ['a91'],
 189: ['a92'], 190: [('b33', B('MUTILATION')), ('b34', B('IMPALEMENT'))], 191: ['a22'], 192: ['b50'],
 # ---- papyrus in the statue
 193: ['b04'], 194: [('a93', L('Jean Capart', 'Egyptologist, Brussels')), 'b05', 'a11'],
 195: [('p:leopold2', L('Leopold II', 'King of the Belgians', REAL))], 196: ['a94'], 197: ['b06'],
 198: ['a95'], 199: [], 200: ['a96'], 201: ['b69'], 202: [('m:halves', {})], 203: ['a97'], 204: ['b71'],
 # ---- never stopped
 205: [], 206: ['b67'], 207: [], 208: ['a98', 'b72'], 209: [('a99', Q('"If I speak falsehood, may I be mutilated and sent to Ethiopia."'))],
 210: ['b73'], 211: [], 212: ['b61'], 213: [], 214: ['b62'], 215: [('a100', B('"STOP. I WILL TELL."'))], 216: [],
 217: [('S:a101', {'a': [0.0, 0.05, 0.62, 0.95], 'b': [0.05, 0.12, 0.58, 0.88]})], 218: ['b74'], 219: ['p:vkings'], 220: [('p:kv9', L('Tomb of Ramesses VI', 'Valley of the Kings, KV9', 'Today')), 'a102'], 221: ['b75'],
 # ---- priests
 222: [], 223: ['a103'], 224: ['a104'], 225: ['H:a104'], 226: ['a106'], 227: ['a107'],
 228: ['a108'], 229: [('p:deirbahari2', L('Deir el-Bahari', 'west bank', 'Today'))], 230: ['a109'],
 # ---- 1881
 231: ['a110'], 232: [], 233: ['a111'], 234: [('p:qurna', L('Gurna', 'village on the west bank', REAL))], 235: ['b76'],
 236: ['a112'], 237: ['a113'], 238: [], 239: [('p:seti1', B('SETI I'))], 240: [('p:ramesses2', B('RAMESSES II'))],
 241: [('p:thutmose3', B('THUTMOSE III'))], 242: [('p:cache1881', B('AHMOSE'))], 243: [('p:amenhotep1b', B('AMENHOTEP I'))],
 244: [('g:ledger1', {})], 245: [('p:maspero1881', L('Maspero, Brugsch and Mohammed Abd el-Rassul', '1880s', REAL)), 'a114'],
 246: [('p:cairo', L('The royal mummies today', 'National Museum of Egyptian Civilization, Cairo', 'Today'))], 247: [],
 # ---- close
 248: [('g:ledger5', {})], 249: [('g:tally10', {})], 250: [('g:tally_red', {})],
 251: [('p:tut_mask', L('Tutankhamun', 'gold mask', 'Today')), 'p:kv62'], 252: ['p:tut_mask2', 'a115'], 253: ['b77'],
 254: ['b78'], 255: [], 256: ['a25'], 257: ['g:paser_fade'],
}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes as _SC
STILL_ONLY = {k for k, v in _SC.S2.items() if v[0] == 's'}

def item(x):
    return (x, {}) if isinstance(x, str) else x

def path(k):
    if k.startswith('p:'): return {'img': f'build/photos/{k[2:]}.jpg'}
    if k.startswith('g:'): return {'img': f'build/gfx/{k[2:]}.png', 'gfx': True}
    if k.startswith('m:'): return {'clip': f'build/maps/{k[2:]}.mp4'}
    if k in STILL_ONLY: return {'img': f'build/stills/{k}.png'}
    if k.startswith('S:'): return {'img': f'build/stills/{k[2:]}.png'}
    if k.startswith('H:'): return {'img': f'build/clips/{k[2:]}_last.png'}
    return {'clip': f'build/clips/{k}.mp4'}

LEADIN, CLIPSPD, CLIPLEN = 0.12, 0.8, 4.0          # a clip plays at >= 0.8x speed: up to 5 s on screen
def layout(shots):
    by = {}
    for g in shots: by.setdefault(g['s'], []).append(g)
    seq = []
    for si in sorted(by):
        st, en = SENTS[si][0], SENTS[si][1]; grp = by[si]; tot = sum(g['n'] for g in grp); t = st
        for g in grp:
            g['_t0'] = t - LEADIN if t == st else t; t += (en - st) * g['n'] / tot; seq.append(g)
    for i, g in enumerate(seq):
        g['_d'] = (seq[i + 1]['_t0'] if i + 1 < len(seq) else TL['total']) - g['_t0']
    return seq

def build():
    shots = []
    for s_, (t0, t1, txt) in enumerate(SENTS):
        its = [item(x) for x in P.get(s_, [])]
        for k, extra in its:
            shots.append({'s': s_, 'n': (t1 - t0) / len(its), **path(k), **extra})
    seq = layout(shots)
    out = []
    for i, g in enumerate(seq):
        out.append(g)
        if 'clip' in g and '/clips/' in g['clip'] and g['_d'] > CLIPLEN / CLIPSPD + 0.05:
            keep = CLIPLEN / CLIPSPD; rest = g['_d'] - keep
            last = g['clip'].replace('.mp4', '_last.png')
            nxt = seq[i + 1]['s'] if i + 1 < len(seq) else len(SENTS)
            empty = [x for x in range(g['s'] + 1, nxt) if SENTS[x][0] < g['_t0'] + keep + 0.6 + rest]
            free = [x for x in empty if SENTS[x][0] >= g['_t0'] + keep - 0.5 and CHAP[x] == CHAP[g['s']]]
            hold = {'img': last, 'n': 1, 'pz': 0.12, '_hold': True}
            if free:
                out.append({'s': free[0], **hold})
            else:
                g['n'] = g['n'] * keep / g['_d']; out.append({'s': g['s'], **hold, 'n': g['n'] * rest / keep})
    seq = layout(out); probs = []
    for g in seq:
        d = g['_d']
        if 'clip' in g and '/clips/' in g['clip']:
            g['spd'] = round(min(1.0, max(CLIPSPD, CLIPLEN / d)), 3)
            if d > CLIPLEN / CLIPSPD + 0.3: probs.append((g['s'], g['clip'][-9:], round(d, 1), 'clip still too long'))
        if any(g.get(k) for k in ('title', 'quote')) and d < 3.0:
            probs.append((g['s'], (g.get('title') or g.get('quote'))[:28], round(d, 1), 'name/quote shot < 3 s'))
    return seq, probs

if __name__ == '__main__':
    sh, pr = build()
    clean = [{k: v for k, v in g.items() if not k.startswith('_')} for g in sh]
    json.dump(clean, open(os.path.join(ROOT, 'shots.json'), 'w'), indent=0)
    holds = sorted({g['img'] for g in sh if g.get('_hold')})
    json.dump(holds, open(os.path.join(ROOT, 'build', 'holds.json'), 'w'))
    print(len(sh), 'shots,', len(holds), 'last-frame holds')
    for p_ in pr: print('PROBLEM', p_)
