"""10 Lost Civilizations: locator maps (same engine and look as gfx.py).  python3 tools/gfx_l.py [ids...]
Coordinates are standard gazetteer positions for the sites; coastlines are modern; borders are approximate.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from gfx import *   # noqa: F401,F403

S = dict(Ugarit=(35.78, 35.60), SanLorenzo=(-94.76, 17.75), LaVenta=(-94.04, 18.10), TresZapotes=(-95.44, 18.47),
         GreatZimbabwe=(30.93, -20.27), Sofala=(34.80, -20.15), Napata=(31.83, 18.53), Meroe=(33.75, 16.94), Aswan=(32.90, 24.09),
         Petra=(35.44, 30.33), Gaza=(34.47, 31.50), Ur=(46.10, 30.96), Uruk=(45.64, 31.32), Lagash=(46.41, 31.41),
         Knossos=(25.16, 35.30), Phaistos=(24.81, 35.05), Thera=(25.40, 36.40), Harappa=(72.86, 30.63), Mohenjo=(68.14, 27.33),
         Lothal=(72.25, 22.52), Hattusa=(34.62, 40.02), Kadesh=(36.51, 34.56), Troy=(26.24, 39.96))
def lab(G, P, items, a): G.add(text_layer([(P(*xy), t, sz, ITA, INK, 'mm') for xy, t, sz in items]), a)
def done(G, base): G.focus = None; G.zoom = 1.03; finish(G, base)

def m_world(G):
    P = Proj(-108, 92, -36, 50); base, mask = map_base(P)
    G.add(title('10 LOST CIVILIZATIONS', 'forgotten, then found again'), [0.0, 0.1], fix=True)
    pts = [('Ugarit', '10', 60, -20), ('LaVenta', '9', 0, 60), ('GreatZimbabwe', '8', 0, 60), ('Meroe', '7', 55, 0), ('Petra', '6', -45, 40),
           ('Ur', '5', 50, 30), ('Knossos', '4', -10, 60), ('Mohenjo', '3', 0, 60), ('Hattusa', '2', 30, -55), ('Troy', '1', -55, -30)]
    for k, (sk, n, dx, dy) in enumerate(pts): cities(G, P, [(*S[sk], n, 52, dx, dy, True)], [0.1 + 0.04 * k, 0.18 + 0.04 * k])
    names = ['1  Troy', '2  The Hittites', '3  The Indus Valley', '4  The Minoans', '5  The Sumerians', '6  The Nabataeans of Petra',
             '7  The Kingdom of Kush', '8  Great Zimbabwe', '9  The Olmecs', '10  Ugarit']
    gfx.TEXTS.extend(names)
    L = G.layer(); d = ImageDraw.Draw(L)
    for i, t in enumerate(names): d.text((260, 1080 + i * 92), t, font=font(ITA, 60), fill=INK + (255,), anchor='lm', stroke_width=4, stroke_fill=(236, 224, 196, 235))
    G.add(L, [0.55, 0.7], fix=True); done(G, base)

def m_ugarit(G):
    P = Proj(31.5, 38.5, 32.5, 37.5); base, mask = map_base(P)
    G.add(title('UGARIT', 'a port on the Syrian coast'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Ugarit'], 'Ugarit', 64, 200, 0, True)], [0.1, 0.25])
    lab(G, P, [((33.3, 35.1), 'Cyprus', 60), ((33.2, 33.6), 'Mediterranean Sea', 60)], [0.3, 0.45]); done(G, base)

def m_olmec(G):
    P = Proj(-96.8, -92.6, 16.9, 19.6); base, mask = map_base(P, ('Coatzacoalcos', 'Grijalva', 'Papaloapan'))
    G.add(title('THE OLMEC HEARTLAND', 'the Gulf coast of Mexico'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['TresZapotes'], 'Tres Zapotes', 56, -40, -70), (*S['SanLorenzo'], 'San Lorenzo', 56, 0, 70, True), (*S['LaVenta'], 'La Venta', 56, 0, -70, True)], [0.1, 0.3])
    lab(G, P, [((-93.6, 18.75), 'Gulf of Mexico', 62), ((-94.95, 18.62), 'Tuxtla Mountains', 50)], [0.35, 0.5]); done(G, base)

def m_zimbabwe(G):
    P = Proj(22, 42, -28, -12); base, mask = map_base(P, ('Zambezi', 'Limpopo'))
    G.add(title('GREAT ZIMBABWE', 'southern Africa'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['GreatZimbabwe'], 'Great Zimbabwe', 60, 0, -75, True), (*S['Sofala'], 'Sofala', 50, 150, 0)], [0.1, 0.3])
    lab(G, P, [((29.5, -15.4), 'Zambezi', 54), ((29.0, -23.5), 'Limpopo', 54), ((39.5, -22.5), 'Indian Ocean', 62)], [0.35, 0.5]); done(G, base)

def m_kush(G):
    P = Proj(26.0, 40.0, 13.5, 27.5); base, mask = map_base(P, ('Nile',))
    G.add(title('THE KINGDOM OF KUSH', 'the Nile south of Egypt'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Aswan'], 'Aswan', 50, -160, 10), (*S['Napata'], 'Napata', 56, -170, 0, True), (*S['Meroe'], 'Meroë', 60, 170, 0, True)], [0.1, 0.3])
    lab(G, P, [((29.0, 25.0), 'Egypt', 60), ((37.6, 20.0), 'Red Sea', 60), ((30.8, 16.2), 'Kush', 70)], [0.35, 0.5]); done(G, base)

def m_petra(G):
    P = Proj(32.8, 38.2, 28.6, 32.4); base, mask = map_base(P)
    G.add(title('PETRA', 'southern Jordan'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Petra'], 'Petra', 64, 170, 0, True), (*S['Gaza'], 'Gaza', 52, -120, 0)], [0.1, 0.3])
    lab(G, P, [((35.55, 29.05), 'Gulf of Aqaba', 48), ((33.6, 31.85), 'Mediterranean', 50)], [0.35, 0.5]); done(G, base)

def m_sumer(G):
    P = Proj(42.3, 49.7, 29.3, 34.0); base, mask = map_base(P, ('Tigris', 'Euphrates'))
    G.add(title('SUMER', 'southern Mesopotamia'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Uruk'], 'Uruk', 56, -140, 0, True), (*S['Ur'], 'Ur', 56, -90, 30, True), (*S['Lagash'], 'Lagash', 52, 150, 0, True)], [0.1, 0.3])
    lab(G, P, [((44.0, 32.6), 'Euphrates', 52), ((46.3, 32.9), 'Tigris', 52), ((49.0, 29.6), 'Persian Gulf', 50)], [0.35, 0.5])
    G.add(legend([], 'modern coastline'), [0.6, 0.7], fix=True); done(G, base)

def m_crete(G):
    P = Proj(22.6, 27.6, 34.4, 37.2); base, mask = map_base(P)
    G.add(title('CRETE', 'and the island of Thera'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Knossos'], 'Knossos', 60, 0, -70, True), (*S['Phaistos'], 'Phaistos', 54, -60, 70), (*S['Thera'], 'Thera (Santorini)', 54, 0, -70)], [0.1, 0.3])
    lab(G, P, [((24.0, 36.6), 'Aegean Sea', 60), ((24.6, 34.65), 'Crete', 62)], [0.35, 0.5]); done(G, base)

def m_indus(G):
    P = Proj(60.5, 80.5, 19.5, 36.5); base, mask = map_base(P, ('Indus', 'Sutlej', 'Ravi', 'Chenab', 'Jhelum'))
    G.add(title('THE INDUS VALLEY', 'Pakistan and north-west India'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Harappa'], 'Harappa', 58, 200, 0, True), (*S['Mohenjo'], 'Mohenjo-daro', 58, -260, 0, True), (*S['Lothal'], 'Lothal', 52, 150, 0)], [0.1, 0.3])
    lab(G, P, [((66.5, 21.5), 'Arabian Sea', 60), ((70.2, 29.0), 'Indus', 54)], [0.35, 0.5]); done(G, base)

HATTI = [(29.0, 41.4), (33.0, 42.0), (37.0, 41.3), (40.0, 40.0), (40.5, 38.0), (39.6, 36.3), (38.3, 35.4), (36.9, 34.4), (35.9, 35.2), (36.0, 36.4),
         (34.0, 36.3), (32.0, 36.8), (30.0, 37.6), (29.0, 38.8)]
def m_hittites(G):
    P = Proj(25.5, 42.5, 32.0, 43.0); base, mask = map_base(P)
    G.add(title('THE HITTITE EMPIRE', 'around 1300 BC'), [0.0, 0.1], fix=True)
    territory(G, P, mask, [HATTI], (176, 132, 52), [0.1, 0.3])
    cities(G, P, [(*S['Hattusa'], 'Hattusa', 60, 0, -75, True), (*S['Kadesh'], 'Kadesh', 54, 160, 0), (*S['Ugarit'], 'Ugarit', 50, -150, 0)], [0.3, 0.45])
    G.add(legend([((176, 132, 52), 'Hittite Empire and its vassals')], 'borders approximate'), [0.5, 0.65], fix=True); done(G, base)

def m_troy(G):
    P = Proj(24.3, 29.3, 38.6, 41.4); base, mask = map_base(P)
    G.add(title('TROY', 'Hisarlık, north-western Turkey'), [0.0, 0.1], fix=True)
    cities(G, P, [(*S['Troy'], 'Troy', 64, 140, 40, True)], [0.1, 0.25])
    lab(G, P, [((25.2, 39.2), 'Aegean Sea', 60), ((26.55, 40.3), 'Dardanelles', 48)], [0.3, 0.45]); done(G, base)

GFX_BY_DESC = {'The ten civilisations in this film': m_world, 'Ugarit on the Syrian coast': m_ugarit, 'The Olmec heartland': m_olmec,
               'Great Zimbabwe in southern Africa': m_zimbabwe, 'The Kingdom of Kush': m_kush, 'Petra in southern Jordan': m_petra,
               'Sumer in southern Mesopotamia': m_sumer, 'Crete in the Aegean': m_crete, 'The Indus Valley Civilisation': m_indus,
               'The Hittite Empire in Anatolia': m_hittites, 'Troy at Hisarlık': m_troy}

def gfx_map():
    import json
    out = {}
    for x in json.load(open(os.path.join(gfx.ROOT, 'shots.json'))):
        if x['kind'] in ('map', 'diagram'):
            f = next((v for k, v in GFX_BY_DESC.items() if x['desc'].startswith(k)), None)
            if f is None: raise SystemExit(f"no graphic for {x['id']}: {x['desc'][:70]}")
            out[x['id']] = f
    return out
GFXD = gfx_map()

if __name__ == '__main__':
    for k in sys.argv[1:] or list(GFXD):
        gfx.TEXTS.clear(); G = Gfx(k); GFXD[k](G); print(k, len(G.layers), 'layers', flush=True)
