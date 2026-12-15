"""Painted relief map texture for the 3D map table (equirectangular x cos(lat0)).
Writes world/tex/map.jpg and world/tex/map.json (bounds, so the page can place lon/lat points)."""
import os, sys, json, math, numpy as np, cv2
from PIL import Image, ImageDraw
T = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'carthage_anim', 'tools'))
sys.path.insert(0, T)
import maps as M
GEO = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'geo')
LON0, LON1, LAT0, LAT1 = -4.0, 40.0, 28.0, 58.5
COS = math.cos(math.radians((LAT0 + LAT1) / 2))
W = 3072; S = W / ((LON1 - LON0) * COS); H = int(round((LAT1 - LAT0) * S))
P = lambda lon, lat: ((lon - LON0) * COS * S, (LAT1 - lat) * S)
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
for ring in M.land():
    pts = [P(x, y) for x, y in ring]
    if all(p[0] < -400 or p[0] > W + 400 for p in pts) or all(p[1] < -400 or p[1] > H + 400 for p in pts): continue
    d.polygon(pts, fill=255)
m = cv2.GaussianBlur(np.asarray(mask, np.float32) / 255, (0, 0), 1.0)
xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)
lon = LON0 + xs / (COS * S); lat = LAT1 - ys / S
sr = cv2.cvtColor(cv2.imread(os.path.join(GEO, 'shadedrelief.jpg')), cv2.COLOR_BGR2RGB)
mx, my = np.meshgrid((lon + 180) * 30, (90 - lat) * 30)
rel = cv2.remap(sr, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
rel = cv2.GaussianBlur(rel, (0, 0), 1.5)
lum = rel @ np.array([0.3, 0.55, 0.15], np.float32)
shade = lum / (cv2.GaussianBlur(lum, (0, 0), 90) + 1)
arid = np.clip((rel[..., 0] - rel[..., 1] * 0.92) / 40 + 0.3, 0, 1)
green = np.array([150, 160, 104], np.float32); ochre = np.array([214, 182, 128], np.float32)
land = (green * (1 - arid[..., None]) + ochre * arid[..., None]) * np.clip(0.78 + 0.35 * (shade - 1) + 0.22, 0.6, 1.2)[..., None]
dist = cv2.distanceTransform((m < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
sea = np.array([34, 86, 98], np.float32) * (1 - 0.3 * np.exp(-dist / 30))[..., None] + np.array([88, 150, 146], np.float32) * 0.3 * np.exp(-dist / 30)[..., None]
img = sea * (1 - m[..., None]) + land * m[..., None]
ink = cv2.GaussianBlur(cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 0.8)
img = img * (1 - 0.8 * ink[..., None]) + np.array([46, 34, 26], np.float32) * 0.8 * ink[..., None]
rng = np.random.default_rng(7); grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6)
img = img * (1 + 0.04 * grain[..., None])
img8 = img.clip(0, 255).astype(np.uint8)
g = json.load(open(os.path.join(GEO, 'ne_10m_rivers_lake_centerlines.geojson')))
for f in g['features']:
    if (f['properties'].get('name') or '') not in ('Danube', 'Elbe', 'Oder', 'Rhine', 'Nile', 'Vistula', 'Vltava', 'Morava', 'Peene'): continue
    geo = f['geometry']; lines = [geo['coordinates']] if geo['type'] == 'LineString' else geo['coordinates']
    for ln in lines:
        cv2.polylines(img8, [np.array([P(x, y) for x, y in ln], np.int32)], False, (70, 128, 140), 4, cv2.LINE_AA)
out = os.path.join(os.path.dirname(__file__), '..', 'world', 'tex')
Image.fromarray(img8).save(os.path.join(out, 'map.jpg'), quality=90)
json.dump({'lon0': LON0, 'lon1': LON1, 'lat0': LAT0, 'lat1': LAT1, 'cos': COS, 'w': W, 'h': H}, open(os.path.join(out, 'map.json'), 'w'))
print(W, H)
