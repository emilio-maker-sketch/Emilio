"""Helike upload package: description (chapters from the timeline, sources, reconstruction disclosure, music), pinned comment
with full photo credits for pictures on screen only, titles, tags, README. -> delivery/helike/"""
import json, os, re, glob
OUT = '/home/user/Emilio/delivery/helike'; os.makedirs(OUT, exist_ok=True)
t = json.load(open('build/timeline.json')); cred = json.load(open('build/photos/credits.json')); M = json.load(open('music.json'))
def ts(s): m, s = divmod(int(s), 60); h, m = divmod(m, 60); return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'
titles = {}
for f in sorted(glob.glob('script/*.md')):
    h = open(f).readline().strip('# \n'); titles[os.path.basename(f)[:-3]] = re.sub(r'^CHAPTER \d+:\s*', '', h).lower()
SMALL={'a','an','and','of','the','in','on','to','at','for','from','by','under','without'}
nice=lambda w: ' '.join(x if (i and x in SMALL) else '-'.join(p[:1].upper()+p[1:] for p in x.split('-')) for i,x in enumerate(w.split()))
titles={k:nice(v) for k,v in titles.items()}
chap = ['0:00 The City That Vanished in a Night'] + [f"{ts(x['start'])} {titles[x['chapter']]}" for x in t['items'] if x['type'] == 'card']
used = sorted({re.sub(r'.*/', '', x['src'])[:-4] for x in t['items'] if x['type'] == 'shot' and '/photos/' in (x.get('src') or '')})
desc = f'''In the winter of 373 BC, the Greek city of Helike, sacred to Poseidon, vanished in a single night. An earthquake shook it, the ground beneath it turned to liquid, and the sea came in. For more than two thousand years nobody could find it. When archaeologists finally did, it was not under the sea at all.

This is the story of Helike, the city that may have inspired Plato's Atlantis, and of the other cities the Mediterranean has swallowed: Pavlopetri, Thonis-Heracleion, Cleopatra's island of Antirhodos, the Roman pleasure town of Baiae, Herod's harbour at Caesarea, the sunken city of Kekova, Olous and the Stone Age village of Atlit Yam.

CHAPTERS
''' + '\n'.join(chap) + '''

SOURCES (main)
Ancient: Diodorus Siculus 15.48–49 · Strabo, Geography 1.3.18 and 8.7.2 · Pausanias 7.24–25 · Aelian, On Animals 11.19 · Seneca, Natural Questions 6–7 · Ovid, Metamorphoses 15 · Thucydides 3.89 · Plato, Timaeus and Critias · Herodotus 2.113–115 and 6.127 · Ammianus Marcellinus 26.10 · Suetonius, Caligula 19.
Modern: the Helike Project (D. Katsonopoulou, S. Soter) · F. Goddio, Thonis-Heracleion and Alexandria excavations · S. Stiros (2001, 2010) on the AD 365 earthquake · Pavlopetri Underwater Archaeology Project (Nottingham) · E. Galili on Atlit Yam. Full claim register on request.

ABOUT THE PICTURES
Scenes of ancient Helike, its people and its destruction, and scenes of the other cities as they once were, are artistic reconstructions created for this film (AI-assisted), not photographs or historical records. Maps show approximate coastlines and borders. Real photographs, coins, sculptures, inscriptions and manuscripts are credited in the pinned comment.

MUSIC
''' + M['credit'].split(';')[0] + '''. Additional score generated for this channel.
Map imagery: NASA Blue Marble (public domain, via NASA GIBS); Sentinel-2 cloudless by EOX (CC BY 4.0); Natural Earth.
Narration: synthetic voice.
'''
open(f'{OUT}/description.txt', 'w').write(desc)
lines = ['Image credits (Wikimedia Commons). Title - author, licence:']
for k in used:
    c = cred.get(k) or {}; a = re.sub('<[^>]+>', '', c.get('artist') or '').strip()
    lines.append(f"{(c.get('title') or k)[5:]} - {a + ', ' if a else ''}{c.get('lic') or 'see file page'}")
open(f'{OUT}/pinned_comment.txt', 'w').write('\n'.join(lines) + '\n')
open(f'{OUT}/titles.txt', 'w').write('''Recommended:
HELIKE: The Real Atlantis That Vanished in a Single Night | Full Documentary

Alternatives:
The Greek City the Sea Swallowed in One Night (and the Others It Took) | Full Documentary
Sunken Cities of the Mediterranean: Helike, Heracleion, Baiae and More | Full Documentary
''')
open(f'{OUT}/tags.txt', 'w').write('Helike, sunken city, real Atlantis, Atlantis, Plato, Poseidon, ancient Greece, earthquake, tsunami, 373 BC, Gulf of Corinth, Achaea, Pavlopetri, Thonis-Heracleion, Heracleion, Canopus, Antirhodos, Cleopatra, Baiae, Pozzuoli, bradyseism, Caesarea Maritima, Herod, Kekova, Olous, Atlit Yam, AD 365 tsunami, lost cities, ancient history documentary, underwater archaeology\n')
print(len(desc), 'chars description;', len(used), 'photos credited;', len(chap), 'chapters')
