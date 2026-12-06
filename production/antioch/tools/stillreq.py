"""Build Higgsfield Soul Cinema requests for every missing still in the script: build/stillreq.json"""
import re, glob, os, json
ERA = {'01': 'Roman Syria, 2nd century AD', '02': 'Roman Empire, AD 114-115', '03': 'Roman Antioch, 2nd century AD', '04': 'late Roman Antioch, 4th century AD',
       '05': 'eastern Roman Antioch, 6th century AD', '06': 'eastern Roman Antioch, AD 526', '07': 'eastern Roman Antioch, AD 528', '08': 'AD 540, Sasanian Persia and Roman Syria',
       '09': 'eastern Mediterranean, 6th century AD', '10': 'Syria during the First Crusade, AD 1097-1098', '11': 'Syria, 13th century AD', '12': 'present day'}
SUF = ('Photorealistic cinematic film still, natural light, historically accurate clothing, armour and architecture for the period. '
       'No text, no lettering, no modern objects, no electric lights.')
OVR = {'s_layers': 'present day, archaeological cut-away view', 's_silpius_modern': 'present day', 's_antakya1800s': 'Ottoman Syria, early 19th century'}
reqs = []
for f in sorted(glob.glob('script/*.md')):
    ch = os.path.basename(f)[:2]
    for line in open(f):
        m = re.search(r'\| ([^|]*?)\s*\{src: build/gen/(s_[\w]+)\.png\}', line)
        if not m or (os.path.exists(f'build/gen/{m.group(2)}.png') and not os.path.exists(f'build/placeholders/{m.group(2)}.png')) or any(r['name'] == m.group(2) for r in reqs): continue
        desc = re.sub(r'\{[^}]*\}', '', m.group(1)).strip()
        era = OVR.get(m.group(2), ERA.get(ch, '')); suf = SUF if era != 'present day' else 'Photorealistic cinematic photograph. No text, no lettering.'
        reqs.append({'name': m.group(2), 'prompt': f"{desc}. Setting: {era}. {suf}"})
json.dump(reqs, open('build/stillreq.json', 'w'), indent=1)
print(len(reqs))
