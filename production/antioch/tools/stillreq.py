"""Build Higgsfield Soul Cinema requests for every missing still in the script: build/stillreq.json"""
import re, glob, os, json
ERA = {'01': 'Roman Syria, 2nd century AD', '02': 'Antioch, between the 2nd century BC and the 1st century AD', '03': 'Roman Empire, AD 114-115', '04': 'Roman Antioch, 2nd century AD',
       '05': 'late Roman Antioch, 4th century AD', '06': 'eastern Roman Antioch, 6th century AD', '07': 'eastern Roman Antioch, AD 526', '08': 'eastern Roman Antioch, AD 528',
       '09': 'AD 540, Sasanian Persia and Roman Syria', '10': 'eastern Mediterranean, 6th century AD', '11': 'Syria during the First Crusade, AD 1097-1098', '12': 'Syria, 13th century AD', '13': 'present day'}
SUF = ('Photorealistic cinematic film still, natural light, historically accurate clothing, armour and architecture for the period. '
       'No text, no lettering, no modern objects, no electric lights.')
OVR = {'s_layers': 'present day, archaeological cut-away view', 's_silpius_modern': 'present day', 's_antakya1800s': 'Ottoman Syria, early 19th century'}
FIX = {'s_silpius_dusk': 'Dusk over a Roman city of red-tiled roofs spread along a plain at the foot of a long, high, rocky mountain ridge (not a single peak) with a city wall climbing its slope, heavy ominous clouds above the ridge, 2nd century AD. No castles, no towers',
 's_armenia_march': 'A long column of Roman legionaries of the early 2nd century AD in segmented armour with rectangular red shields and eagle standards marching along a dirt road through a wide green mountain valley, baggage mules behind. No monuments, no columns, no civilians',
 's_officers': 'Roman army officers of the early 2nd century AD in red cloaks and muscled bronze cuirasses standing around a wooden table with a parchment map, in a simple courtyard of plastered walls and plain Doric columns. No arcades with windows, no monks',
 's_mother': 'Close view in a dark gap beneath fallen stones and timbers: a dusty Roman woman, her face turned away, cradling a small baby wrapped in cloth against her chest, a thin shaft of light falling on them',
 's_spring': 'At dawn a new spring of clear water welling up and flowing out from a crack in the ground at the foot of a mountain, forming a small stream across a field. Calm, natural, no explosion, no spray',
 's_antioch4c': 'Aerial view at golden hour of a late Roman city in Syria in the 4th century AD: long straight colonnaded avenues, red-tiled roofs, classical temples with pediments, and on an island in a wide river one large eight-sided church with a low gilded roof, a long rocky mountain ridge behind. Strictly classical Roman architecture: no onion domes, no spires, no towers, no minarets, no boats',
 's_golden_church': 'Interior of a large eight-sided late Roman church of the 4th century AD: marble columns in two storeys, gold mosaic on the upper walls, a timber roof, bronze oil lamps hanging on chains, daylight from high windows. No chandeliers with candles, no icons, no pews'}
reqs = []
for f in sorted(glob.glob('script/*.md')):
    ch = os.path.basename(f)[:2]
    for line in open(f):
        m = re.search(r'\| ([^|]*?)\s*\{src: build/gen/(s_[\w]+)\.png\}', line)
        if not m or (os.path.exists(f'build/gen/{m.group(2)}.png') and not os.path.exists(f'build/placeholders/{m.group(2)}.png')) or any(r['name'] == m.group(2) for r in reqs): continue
        desc = FIX.get(m.group(2)) or re.sub(r'\{[^}]*\}', '', m.group(1)).strip()
        era = OVR.get(m.group(2), ERA.get(ch, '')); suf = SUF if era != 'present day' else 'Photorealistic cinematic photograph. No text, no lettering.'
        reqs.append({'name': m.group(2), 'prompt': f"{desc}. Setting: {era}. {suf}"})
for f in sorted(glob.glob('script/*.md')):          # start frames for the AI clips still to make (image-to-video)
    ch = os.path.basename(f)[:2]
    for line in open(f):
        m = re.search(r'\| ([^|]*?)\s*\{src: build/motion/(c_[\w]+)\.mp4\}', line)
        if not m or not os.path.exists(f'build/placeholders/{m.group(2)}.mp4') or m.group(2) == 'c_rescue2023' or any(r['name'] == 'cs_' + m.group(2)[2:] for r in reqs): continue
        desc = re.sub(r'\{[^}]*\}', '', m.group(1)).strip()
        reqs.append({'name': 'cs_' + m.group(2)[2:], 'clip': m.group(2), 'motion': desc, 'prompt': f"{desc}. Setting: {ERA.get(ch, '')}. {SUF}"})
json.dump(reqs, open('build/stillreq.json', 'w'), indent=1)
print(len(reqs))
