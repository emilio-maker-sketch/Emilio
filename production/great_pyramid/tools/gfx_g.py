"""Great Pyramid maps and diagrams (same engine and look as gfx.py).  python3 tools/gfx_g.py [ids...]

Map coordinates are standard gazetteer positions; distances are great-circle and computed by km() below.
Diagrams are schematic: proportions follow published figures (research.md) but are simplified.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import gfx
from gfx import *   # noqa: F401,F403

PLG = dict(Giza=(31.134, 29.979), Saqqara=(31.216, 29.871), Dahshur=(31.208, 29.792), Meidum=(31.157, 29.388), Memphis=(31.255, 29.845),
           Tura=(31.290, 29.935), Cairo=(31.236, 30.044), Aswan=(32.900, 24.088), Abydos=(31.919, 26.185), Jarf=(32.650, 28.890),
           Maghara=(33.370, 28.900), Serabit=(33.460, 29.037), Suez=(32.550, 29.967), Luxor=(32.640, 25.687))
NILE, EG, SINAI = (80, 120, 150), (176, 132, 52), (150, 100, 40)
WARM = (125, 40, 25)

def km(a, b):
    (lo1, la1), (lo2, la2) = PLG[a], PLG[b]; r = math.radians
    return 2 * 6371 * math.asin(math.sqrt(math.sin(r(la2 - la1) / 2) ** 2 + math.cos(r(la1)) * math.cos(r(la2)) * math.sin(r(lo2 - lo1) / 2) ** 2))

def RD(P, *names): return [P.n(*PLG[n]) if isinstance(n, str) else P.n(*n) for n in names]
def mid(P, a, b, dx=0, dy=0):
    (x0, y0), (x1, y1) = P(*PLG[a]), P(*PLG[b]); return ((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy)
def nile_base(P): return map_base(P, ('Nile',))

def pyr_icon(P, name, a, G, dx=0, dy=-95, s=1.0, col=(214, 190, 140)):
    gfx.TEXTS.append(name); x, y = P(*PLG[name]) if name in PLG else name
    L = G.layer(); d = ImageDraw.Draw(L)
    d.polygon([(x - 46 * s, y + 30 * s), (x, y - 50 * s), (x + 46 * s, y + 30 * s)], fill=col + (255,), outline=INK + (255,), width=5)
    d.text((x + dx, y + dy), name, font=font(CAP, 60), fill=INK + (255,), anchor='mm', stroke_width=3, stroke_fill=(236, 224, 196, 220))
    G.add(L, a)

# ---------------------------------------------------------------- maps
def m_fields(G):
    P = Proj(30.15, 31.75, 29.2, 30.45); base, mask = nile_base(P)   # shifted west so the tip of the Gulf of Suez is out of frame
    G.add(title('THE PYRAMID FIELDS', 'west bank of the Nile'), [0.0, 0.1], fix=True)
    for k, (n, dx) in enumerate((('Saqqara', 250), ('Dahshur', 250), ('Meidum', 240), ('Giza', -220))):
        pyr_icon(P, n, [0.1 + 0.12 * k, 0.22 + 0.12 * k], G, dx=dx, dy=0)
    d = round(km('Giza', 'Meidum'))
    G.route(RD(P, 'Giza', 'Meidum'), INK, [0.6, 0.75], w=6, dash=True)
    G.add(text_layer([(mid(P, 'Giza', 'Meidum', -330, 0), f'about {d} km', 58, ITA, INK, 'mm')]), [0.7, 0.8])
    G.add(text_layer([(P(31.5, 29.55), 'Nile', 64, ITA, NILE, 'mm')]), [0.05, 0.15])
    G.add(legend([((214, 190, 140), 'pyramid site')], 'positions from map coordinates'), [0.75, 0.85], fix=True); G.focus = None; G.zoom = 1.03; finish(G, base)

def m_giza_region(G):
    P = Proj(30.85, 31.55, 29.75, 30.15); base, mask = nile_base(P)
    G.add(title('GIZA', 'the edge of the desert, west of the Nile'), [0.0, 0.1], fix=True)
    pyr_icon(P, 'Giza', [0.05, 0.2], G, dx=-200, dy=0, s=1.3)
    cities(G, P, [(*PLG['Memphis'], 'Memphis', 58, 240, 0), (*PLG['Cairo'], 'Cairo (modern)', 54, 0, -75)], [0.25, 0.4])
    d = round(km('Giza', 'Memphis'))
    G.route(RD(P, 'Giza', 'Memphis'), INK, [0.45, 0.6], w=6, dash=True)
    G.add(text_layer([(mid(P, 'Giza', 'Memphis', -290, 40), f'about {d} km', 58, ITA, INK, 'mm'), (P(31.33, 29.98), 'Nile', 64, ITA, NILE, 'mm'),
                      (P(30.98, 29.86), 'desert', 60, ITA, INK, 'mm'), (P(31.43, 29.87), 'valley', 60, ITA, INK, 'mm')]), [0.5, 0.65])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def m_egypt(G, tura=True, jarf=False, aswan=True, mines=False, ttl='EGYPT', sub=None):
    P = Proj(28.5, 35.5, 23.6, 34.6); base, mask = nile_base(P)   # top raised: the title sits over open sea, clear of the coast
    G.add(title(ttl, sub), [0.0, 0.1], fix=True)
    pyr_icon(P, 'Giza', [0.05, 0.18], G, dx=-190, dy=0)
    rows = []
    if tura: rows.append((*PLG['Tura'], 'Tura', 52, 260, 10))
    if aswan: rows.append((*PLG['Aswan'], 'Aswan', 60, -200, 0, True))
    if jarf: rows.append((*PLG['Jarf'], 'Wadi al-Jarf', 58, -300, 60, True))
    if rows: cities(G, P, rows, [0.2, 0.35])
    if aswan:
        d = round(km('Giza', 'Aswan'), -1)
        G.route(RD(P, 'Aswan', 'Giza'), INK, [0.4, 0.65], w=6, dash=True)
        G.add(text_layer([(mid(P, 'Giza', 'Aswan', -520, 120), f'about {d:.0f} km', 58, ITA, INK, 'mm'), (mid(P, 'Giza', 'Aswan', -520, 190), 'in a straight line', 52, ITA, INK, 'mm')]), [0.6, 0.72])
    if jarf:
        d = round(km('Giza', 'Jarf'), -1)
        G.route(RD(P, 'Giza', 'Jarf'), INK, [0.4, 0.6], w=6, dash=True)
        G.add(text_layer([(mid(P, 'Giza', 'Jarf', -40, 100), f'about {d:.0f} km', 56, ITA, INK, 'mm'), (P(34.6, 26.4), 'Red Sea', 64, ITA, INK, 'mm'),
                          (P(33.85, 29.55), 'Sinai', 66, CAP, INK, 'mm')]), [0.55, 0.7])
    G.add(text_layer([(P(30.2, 26.9), 'Nile', 64, ITA, NILE, 'mm')]), [0.1, 0.2])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def m_egypt_tura(G): m_egypt(G, tura=True, aswan=True, ttl='STONE FOR THE PYRAMID', sub='Giza, Tura and Aswan')
def m_aswan(G): m_egypt(G, tura=False, aswan=True, ttl='GRANITE FROM ASWAN', sub='carried down the Nile')
def m_jarf(G): m_egypt(G, tura=False, aswan=False, jarf=True, ttl='WADI AL-JARF', sub="a harbour of Khufu's reign")

def m_mines(G):
    P = Proj(31.8, 34.6, 28.2, 30.3); base, mask = map_base(P)
    G.add(title('ACROSS THE GULF', 'to the mines of Sinai'), [0.0, 0.1], fix=True)
    cities(G, P, [(*PLG['Jarf'], 'Wadi al-Jarf', 60, -330, 0, True)], [0.05, 0.2])
    cities(G, P, [(*PLG['Maghara'], 'Wadi Maghara', 56, 250, 45), (*PLG['Serabit'], 'Serabit el-Khadim', 56, 60, -75)], [0.2, 0.35])
    G.route(RD(P, 'Jarf', (33.15, 28.75), 'Maghara'), (40, 110, 80), [0.35, 0.65], w=10)
    G.add(text_layer([(P(32.89, 28.92), 'Gulf of Suez', 46, ITA, (236, 228, 210), 'mm'), (P(33.95, 28.55), 'copper and turquoise', 56, ITA, INK, 'mm')]), [0.55, 0.7])
    G.add(legend([((40, 110, 80), 'sea crossing')], 'routes approximate'), [0.7, 0.85], fix=True); G.focus = None; G.zoom = 1.03; finish(G, base)

def m_merer(G):
    P = Proj(30.95, 31.45, 29.82, 30.07); base, mask = nile_base(P)
    G.add(title("MERER'S ROUTE", 'from Tura to Giza'), [0.0, 0.1], fix=True)
    pyr_icon(P, 'Giza', [0.05, 0.18], G, dx=-200, dy=0, s=1.3)
    cities(G, P, [(*PLG['Tura'], 'Tura quarries', 58, 300, 40, True)], [0.15, 0.3])
    d = round(km('Tura', 'Giza'))
    G.route(RD(P, 'Tura', (31.255, 29.95), (31.20, 29.975), (31.16, 29.978), 'Giza'), (150, 90, 40), [0.35, 0.7], w=10)
    G.add(text_layer([(P(31.10, 29.90), f'about {d} km in a straight line', 56, ITA, INK, 'mm'), (P(31.30, 29.88), 'Nile', 62, ITA, NILE, 'mm')]), [0.6, 0.75])
    G.add(legend([((150, 90, 40), "Merer's boats with limestone")], 'route approximate'), [0.7, 0.85], fix=True); G.focus = None; G.zoom = 1.03; finish(G, base)

def m_nile_today(G):
    P = Proj(30.98, 31.38, 29.88, 30.08); base, mask = nile_base(P)
    G.add(title('THE NILE TODAY'), [0.0, 0.1], fix=True)
    pyr_icon(P, 'Giza', [0.05, 0.18], G, dx=-200, dy=0, s=1.3)
    nile = (31.226, 29.979); d = round(km('Giza', 'Cairo'))
    gfx.TEXTS.append('Nile'); G.route([P.n(*PLG['Giza']), P.n(*nile)], INK, [0.3, 0.5], w=6, dash=True)
    dd = 2 * 6371 * math.asin(math.sqrt(math.cos(math.radians(29.979)) ** 2 * math.sin(math.radians((nile[0] - PLG['Giza'][0]) / 2)) ** 2))
    G.add(text_layer([(((P(*PLG['Giza'])[0] + P(*nile)[0]) / 2, P(*nile)[1] - 90), f'about {round(dd)} km to the river', 58, ITA, INK, 'mm'),
                      (P(31.245, 30.03), 'Nile', 64, ITA, NILE, 'mm')]), [0.45, 0.6])
    G.focus = None; G.zoom = 1.03; finish(G, base)

# ---------------------------------------------------------------- plans (schematic, not to scale)
def plan_base(G, ttl, sub):
    base = dbase(); G.add(title(ttl, sub), [0.0, 0.1], fix=True); return base

def sq(d, cx, cy, s, col=(214, 190, 140), w=6):
    d.polygon([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=col + (255,), outline=INK + (255,), width=w)
    d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=INK + (160,), width=3); d.line([(cx + s, cy - s), (cx - s, cy + s)], fill=INK + (160,), width=3)

def p_plateau(G, town=False):
    base = plan_base(G, 'THE GIZA PLATEAU', 'positions approximate; not to scale')
    L = G.layer(); d = ImageDraw.Draw(L)
    d.rectangle([2700, 380, 3840, 2160], fill=(150, 178, 120, 255)); d.line([(2700, 380), (2700, 2160)], fill=INK + (255,), width=5)
    G.add(L, [0.0, 0.08]); G.add(text_layer([((3270, 1950), 'valley floor', 58, ITA, INK, 'mm')]), [0.05, 0.12])
    L = G.layer(); d = ImageDraw.Draw(L)
    sq(d, 1500, 800, 260); sq(d, 1050, 1250, 230); sq(d, 760, 1650, 120)
    d.ellipse([2150, 1180, 2290, 1260], fill=(200, 170, 120, 255), outline=INK + (255,), width=5)
    G.add(L, [0.08, 0.25])
    G.add(text_layer([((1500, 450), 'Great Pyramid', 60, CAP, INK, 'mm'), ((1050, 940), 'Khafre', 56, CAP, INK, 'mm'), ((760, 1840), 'Menkaure', 52, CAP, INK, 'mm'),
                      ((2220, 1110), 'Sphinx', 54, CAP, INK, 'mm')]), [0.2, 0.32])
    L = G.layer(); d = ImageDraw.Draw(L)
    d.polygon([(1500, 1350), (2100, 1320), (2250, 1700), (1700, 1900), (1350, 1700)], fill=(170, 150, 110, 200), outline=INK + (255,), width=4)
    G.add(L, [0.35, 0.5]); G.add(text_layer([((1780, 1610), 'main quarry', 62, ITA, INK, 'mm')]), [0.45, 0.55])
    if town:
        L = G.layer(); d = ImageDraw.Draw(L)
        d.line([(2300, 1500), (2650, 1500)], fill=INK + (255,), width=16)
        d.rectangle([2280, 1580, 2690, 1980], fill=(196, 160, 110, 220), outline=INK + (255,), width=5)
        G.add(L, [0.6, 0.75])
        G.add(text_layer([((2470, 1440), 'Wall of the Crow', 50, ITA, INK, 'mm'), ((2485, 1780), "workers' town", 56, ITA, INK, 'mm'),
                          ((2485, 2050), 'Heit el-Ghurab', 48, ITA, INK, 'mm')]), [0.7, 0.82])
        G.pulse([2485 / W, 1780 / H], (200, 60, 40), [0.8, 1.0])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def p_quarry(G): p_plateau(G, town=True)
def p_town_map(G): p_plateau(G, town=True)

def p_branch(G):
    base = plan_base(G, 'THE KHUFU BRANCH', 'a former arm of the Nile; positions approximate')
    L = G.layer(); d = ImageDraw.Draw(L)
    d.rectangle([1700, 380, 3840, 2160], fill=(150, 178, 120, 255)); d.line([(1700, 380), (1700, 2160)], fill=INK + (255,), width=5)
    d.line([(3500, 380), (3420, 1200), (3560, 2160)], fill=NILE + (255,), width=90)
    G.add(L, [0.0, 0.1])
    G.add(text_layer([((3200, 600), 'Nile today', 60, ITA, (240, 240, 240), 'mm'), ((1000, 1900), 'desert plateau', 58, ITA, INK, 'mm')]), [0.05, 0.15])
    L = G.layer(); d = ImageDraw.Draw(L); sq(d, 1100, 900, 220); G.add(L, [0.05, 0.15])
    G.add(text_layer([((1100, 600), 'Great Pyramid', 58, CAP, INK, 'mm')]), [0.1, 0.2])
    G.route([[1850 / W, 400 / H], [1800 / W, 1000 / H], [1880 / W, 1600 / H], [1820 / W, 2150 / H]], (90, 130, 170), [0.25, 0.55], w=40)
    G.add(text_layer([((2250, 1300), 'Khufu branch (dried up)', 58, ITA, INK, 'mm')]), [0.5, 0.6])
    L = G.layer(); d = ImageDraw.Draw(L)
    d.rounded_rectangle([1560, 980, 1790, 1120], 30, fill=(90, 130, 170, 230), outline=INK + (255,), width=4)
    G.add(L, [0.6, 0.72]); G.add(text_layer([((1675, 920), 'harbour basin', 54, ITA, INK, 'mm')]), [0.65, 0.75])
    G.route([[1560 / W, 1050 / H], [1300 / W, 980 / H], [1250 / W, 920 / H]], INK, [0.75, 0.9], w=6, dash=True)
    G.add(text_layer([((1420, 1110), 'causeway', 48, ITA, INK, 'mm')]), [0.8, 0.9])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def p_town(G):
    base = plan_base(G, "THE WORKERS' TOWN", 'Heit el-Ghurab; schematic, after AERA plans')
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(4):
        y = 600 + k * 260; d.rectangle([700, y, 2200, y + 180], fill=(196, 160, 110, 255), outline=INK + (255,), width=5)
        for x in range(760, 2200, 190): d.line([(x, y), (x, y + 180)], fill=INK + (150,), width=3)
    G.add(L, [0.08, 0.3]); G.add(text_layer([((1450, 1700), 'gallery blocks (crews?)', 58, ITA, INK, 'mm')]), [0.25, 0.35])
    L = G.layer(); d = ImageDraw.Draw(L)
    for (x, y, s) in ((2500, 700, 110), (2750, 700, 80), (2500, 980, 90), (2780, 1000, 130), (2600, 1300, 70)):
        d.rectangle([x - s, y - s, x + s, y + s], fill=(214, 190, 140, 255), outline=INK + (255,), width=5)
    G.add(L, [0.35, 0.5]); G.add(text_layer([((2650, 1500), 'houses of different sizes', 54, ITA, INK, 'mm')]), [0.45, 0.55])
    L = G.layer(); d = ImageDraw.Draw(L)
    for x in (900, 1150, 1400): d.ellipse([x - 70, 1880 - 70, x + 70, 1880 + 70], fill=(120, 80, 50, 255), outline=INK + (255,), width=5)
    G.add(L, [0.55, 0.68]); G.add(text_layer([((1150, 2030), 'bakeries', 58, ITA, WARM, 'mm')]), [0.62, 0.72])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([3050, 600, 3600, 1300], outline=INK + (255,), width=10); G.add(L, [0.7, 0.82])
    G.add(text_layer([((3325, 1400), 'large enclosure', 54, ITA, INK, 'mm')]), [0.75, 0.85])
    G.focus = None; G.zoom = 1.03; finish(G, base)

# ---------------------------------------------------------------- diagrams: pyramids in section
GL = 1850   # ground line
def ground(G, a=(0.0, 0.08)):
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([0, GL, W, H], fill=(206, 186, 146, 255)); d.line([(0, GL), (W, GL)], fill=INK + (255,), width=6); G.add(L, list(a))

def tri(d, cx, half, h, col=(214, 190, 140), w=6, base_y=GL):
    d.polygon([(cx - half, base_y), (cx, base_y - h), (cx + half, base_y)], fill=col + (255,), outline=INK + (255,), width=w)

def d_size(G):
    base = plan_base(G, 'THE GREAT PYRAMID', 'original size; schematic'); ground(G)
    s = 1280 / 146; L = G.layer(); d = ImageDraw.Draw(L); tri(d, 1700, 115 * s, 146 * s); G.add(L, [0.08, 0.3])
    L = G.layer(); d = ImageDraw.Draw(L); x = 2950
    d.line([(x, GL), (x, GL - 146 * s)], fill=INK + (255,), width=6); d.line([(x - 30, GL - 146 * s), (x + 30, GL - 146 * s)], fill=INK + (255,), width=6)
    d.line([(1700 - 115 * s, GL + 90), (1700 + 115 * s, GL + 90)], fill=INK + (255,), width=6)
    G.add(L, [0.3, 0.45])
    G.add(text_layer([((x + 60, GL - 73 * s), 'about 146 m', 62, CAP, INK, 'lm'), ((1700, GL + 170), 'about 230 m', 62, CAP, INK, 'mm')]), [0.4, 0.55])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_bent(G):
    base = plan_base(G, 'THE BENT PYRAMID', 'the angle changes partway up; schematic'); ground(G)
    L = G.layer(); d = ImageDraw.Draw(L)
    h1 = 650; a1 = math.radians(54); a2 = math.radians(43); half = 1000
    x1 = half - h1 / math.tan(a1); top = h1 + x1 * math.tan(a2)
    pts = [(1920 - half, GL), (1920 - x1, GL - h1), (1920, GL - top), (1920 + x1, GL - h1), (1920 + half, GL)]
    d.polygon(pts, fill=(214, 190, 140, 255), outline=INK + (255,), width=6)
    G.add(L, [0.08, 0.3])
    L = G.layer(); d = ImageDraw.Draw(L)
    d.line([(1920 + x1, GL - h1), (1920 + x1 - (top - h1) / math.tan(a1), GL - top - 20)], fill=WARM + (255,), width=6)
    G.add(L, [0.4, 0.55])
    G.add(text_layer([((1920 + half - 120, GL - h1 / 2), 'steep lower part', 58, ITA, INK, 'lm'), ((1920 + x1 + 140, GL - h1 - 140), 'shallower upper part', 58, ITA, INK, 'lm'),
                      ((1920 + x1 - (top - h1) / math.tan(a1) + 40, GL - top - 90), 'if the steep angle had continued', 52, ITA, WARM, 'lm')]), [0.5, 0.65])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_base(G):
    base = plan_base(G, 'THE BASE', 'about 230 m a side; errors exaggerated; schematic')
    L = G.layer(); d = ImageDraw.Draw(L)
    d.polygon([(1320, 620), (2540, 640), (2520, 1820), (1300, 1800)], fill=(214, 190, 140, 255), outline=INK + (255,), width=6)
    G.add(L, [0.08, 0.3])
    L = G.layer(); d = ImageDraw.Draw(L)
    d.line([(1920, 520), (1920, 1930)], fill=INK + (120,), width=3)
    G.add(L, [0.3, 0.45])
    G.add(text_layer([((1920, 470), 'N', 76, CAP, INK, 'mm'), ((1920, 2010), 'S', 76, CAP, INK, 'mm'), ((1180, 1170), 'W', 76, CAP, INK, 'mm'), ((2680, 1170), 'E', 76, CAP, INK, 'mm')]), [0.3, 0.45])
    G.add(text_layer([((3200, 900), 'almost square', 58, ITA, INK, 'mm'), ((3200, 1000), 'almost level', 58, ITA, INK, 'mm'),
                      ((3200, 1100), 'within about 1/15 of a degree of north', 52, ITA, INK, 'mm')]), [0.5, 0.65])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_shadow(G):
    base = plan_base(G, 'FINDING NORTH WITH A SHADOW', 'one method, tested by Glen Dash; schematic')
    L = G.layer(); d = ImageDraw.Draw(L); cx, cy = 1920, 1500
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=INK + (255,)); G.add(L, [0.05, 0.15])
    G.add(text_layer([((cx, cy + 90), 'a vertical stick', 54, ITA, INK, 'mm')]), [0.08, 0.18])
    pts = [(cx - 1100 + k * 2200 / 8, cy - 700 - 60 * math.sin(math.pi * k / 8)) for k in range(9)]
    L = G.layer(); d = ImageDraw.Draw(L)
    for k, (x, y) in enumerate(pts):
        d.line([(cx, cy), (x, y)], fill=INK + (90,), width=3); d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=WARM + (255,))
    G.add(L, [0.2, 0.5])
    G.add(text_layer([((cx, 640), 'tips of the shadow through the day', 54, ITA, WARM, 'mm')]), [0.4, 0.55])
    L = G.layer(); d = ImageDraw.Draw(L); d.line([(pts[0][0] - 100, pts[0][1]), (pts[-1][0] + 100, pts[-1][1])], fill=INK + (255,), width=8); G.add(L, [0.6, 0.72])
    G.add(text_layer([((pts[-1][0] + 140, pts[-1][1]), 'east', 58, CAP, INK, 'lm'), ((pts[0][0] - 140, pts[0][1]), 'west', 58, CAP, INK, 'rm')]), [0.65, 0.75])
    G.add(text_layer([((cx, 1900), 'on the equinox the tips run almost straight east to west', 54, ITA, INK, 'mm')]), [0.75, 0.88])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_complex(G):
    base = plan_base(G, 'A PYRAMID COMPLEX', "Khufu's, simplified; schematic")
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([3000, 380, 3840, 2160], fill=(150, 178, 120, 255)); d.line([(3000, 380), (3000, 2160)], fill=INK + (255,), width=5)
    d.rectangle([3050, 1250, 3700, 1500], fill=(90, 130, 170, 255)); G.add(L, [0.0, 0.08])
    L = G.layer(); d = ImageDraw.Draw(L); sq(d, 1100, 1150, 420); G.add(L, [0.05, 0.18])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([1560, 1000, 1760, 1300], fill=(196, 160, 110, 255), outline=INK + (255,), width=5); G.add(L, [0.2, 0.3])
    G.route([[1760 / W, 1150 / H], [2400 / W, 1250 / H], [2950 / W, 1300 / H]], INK, [0.3, 0.45], w=16)
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([2950, 1220, 3130, 1400], fill=(196, 160, 110, 255), outline=INK + (255,), width=5); G.add(L, [0.42, 0.5])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(3): sq(d, 1850, 650 + k * 230, 80, w=4)
    for (x0, y0, x1, y1) in ((620, 1640, 1500, 1690), (1600, 500, 1700, 700)): d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(150, 120, 80, 255), outline=INK + (255,), width=4)
    G.add(L, [0.55, 0.68])
    G.add(text_layer([((1100, 640), 'the pyramid', 58, CAP, INK, 'mm'), ((1660, 1380), 'mortuary temple', 50, ITA, INK, 'mm'), ((2380, 1170), 'causeway', 54, ITA, INK, 'mm'),
                      ((3040, 1120), 'valley temple', 50, ITA, INK, 'mm'), ((3450, 1380), 'water', 52, ITA, (240, 240, 240), 'mm'), ((2150, 650), "queens' pyramids", 50, ITA, INK, 'lm'),
                      ((1060, 1780), 'boat pits', 50, ITA, INK, 'mm')]), [0.6, 0.78])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_cut(G):
    base = plan_base(G, 'CUTTING A BLOCK', 'schematic')
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([300, 900, 3540, 2160], fill=(214, 196, 150, 255), outline=INK + (255,), width=6); G.add(L, [0.0, 0.08])
    L = G.layer(); d = ImageDraw.Draw(L)
    for x in (1300, 2500): d.rectangle([x - 30, 900, x + 30, 1500], fill=(120, 100, 80, 255))
    d.rectangle([1270, 1470, 2530, 1530], fill=(120, 100, 80, 120)); G.add(L, [0.15, 0.35])
    G.add(text_layer([((1900, 820), 'channels cut down around the block', 58, ITA, INK, 'mm')]), [0.3, 0.42])
    L = G.layer(); d = ImageDraw.Draw(L)
    for x in range(1450, 2450, 200): d.polygon([(x - 30, 1560), (x + 30, 1560), (x, 1500)], fill=WARM + (255,))
    G.add(L, [0.5, 0.62]); G.add(text_layer([((1900, 1660), 'wedges and levers split it free underneath', 56, ITA, WARM, 'mm')]), [0.58, 0.7])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_saw(G):
    base = plan_base(G, 'SAWING GRANITE', 'the sand does the cutting; schematic')
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([400, 1200, 3440, 2000], fill=(196, 150, 150, 255), outline=INK + (255,), width=6)
    for k in range(400):
        x = 400 + (k * 7919) % 3040; y = 1200 + (k * 104729) % 800; d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(90, 70, 70, 255))
    G.add(L, [0.0, 0.1]); G.add(text_layer([((3300, 1950), 'granite', 58, ITA, INK, 'rm')]), [0.05, 0.12])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([1880, 1200, 1960, 1550], fill=(110, 90, 80, 255)); G.add(L, [0.4, 0.6])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([900, 700, 2900, 1210], fill=(184, 115, 51, 255), outline=INK + (255,), width=6); G.add(L, [0.15, 0.25])
    G.add(text_layer([((1900, 620), 'copper blade, pushed and pulled', 58, ITA, INK, 'mm')]), [0.2, 0.3])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(60): x = 1890 + (k * 37) % 60; y = 1230 + (k * 53) % 300; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(240, 220, 160, 255), outline=INK + (255,), width=2)
    G.add(L, [0.35, 0.5]); G.add(text_layer([((2050, 1400), 'quartz sand', 58, ITA, INK, 'lm')]), [0.45, 0.55])
    G.focus = [0.5, 0.6]; G.zoom = 1.08; finish(G, base)

def d_relieving(G):
    base = plan_base(G, "ABOVE THE KING'S CHAMBER", 'five relieving chambers; schematic')
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([800, 400, 3040, 2160], fill=(214, 196, 150, 255)); G.add(L, [0.0, 0.08])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([1300, 1800, 2540, 2060], fill=(60, 45, 35, 255), outline=(196, 150, 150, 255), width=26); G.add(L, [0.08, 0.2])
    G.add(text_layer([((1920, 1930), "King's Chamber", 56, CAP, (236, 224, 196), 'mm')]), [0.12, 0.22])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(5):
        y = 1760 - k * 230; d.rectangle([1300, y - 40, 2540, y], fill=(196, 150, 150, 255), outline=INK + (255,), width=4)
        if k < 4: d.rectangle([1340, y - 200, 2500, y - 40], fill=(60, 45, 35, 255))
    G.add(L, [0.25, 0.55])
    L = G.layer(); d = ImageDraw.Draw(L); y = 1760 - 4 * 230 - 40
    d.polygon([(1250, y), (1920, y - 380), (2590, y)], fill=(214, 190, 140, 255), outline=INK + (255,), width=6); d.line([(1920, y - 380), (1920, y)], fill=INK + (255,), width=4)
    G.add(L, [0.55, 0.68])
    G.add(text_layer([((2640, 1300), 'granite beams', 56, ITA, INK, 'lm'), ((2640, 1200), 'about 25 to 80 tonnes each', 50, ITA, INK, 'lm'),
                      ((2640, y - 200), 'pointed limestone roof', 56, ITA, INK, 'lm')]), [0.65, 0.8])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_logbook(G):
    base = plan_base(G, 'THE LOGBOOK', 'one month; a grid of days; schematic')
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([500, 500, 3340, 1950], fill=(222, 204, 160, 255), outline=INK + (255,), width=6)
    for k in range(1, 15): x = 500 + k * 2840 / 15; d.line([(x, 500), (x, 1950)], fill=INK + (180,), width=3)
    d.line([(500, 700), (3340, 700)], fill=INK + (255,), width=4); d.line([(500, 1325), (3340, 1325)], fill=INK + (255,), width=5)
    G.add(L, [0.05, 0.25])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(15):
        x0 = 500 + k * 2840 / 15 + 30
        for j in range(6): d.line([(x0, 780 + j * 85), (x0 + 120, 780 + j * 85)], fill=(60, 45, 35, 200), width=8)
    G.add(L, [0.3, 0.5])
    G.add(text_layer([((1920, 430), 'day 1 · day 2 · day 3 …', 56, ITA, INK, 'mm'), ((1920, 2040), 'short entries in hieratic: where the crew went, what it carried', 52, ITA, INK, 'mm')]), [0.5, 0.65])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_journey(G):
    base = plan_base(G, "THE STONE'S JOURNEY", 'schematic')
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([0, 1500, 2300, 2160], fill=(90, 130, 170, 255)); d.polygon([(2300, 1500), (3840, 900), (3840, 2160), (2300, 2160)], fill=(206, 186, 146, 255))
    d.line([(2300, 1500), (3840, 900)], fill=INK + (255,), width=6); G.add(L, [0.0, 0.1])
    L = G.layer(); d = ImageDraw.Draw(L); tri(d, 3500, 260, 380, base_y=1030); G.add(L, [0.05, 0.15])
    L = G.layer(); d = ImageDraw.Draw(L); d.polygon([(500, 1440), (1300, 1440), (1200, 1520), (600, 1520)], fill=(140, 100, 60, 255), outline=INK + (255,), width=5)
    d.rectangle([800, 1330, 1000, 1440], fill=(236, 228, 210, 255), outline=INK + (255,), width=4); G.add(L, [0.15, 0.3])
    G.add(text_layer([((900, 1660), 'by boat', 60, ITA, (240, 240, 240), 'mm')]), [0.25, 0.35])
    L = G.layer(); d = ImageDraw.Draw(L); sx, sy = 2900, 1270
    d.polygon([(sx - 120, sy), (sx + 120, sy - 46), (sx + 130, sy - 10), (sx - 110, sy + 36)], fill=(140, 100, 60, 255)); d.rectangle([sx - 70, sy - 150, sx + 70, sy - 20], fill=(236, 228, 210, 255), outline=INK + (255,), width=4)
    G.add(L, [0.45, 0.6]); G.add(text_layer([((2850, 1450), 'by sledge, up a prepared track', 56, ITA, INK, 'mm')]), [0.55, 0.68])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def ramp_base(G, ttl, sub):
    base = plan_base(G, ttl, sub); ground(G)
    L = G.layer(); d = ImageDraw.Draw(L); tri(d, 1700, 900, 1150); G.add(L, [0.05, 0.15]); return base

def d_ramp_straight(G):
    base = ramp_base(G, 'THEORY 1: A STRAIGHT RAMP', 'schematic')
    for k, h in enumerate((350, 700, 1000)):
        L = G.layer(); d = ImageDraw.Draw(L); x0 = 1700 + 900 - h * 900 / 1150
        d.polygon([(x0, GL - h), (x0 + 2.2 * h, GL), (x0, GL)], fill=(170, 140, 100, 230), outline=INK + (255,), width=5)
        G.add(L, [0.15 + 0.2 * k, 0.3 + 0.2 * k])
    G.add(text_layer([((3200, 900), 'as the pyramid rises,', 56, ITA, INK, 'mm'), ((3200, 1000), 'the ramp must grow longer', 56, ITA, INK, 'mm')]), [0.75, 0.88])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_ramp_spiral(G):
    base = ramp_base(G, 'THEORY 2: A SPIRAL RAMP', 'schematic')
    L = G.layer(); d = ImageDraw.Draw(L)
    edge = lambda y: 900 * (y - (GL - 1150)) / 1150   # half-width of the face at height y
    ys = [GL - 50, GL - 330, GL - 600, GL - 820, GL - 980]
    pts = [(1700 + (edge(y) - 95) * (-1 if k % 2 else 1), y) for k, y in enumerate(ys)]   # kept inside the outline
    for a, b in zip(pts[:-1], pts[1:]): d.line([a, b], fill=(150, 100, 60, 255), width=36)
    G.add(L, [0.2, 0.6])
    G.add(text_layer([((3200, 950), 'a ramp wrapped around the faces', 56, ITA, INK, 'mm'), ((3200, 1050), 'hides the corners and edges', 52, ITA, INK, 'mm')]), [0.65, 0.8])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_ramp_internal(G):
    base = ramp_base(G, 'THEORY 3: AN INTERNAL RAMP', 'proposed by Jean-Pierre Houdin; unproven; schematic')
    L = G.layer(); d = ImageDraw.Draw(L)
    edge = lambda y: 900 * (y - (GL - 1150)) / 1150   # half-width of the pyramid at height y
    pts = [(1700 + 0.7 * edge(y) * (-1 if k % 2 == 0 else 1), y) for k, y in enumerate([GL - 110, GL - 400, GL - 660, GL - 860])]   # inside the outline
    for a, b in zip(pts[:-1], pts[1:]): d.line([a, b], fill=(110, 80, 50, 255), width=26)
    G.add(L, [0.2, 0.55])
    G.add(text_layer([((3200, 950), 'a tunnel-ramp inside the pyramid,', 54, ITA, INK, 'mm'), ((3200, 1050), 'zig-zagging upward', 54, ITA, INK, 'mm')]), [0.6, 0.75])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_hatnub(G):
    base = plan_base(G, 'THE HATNUB RAMP', 'a quarry ramp from Khufu\'s reign; schematic')
    L = G.layer(); d = ImageDraw.Draw(L)
    d.polygon([(700, 1900), (3100, 700), (3300, 900), (900, 2100)], fill=(214, 196, 150, 255), outline=INK + (255,), width=6)
    d.polygon([(500, 1800), (2900, 600), (3100, 700), (700, 1900)], fill=(190, 168, 128, 255), outline=INK + (255,), width=4)
    d.polygon([(900, 2100), (3300, 900), (3500, 1000), (1100, 2160)], fill=(190, 168, 128, 255), outline=INK + (255,), width=4)
    for k in range(14):
        t = k / 13; x = 600 + t * 2400; y = 1850 - t * 1200; d.line([(x - 20, y - 30), (x + 60, y + 30)], fill=INK + (200,), width=4)
        x2 = 1000 + t * 2400; y2 = 2130 - t * 1200; d.line([(x2 - 20, y2 - 30), (x2 + 60, y2 + 30)], fill=INK + (200,), width=4)
    G.add(L, [0.05, 0.25])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(5):
        t = 0.15 + k * 0.17; x = 600 + t * 2400; y = 1850 - t * 1200; d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(110, 80, 50, 255), outline=INK + (255,), width=3)
    G.add(L, [0.3, 0.45])
    G.add(text_layer([((2900, 1650), 'central ramp', 58, ITA, INK, 'mm'), ((1100, 1250), 'stairs with post holes', 56, ITA, INK, 'mm')]), [0.4, 0.55])
    L = G.layer(); d = ImageDraw.Draw(L); bx, by = 1900, 1500
    d.rectangle([bx - 90, by - 70, bx + 90, by + 40], fill=(236, 228, 210, 255), outline=INK + (255,), width=5)
    d.line([(bx + 90, by - 20), (600 + 0.83 * 2400, 1850 - 0.83 * 1200)], fill=WARM + (255,), width=6)
    G.add(L, [0.55, 0.7]); G.add(text_layer([((2000, 560), 'ropes around wooden posts', 58, ITA, WARM, 'mm')]), [0.65, 0.78])
    G.focus = None; G.zoom = 1.03; finish(G, base)

SGL, SS = 1640, 1250 / 146          # section ground line and pixels per metre (whole pyramid fits)
def SX(m): return 1920 + m * SS
def SY(m): return SGL - m * SS

def pyr_section(G, a=(0.05, 0.15)):
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([0, SGL, W, H], fill=(206, 186, 146, 255)); d.line([(0, SGL), (W, SGL)], fill=INK + (255,), width=6); G.add(L, [0.0, 0.08])
    L = G.layer(); d = ImageDraw.Draw(L); d.polygon([(SX(-115), SGL), (1920, SY(146)), (SX(115), SGL)], fill=(222, 204, 160, 255), outline=INK + (255,), width=6); G.add(L, list(a))

def lead(d, p, q, col=INK): d.line([p, q], fill=col + (200,), width=3)

def d_section(G):
    base = plan_base(G, 'INSIDE THE GREAT PYRAMID', 'north on the left; schematic')
    pyr_section(G); C = (60, 45, 35, 255)
    ent, bend, sub = (SX(-100), SY(17)), (SX(-12), SY(-28)), (SX(-3), SY(-30))
    L = G.layer(); d = ImageDraw.Draw(L); d.line([ent, bend], fill=C, width=12); d.rectangle([SX(-12), SY(-26), SX(4), SY(-33)], fill=C); G.add(L, [0.12, 0.25])
    asc0, asc1 = (SX(-82), SY(8)), (SX(-50), SY(21.5))
    gal1 = (SX(-4), SY(43))
    L = G.layer(); d = ImageDraw.Draw(L); d.line([asc0, asc1], fill=C, width=12); d.line([(asc1[0], asc1[1] - 6), (SX(-1), SY(21.5) - 6)], fill=C, width=8)
    d.rectangle([SX(-3), SY(25), SX(3), SY(19)], fill=C); G.add(L, [0.25, 0.38])
    L = G.layer(); d = ImageDraw.Draw(L); d.polygon([asc1, (asc1[0], asc1[1] - 70), (gal1[0], gal1[1] - 70), gal1], fill=C); G.add(L, [0.38, 0.5])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([SX(-4), SY(48), SX(8), SY(42)], fill=(196, 150, 150, 255), outline=INK + (255,), width=4); G.add(L, [0.5, 0.6])
    L = G.layer(); d = ImageDraw.Draw(L)
    for (p, q) in (((SX(-100) - 10, SY(17)), (900, 1020)), (((asc0[0] + asc1[0]) / 2, (asc0[1] + asc1[1]) / 2), (900, 1240)),
                   ((SX(-30), SY(30)), (1000, 760)), ((SX(-45), SY(-5)), (900, 1500)),
                   ((SX(4), SY(45)), (3150, 760)), ((SX(3), SY(22)), (3150, 1180)), ((SX(4), SY(-30)), (3150, 1830))):
        lead(d, p, q)
    G.add(L, [0.6, 0.7])
    G.add(text_layer([((880, 1020), 'original entrance', 54, ITA, INK, 'rm'), ((880, 1240), 'ascending passage', 54, ITA, INK, 'rm'),
                      ((980, 760), 'Grand Gallery', 56, ITA, INK, 'rm'), ((880, 1500), 'descending passage', 54, ITA, INK, 'rm'),
                      ((3170, 760), "King's Chamber", 54, ITA, INK, 'lm'), ((3170, 1180), "Queen's Chamber", 54, ITA, INK, 'lm'),
                      ((3170, 1830), 'unfinished chamber', 54, ITA, INK, 'lm'), ((3170, 1900), 'in the bedrock', 48, ITA, INK, 'lm')]), [0.62, 0.78])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_workforce(G):
    base = plan_base(G, 'WHO BUILT THE PYRAMID', 'schematic')
    L = G.layer(); d = ImageDraw.Draw(L)
    for k, (r, col) in enumerate(((720, (214, 196, 150)), (480, (196, 168, 120)), (250, (170, 130, 90)))):
        d.ellipse([1920 - r * 1.6, 1180 - r, 1920 + r * 1.6, 1180 + r], fill=col + (255,), outline=INK + (255,), width=5)
    G.add(L, [0.05, 0.3])
    G.add(text_layer([((1920, 1180), 'skilled craftsmen', 58, CAP, (236, 224, 196), 'mm'), ((1920, 820), 'rotating work crews', 56, ITA, INK, 'mm'),
                      ((1920, 580), 'farmers, bakers, brewers, boatmen, scribes', 54, ITA, INK, 'mm')]), [0.3, 0.5])
    G.add(text_layer([((1920, 2050), 'modern estimates: about 20,000 to 30,000 people in all', 56, ITA, INK, 'mm')]), [0.55, 0.7])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_arith(G):
    base = plan_base(G, 'THE ARITHMETIC', 'rough; schematic')
    G.add(text_layer([((1920, 700), 'about 2,300,000 blocks', 80, CAP, INK, 'mm')]), [0.05, 0.2])
    G.add(text_layer([((1920, 950), '÷ about 20 years', 72, CAP, INK, 'mm')]), [0.2, 0.35])
    G.add(text_layer([((1920, 1200), '÷ 365 days', 72, CAP, INK, 'mm')]), [0.35, 0.5])
    L = G.layer(); d = ImageDraw.Draw(L); d.line([(1300, 1330), (2540, 1330)], fill=INK + (255,), width=6); G.add(L, [0.5, 0.55])
    G.add(text_layer([((1920, 1500), '≈ 300 blocks a day', 86, CAP, WARM, 'mm'), ((1920, 1700), 'if work went on every day of the year', 54, ITA, INK, 'mm')]), [0.55, 0.7])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_muon(G):
    base = plan_base(G, 'MUON IMAGING', 'schematic')
    pyr_section(G)
    L = G.layer(); d = ImageDraw.Draw(L); d.ellipse([SX(-14), SY(60) - 60, SX(14), SY(60) + 60], fill=(236, 228, 210, 255), outline=INK + (255,), width=4); G.add(L, [0.1, 0.2])
    G.add(text_layer([((1920, SY(60) - 110), 'empty space', 52, ITA, INK, 'mm')]), [0.15, 0.25])
    L = G.layer(); d = ImageDraw.Draw(L)
    for k in range(20):
        x = 500 + k * 150; d.line([(x, 420), (x + 260, SGL - 20)], fill=(70, 110, 160, 200), width=4)
    G.add(L, [0.25, 0.45])
    G.add(text_layer([((3300, 480), 'muons from cosmic rays', 56, ITA, (50, 80, 120), 'mm')]), [0.3, 0.42])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([SX(-6), SY(22) - 30, SX(6), SY(22) + 30], fill=(60, 45, 35, 255)); lead(d, (SX(6), SY(22)), (2950, 1500)); G.add(L, [0.45, 0.55])
    G.add(text_layer([((2970, 1500), 'detector inside the pyramid', 52, ITA, INK, 'lm'), ((1920, 1900), 'more muons arrive through empty space than through stone', 54, ITA, INK, 'mm')]), [0.55, 0.7])
    G.focus = None; G.zoom = 1.03; finish(G, base)

def d_voids(G):
    base = plan_base(G, 'THE NEW SPACES', 'ScanPyramids; positions approximate; schematic')
    pyr_section(G); C = (60, 45, 35, 255)
    asc1, gal1 = (SX(-50), SY(21.5)), (SX(-4), SY(43))
    L = G.layer(); d = ImageDraw.Draw(L); d.polygon([asc1, (asc1[0], asc1[1] - 70), (gal1[0], gal1[1] - 70), gal1], fill=C)
    d.rectangle([SX(-4), SY(48), SX(8), SY(42)], fill=(196, 150, 150, 255), outline=INK + (255,), width=4); G.add(L, [0.08, 0.2])
    L = G.layer(); d = ImageDraw.Draw(L)
    d.polygon([(SX(-46), SY(36)), (SX(-6), SY(58)), (SX(-6), SY(64)), (SX(-46), SY(42))], fill=(200, 60, 40, 170), outline=(125, 40, 25, 255), width=4)
    lead(d, (SX(-6), SY(62)), (3150, 600)); G.add(L, [0.25, 0.4])
    G.add(text_layer([((3170, 600), 'the Big Void (2017)', 58, ITA, WARM, 'lm'), ((3170, 680), 'at least 30 m long', 52, ITA, WARM, 'lm')]), [0.35, 0.5])
    L = G.layer(); d = ImageDraw.Draw(L); d.rectangle([SX(-95), SY(23) - 16, SX(-86), SY(23) + 16], fill=(200, 60, 40, 230)); lead(d, (SX(-96), SY(23)), (1000, 900)); G.add(L, [0.55, 0.65])
    G.add(text_layer([((980, 900), 'corridor behind the north face', 52, ITA, WARM, 'rm'), ((980, 975), '(2023), about 9 m', 50, ITA, WARM, 'rm'),
                      ((3170, 1180), 'Grand Gallery and', 50, ITA, INK, 'lm'), ((3170, 1250), "King's Chamber (known)", 50, ITA, INK, 'lm')]), [0.6, 0.75])
    L = G.layer(); d = ImageDraw.Draw(L); lead(d, ((asc1[0] + gal1[0]) / 2, (asc1[1] + gal1[1]) / 2), (3150, 1215)); G.add(L, [0.6, 0.7])
    G.focus = None; G.zoom = 1.03; finish(G, base)

GFX_BY_DESC = {
    "The Great Pyramid's size": d_size, 'Map of the Egyptian pyramid fields': m_fields, 'The change of angle in the Bent Pyramid': d_bent,
    'Map of Giza: the plateau on the west bank': m_giza_region, "The pyramid's base": d_base, 'Finding north with a shadow': d_shadow,
    'A pyramid complex': d_complex, 'Map of the Giza plateau': p_quarry, 'Cutting a block': d_cut, 'Map of Egypt: Giza, Tura and Aswan': m_egypt_tura,
    'Sawing granite': d_saw, 'Map: Aswan to Giza': m_aswan, "Section of the King's Chamber": d_relieving, 'Map of Egypt: Giza, Wadi al-Jarf': m_jarf,
    'Map: the crossing from Wadi al-Jarf': m_mines, 'How the logbook is laid out': d_logbook, "Map: Merer's route": m_merer,
    'Map: the Nile today': m_nile_today, 'Map: the former Khufu branch': p_branch, "The stone's journey": d_journey,
    'Theory 1: a straight ramp': d_ramp_straight, 'Theory 2: a ramp spiralling': d_ramp_spiral, 'Theory 3: an internal ramp': d_ramp_internal,
    'The Hatnub ramp': d_hatnub, 'Cross-section of the Great Pyramid': d_section, "Map of Giza: the workers' town": p_town_map,
    "Plan of the workers' town": p_town, 'Who built the pyramid': d_workforce, 'The arithmetic': d_arith, 'How muon imaging works': d_muon,
    'Cross-section showing the Big Void': d_voids}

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
