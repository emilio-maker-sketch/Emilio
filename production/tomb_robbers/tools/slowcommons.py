"""Polite Commons client: one request at a time, long gaps, long back-off on HTTP 429 (respects Wikimedia rate limits).
Usage: slowcommons.py jobs.json  (jobs: [["search", query] | ["get", shot, "File title"]]) -> build/photos/*, build/slow_search.json"""
import sys, json, time, os, urllib.parse, requests
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(R, 'build', 'photos')
UA = {'User-Agent': 'AncientWorldFilesBot/1.0 (documentary research; low volume)'}
API = 'https://commons.wikimedia.org/w/api.php'
def req(url, params=None):
    for i in range(8):
        r = requests.get(url, params=params, headers=UA, timeout=90)
        if r.status_code == 429: print('429, waiting', 600 * (i + 1), flush=True); time.sleep(600 * (i + 1)); continue
        return r
    return None
out_f = os.path.join(R, 'build', 'slow_search.json'); out = json.load(open(out_f)) if os.path.exists(out_f) else {}
cr_f = os.path.join(P, 'credits.json'); cr = json.load(open(cr_f)) if os.path.exists(cr_f) else {}
for job in json.load(open(sys.argv[1])):
    if job[0] == 'search':
        if job[1] in out: continue
        r = req(API, {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': job[1] + ' filetype:bitmap',
                      'gsrlimit': 10, 'prop': 'imageinfo', 'iiprop': 'size|extmetadata', 'iiextmetadatafilter': 'LicenseShortName|Artist'})
        try:
            pages = sorted(r.json()['query']['pages'].values(), key=lambda p: p.get('index', 99))
            out[job[1]] = [[p['title'], p['imageinfo'][0]['width'], p['imageinfo'][0]['height'],
                            p['imageinfo'][0].get('extmetadata', {}).get('LicenseShortName', {}).get('value', ''),
                            p['imageinfo'][0].get('extmetadata', {}).get('Artist', {}).get('value', '')[:200]] for p in pages]
        except Exception as e: out[job[1]] = ['ERR ' + str(e)[:80]]
        json.dump(out, open(out_f, 'w'), indent=1); print('search', job[1], len(out[job[1]]), flush=True)
    else:
        _, shot, title = job; dst = os.path.join(P, shot + '.jpg')
        if os.path.exists(dst): continue
        r = req('https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(title.replace('File:', '').replace(' ', '_')), {'width': 1920})
        if r is not None and r.ok and r.headers.get('content-type', '').startswith('image/'):
            open(dst, 'wb').write(r.content); cr[shot] = {'title': title, 'page': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(title.replace(' ', '_'))}
            json.dump(cr, open(cr_f, 'w'), indent=1); print('got', shot, len(r.content), flush=True)
        else: print('FAIL', shot, r.status_code if r is not None else None, flush=True)
    time.sleep(75)
print('SLOW_DONE', flush=True)
