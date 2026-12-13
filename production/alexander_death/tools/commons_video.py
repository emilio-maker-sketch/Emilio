"""Free moving footage from Wikimedia Commons (CC / public domain videos), with credit recorded.

  python3 tools/commons_video.py search "query"          # list video candidates (duration, size, licence)
  python3 tools/commons_video.py get NAME "query" N       # download candidate N (1080p/720p transcode) to build/footage/NAME.webm
"""
import os, re, sys, json, time, html, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'footage')
UA = {'User-Agent': 'DocumentaryResearch/1.1 (educational documentary; curl-compatible)'}
OK = re.compile(r'(public domain|^pd|cc0|cc by|cc-by|attribution)', re.I); BAD = re.compile(r'(\bnc\b|-nc|\bnd\b|-nd)', re.I)
def clean(s): return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
def search(q, n=20):
    for i in range(5):
        r = requests.get('https://commons.wikimedia.org/w/api.php', headers=UA, timeout=40, params={
            'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': f'{q} filetype:video',
            'gsrlimit': n, 'prop': 'imageinfo|videoinfo', 'viprop': 'url|size|extmetadata|derivatives', 'iiprop': 'url|size|extmetadata'})
        if r.status_code == 200:
            try: data = r.json(); break
            except ValueError: pass
        time.sleep(5 * (i + 1))
    out = []
    for p in sorted(data.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99)):
        vi = (p.get('videoinfo') or p.get('imageinfo') or [{}])[0]; m = vi.get('extmetadata', {})
        lic = clean(m.get('LicenseShortName', {}).get('value', ''))
        if not OK.search(lic) or BAD.search(lic): continue
        ders = vi.get('derivatives', [])
        best = None
        for d in ders:
            if d.get('transcodekey', '').endswith(('1080p.vp9.webm', '720p.vp9.webm', '1080p.webm', '720p.webm')):
                if best is None or int(d.get('height', 0)) > int(best.get('height', 0)): best = d
        out.append({'title': p['title'], 'w': vi.get('width'), 'h': vi.get('height'), 'dur': round(float(vi.get('duration') or m.get('Duration', {}).get('value') or 0), 1),
                    'license': lic, 'artist': clean(m.get('Artist', {}).get('value', ''))[:120], 'url': (best or {}).get('src') or vi.get('url'), 'page': vi.get('descriptionurl')})
    return out
def main():
    if sys.argv[1] == 'search':
        for i, c in enumerate(search(sys.argv[2])): print(i, f"{c['w']}x{c['h']}", f"{c['dur']}s", c['license'], '|', c['title'][5:95])
    else:
        name, q, n = sys.argv[2], sys.argv[3], int(sys.argv[4]); c = search(q)[n]; os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + '.webm')
        for i in range(5):
            r = requests.get(c['url'], headers=UA, timeout=300)
            if r.ok and len(r.content) > 10000: break
            time.sleep(30 * (i + 1))
        else: raise SystemExit(f'download failed {r.status_code}')
        open(path, 'wb').write(r.content)
        cf = os.path.join(OUT, 'credits.json'); cr = json.load(open(cf)) if os.path.exists(cf) else {}
        cr[name] = c; json.dump(cr, open(cf, 'w'), indent=1, ensure_ascii=False); print('saved', path, c['license'], c['title'], c['dur'], 's')
if __name__ == '__main__': main()
