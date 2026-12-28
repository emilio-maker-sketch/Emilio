"""Build topic pools of CC0 images from The Met Open Access (and Art Institute of Chicago).

Output: build/images/museum/<topic>/<id>.jpg and build/images/museum.json {topic: [records]}
"""
import json, os, sys, time, re
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'images', 'museum')
DB = os.path.join(ROOT, 'build', 'images', 'museum.json')
S = requests.Session(); S.headers['User-Agent'] = 'DocumentaryResearchBot/1.0 (educational video production)'

TOPICS = {
    'pp_photos': ['Pompeii photograph', 'Pompeii', 'Sommer Pompeii', 'Pompei', 'Herculaneum', 'Ercolano', 'Vesuvius photograph', 'Naples photograph', 'Bay of Naples', 'Pompeii cast', 'Pompeii street', 'Pompeii forum', 'Pompeii amphitheater', 'Pompeii bakery'],
    'pp_eruption': ['Vesuvius', 'Vesuvius eruption', 'eruption of Vesuvius', 'volcano', 'Volaire', 'Last Days of Pompeii', 'Pliny', 'erupting volcano', 'Mount Vesuvius'],
    'pp_fresco': ['Boscoreale', 'Pompeian wall painting', 'Roman wall painting', 'fresco Boscoreale', 'Boscotrecase', 'Roman fresco', 'Villa of P. Fannius Synistor', 'Agrippa Postumus villa'],
    'pp_objects': ['Roman bread stamp', 'Roman oil lamp', 'Roman gold bracelet', 'Roman gold jewelry', 'Roman bronze statuette', 'Roman glass', 'Roman mosaic', 'Roman coin Titus', 'Titus aureus', 'Vespasian coin', 'Roman amphora', 'Roman writing tablet', 'stylus Roman', 'Roman surgical instruments', 'Roman key', 'Roman dice', 'Roman portrait bust'],
    'pp_mood': ['ruins Pompeii engraving', 'Piranesi Pompeii', 'Hackert', 'Naples bay painting', 'Roman warship', 'Roman galley', 'storm at sea night', 'ash', 'darkness', 'Capri', 'Misenum', 'Stabiae', 'Roman villa'],
}
MAX_PER_TERM = 12

def met_search(term):
    r = S.get('https://collectionapi.metmuseum.org/public/collection/v1.1/search',
              params={'q': term, 'hasImages': 'true', 'limit': 60}, timeout=40)
    return (r.json().get('objectIDs') or []) if r.status_code == 200 else []

def met_obj(oid):
    for i in range(4):
        r = S.get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}', timeout=40)
        if r.status_code == 200: return r.json()
        time.sleep(2 * (i + 1))
    return {}

def main():
    db = json.load(open(DB)) if os.path.exists(DB) else {}
    seen = {r['id'] for t in db.values() for r in t}
    topics = sys.argv[1:] or list(TOPICS)
    for topic in topics:
        os.makedirs(os.path.join(OUT, topic), exist_ok=True)
        recs = db.get(topic, [])
        for term in TOPICS[topic]:
            n = 0
            for oid in met_search(term):
                if n >= MAX_PER_TERM: break
                key = f'met{oid}'
                if key in seen: continue
                o = met_obj(oid)
                if not o.get('isPublicDomain') or not o.get('primaryImage'): continue
                path = os.path.join(OUT, topic, f'{key}.jpg')
                try:
                    b = S.get(o['primaryImage'], timeout=120)
                    if b.status_code != 200 or len(b.content) < 30000: continue
                    open(path, 'wb').write(b.content)
                    from PIL import Image; Image.MAX_IMAGE_PIXELS = None
                    im = Image.open(path).convert('RGB'); im.thumbnail((2400, 2400)); im.save(path, quality=88)
                except Exception:
                    continue
                rec = {'id': key, 'file': f'museum/{topic}/{key}.jpg', 'term': term, 'title': o.get('title', ''),
                       'date': o.get('objectDate', ''), 'culture': o.get('culture', ''), 'period': o.get('period', ''),
                       'artist': o.get('artistDisplayName', ''), 'medium': o.get('medium', '')[:80],
                       'source': 'The Metropolitan Museum of Art', 'license': 'CC0 (Met Open Access)', 'page': o.get('objectURL', '')}
                recs.append(rec); seen.add(key); n += 1
                time.sleep(0.15)
            print(f'{topic:16s} {term:30s} +{n}', flush=True)
            db[topic] = recs
            json.dump(db, open(DB, 'w'), indent=1)
    print('TOTAL', sum(len(v) for v in db.values()))

if __name__ == '__main__':
    main()
