import json, os, subprocess, requests, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
Q = {"mask":"Tutankhamun mask","mask2":"Tutankhamun golden mask","egypt_museum":"Egyptian Museum Cairo","valley":"Valley of the Kings","valley2":"Valley of the Kings Luxor tomb",
"tomb_inside":"Egyptian tomb painting Luxor","karnak":"Karnak temple","deir":"Hatshepsut temple","luxor":"Luxor temple","nefertiti":"Nefertiti bust","akhenaten":"Akhenaten statue",
"hieroglyphs":"hieroglyphs wall","abydos":"Abydos temple","hattusa":"Hattusa","nile":"Nile Luxor sunset","desert_cliffs":"Theban hills desert","mummy":"Egyptian mummy museum",
"colossi":"Colossi of Memnon","anubis":"Anubis statue","sarcophagus":"Egyptian sarcophagus gold","gem":"Grand Egyptian Museum","tut_statue":"Tutankhamun statue","ramesseum":"Ramesseum",
"amarna":"Amarna Egypt","alexandria":"Alexandria Egypt sea","papyrus":"papyrus Egypt","cairo_night":"Cairo night old","lab":"laboratory DNA","ct":"CT scanner"}
for k, q in Q.items():
    mf = f'build/px/{k}.json'
    if os.path.exists(mf): continue
    open('_px.json', 'w').write(json.dumps({"query": q, "limit": 12, "max_cost_usd": "0.10"}))
    out = subprocess.run(['composio', 'execute', 'GETANYAPI_PEXELS_SEARCH_PHOTOS', '-d', '@_px.json'], capture_output=True, text=True).stdout
    try: ph = json.loads(out)['data']['output']['data']['photos']
    except Exception: print(k, 'ERR', out[:200]); continue
    os.makedirs(f'build/px/{k}', exist_ok=True)
    for p in ph:
        r = requests.get(p['imageMedium'], timeout=60)
        if r.ok: open(f"build/px/{k}/{p['id']}.jpg", 'wb').write(r.content)
    json.dump(ph, open(mf, 'w'), indent=1); print(k, len(ph), flush=True)
os.remove('_px.json')
