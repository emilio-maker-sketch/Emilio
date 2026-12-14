"""Description (chapters from build/timeline.json), pinned credits, titles, tags -> delivery/sahura/."""
import json, re
OUT='/home/user/Emilio/delivery/alexander_death'
t=json.load(open('build/timeline.json')); cred=json.load(open('build/photos/credits.json')); M=json.load(open('music.json'))
def ts(x): x=int(x); return f'{x//60}:{x%60:02d}'
titles={}
import glob
for f in sorted(glob.glob('script/*.md')):
    h=open(f).readline()[2:].strip(); titles[f.split('/')[-1][:-3]]=__import__('string').capwords(re.sub(r'^CHAPTER \d+: ','',h).lower())
chap=["0:00 The Dying King"]+[f"{ts(x['start'])} {titles[x['chapter']]}" for x in t['items'] if x['type']=='card']
used=sorted({re.sub(r'.*/','',x['src'])[:-4] for x in t['items'] if x['type']=='shot' and '/photos/' in (x.get('src') or '')})
desc=f'''How did Alexander the Great die? In June 323 BC, in Babylon, the most powerful man in the world fell ill after a drinking party and died about twelve days later, aged 32. Was it malaria, typhoid, or something rarer, or was he poisoned by the family of Antipater, the regent of Macedonia, through his son Iolaus, the king's own cupbearer?

This investigation goes through the ancient evidence (Arrian, Plutarch, Diodorus, Justin and Curtius, and the Royal Diaries they quote), the poison story that appeared years later, and the modern theories: typhoid (1998), West Nile virus (2003), white hellebore poisoning (2014) and Guillain-Barré syndrome (2018), which suggests he may have been declared dead while still alive.

CHAPTERS
'''+'\n'.join(chap)+'''

SOURCES (main)
Ancient: Arrian, Anabasis 7.24-28 · Plutarch, Alexander 72-77 · Diodorus Siculus 17.117-118 · Justin 12.13-16 · Quintus Curtius 10.5, 10.10. Modern: Schep et al., "Was the death of Alexander the Great due to poisoning? Was it Veratrum album?", Clinical Toxicology 52 (2014) · Marr & Calisher, "Alexander the Great and West Nile Virus Encephalitis", Emerging Infectious Diseases 9 (2003) · K. Hall, Ancient History Bulletin (2018) · Oldach et al., New England Journal of Medicine (1998).

ABOUT THE PICTURES
Scenes of Babylon, the palace, the dying king, the suspects, the doctors and the embalmers are artistic reconstructions created for this film (AI-assisted), not historical records. Real photographs (the astronomical diary tablet recording Alexander's death, coins, statues, ruins and the white hellebore plant) are credited in the pinned comment. Which theory is true remains unknown.

MUSIC
'''+M['credit'].split(';')[0]+'''.
Map imagery: NASA Blue Marble (public domain, via NASA GIBS); Sentinel-2 cloudless by EOX (CC BY 4.0); Natural Earth.
Narration: synthetic voice.

#AlexanderTheGreat #AncientHistory #History
'''
open(f'{OUT}/description.txt','w').write(desc)
lines=['Image credits (Wikimedia Commons). Title - author, licence:']
for k in used:
    c=cred.get(k) or {}; a=re.sub('<[^>]+>','',c.get('artist') or '').strip()
    lines.append(f"{(c.get('title') or k)[5:]} - {a+', ' if a else ''}{c.get('lic') or 'see file page'}")
open(f'{OUT}/pinned_comment.txt','w').write('\n'.join(lines)+'\n')
open(f'{OUT}/titles.txt','w').write("""Recommended (with thumbnail.jpg):
Who Killed Alexander the Great? — The Mystery of His Last Days in Babylon

Alternatives:
How Did Alexander the Great Really Die?
The Death of Alexander the Great: Poison, Fever or Something Worse?
""")
open(f'{OUT}/tags.txt','w').write('Alexander the Great, death of Alexander the Great, who killed Alexander the Great, how did Alexander the Great die, Babylon, Antipater, Cassander, Iolaus, Olympias, Royal Diaries, Arrian, Plutarch, poison, white hellebore, Guillain-Barre syndrome, malaria, typhoid, ancient history, ancient mysteries, documentary\n')
print(len(desc),'chars;',len(used),'photos;',len(chap),'chapters')
