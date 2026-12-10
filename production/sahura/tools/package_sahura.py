"""Description (chapters from build/timeline.json), pinned credits, titles, tags -> delivery/sahura/."""
import json, re
OUT='/home/user/Emilio/delivery/sahura'
t=json.load(open('build/timeline.json')); cred=json.load(open('build/photos/credits.json')); M=json.load(open('music.json'))
def ts(x): x=int(x); return f'{x//60}:{x%60:02d}'
titles={}
import glob
for f in sorted(glob.glob('script/*.md')):
    h=open(f).readline()[2:].strip(); titles[f.split('/')[-1][:-3]]=re.sub(r'^CHAPTER \d+: ','',h).title()
chap=["0:00 The Hidden Room"]+[f"{ts(x['start'])} {titles[x['chapter']]}" for x in t['items'] if x['type']=='card']
used=sorted({re.sub(r'.*/','',x['src'])[:-4] for x in t['items'] if x['type']=='shot' and '/photos/' in (x.get('src') or '')})
desc=f'''The hidden burial chamber inside the Pyramid of Sahura (Sahure) at Abusir, Egypt. For almost 200 years, everyone looked at the wrong room. In late 2026, Egyptologist Mohamed Ismail Khaled published the evidence that the pharaoh's real burial chamber lies just west of the room explorers had called his tomb since the 1830s, under a fallen limestone beam estimated at 80 tonnes, with the broken remains of his basalt sarcophagus.

This is the story of the Fifth Dynasty king who sent the first recorded expedition to the land of Punt, the pyramid at Abusir that fell apart, the explorers who wrote down the wrong room, and the Egyptian-German team that found the right one while saving the pyramid from collapse.

CHAPTERS
'''+'\n'.join(chap)+'''

SOURCES (main)
M. I. Khaled, "The Discovery of the Burial Chamber of Sahura's Pyramid at Abusir: New Architectural and Archaeological Evidence", Journal of Egyptian Archaeology (2026) · L. Borchardt, Das Grabdenkmal des Königs Sahu-re (1910–13) · the Palermo Stone (royal annals) · J. S. Perring and R. W. Howard Vyse, pyramid surveys (1837–42) · Egyptian-German mission reports on the eight storerooms (2023).

ABOUT THE PICTURES
Scenes of the pyramid when new, the burial chamber, the explorers, the robbers and the modern team at work are artistic reconstructions created for this film (AI-assisted), not photographs of the actual chamber. Measurements are those reported from the 2026 study; the 80-tonne weight is an estimate. Photographs of the site, reliefs, statues and plans are real (credits in the pinned comment).

MUSIC
'''+M['credit'].split(';')[0]+'''.
Map imagery: NASA Blue Marble (public domain, via NASA GIBS); Sentinel-2 cloudless by EOX (CC BY 4.0); Natural Earth.
Narration: synthetic voice.

#AncientEgypt #Pyramid #Archaeology
'''
open(f'{OUT}/description.txt','w').write(desc)
lines=['Image credits (Wikimedia Commons). Title - author, licence:']
for k in used:
    c=cred.get(k) or {}; a=re.sub('<[^>]+>','',c.get('artist') or '').strip()
    lines.append(f"{(c.get('title') or k)[5:]} - {a+', ' if a else ''}{c.get('lic') or 'see file page'}")
open(f'{OUT}/pinned_comment.txt','w').write('\n'.join(lines)+'\n')
open(f'{OUT}/titles.txt','w').write("""Recommended (with thumbnail_immersive.jpg):
The Hidden Chamber Inside Sahura's Pyramid — Secrets of Abusir

A/B partner (YouTube Studio "Test & compare"):
For 190 Years, Everyone Looked at the Wrong Room

Alternatives:
Pharaoh's Hidden Burial Chamber Found After 190 Years
They Found the Pharaoh's Real Burial Chamber After 190 Years
Hidden Burial Chamber Found Inside a 4,400-Year-Old Pyramid
The Pharaoh's Hidden Chamber: What They Just Found at Abusir
Archaeologists Just Found Sahura's Real Tomb Chamber
""")
open(f'{OUT}/tags.txt','w').write('Sahura, Sahure, pyramid of Sahure, Abusir, hidden burial chamber, pharaoh tomb discovery, ancient Egypt, Fifth Dynasty, Old Kingdom, pyramid discovery 2026, archaeology news, Egyptology, Punt, Palermo Stone, Perring, Borchardt, Mohamed Ismail Khaled, basalt sarcophagus, ancient mysteries, documentary\n')
print(len(desc),'chars;',len(used),'photos;',len(chap),'chapters')
