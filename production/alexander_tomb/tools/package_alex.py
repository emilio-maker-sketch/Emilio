"""Helike upload package: description (chapters from the timeline, sources, reconstruction disclosure, music), pinned comment
with full photo credits for pictures on screen only, titles, tags, README. -> delivery/helike/"""
import json, os, re, glob
OUT = '/home/user/Emilio/delivery/alexander_tomb'; os.makedirs(OUT, exist_ok=True)
t = json.load(open('build/timeline.json')); cred = json.load(open('build/photos/credits.json')); M = json.load(open('music.json'))
def ts(s): m, s = divmod(int(s), 60); h, m = divmod(m, 60); return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'
titles = {}
for f in sorted(glob.glob('script/*.md')):
    h = open(f).readline().strip('# \n'); titles[os.path.basename(f)[:-3]] = re.sub(r'^CHAPTER \d+:\s*', '', h).lower()
SMALL={'a','an','and','of','the','in','on','to','at','for','from','by','under','without'}
nice=lambda w: ' '.join(x if (i and x in SMALL) else '-'.join(p[:1].upper()+p[1:] for p in x.split('-')) for i,x in enumerate(w.split()))
titles={k:nice(v) for k,v in titles.items()}
chap = ["0:00 They Stole Alexander's Body"] + [f"{ts(x['start'])} {titles[x['chapter']]}" for x in t['items'] if x['type'] == 'card']
used = sorted({re.sub(r'.*/', '', x['src'])[:-4] for x in t['items'] if x['type'] == 'shot' and '/photos/' in (x.get('src') or '')})
desc = f'''Archaeologists may have just found the tomb of Alexander the Great. In November 2026, a Greek mission digging under the Shallalat Gardens in Alexandria uncovered the massive limestone foundations of a 41 by 37 metre building from the reign of Ptolemy IV, the king who built Alexander's mausoleum, with a tunnel running north beneath it. Its excavator believes it is Alexander's tomb. Egypt's own experts call it only a possible royal tomb, and no body or inscription has been found.

To understand why this matters, you have to know what happened to the body. When Alexander the Great died in Babylon in 323 BC, his body did not go quietly to its grave. It was sealed in a coffin of gold, placed in a golden temple on wheels pulled by 64 mules, and then hijacked by one of his own generals. A war was fought over it. Kings robbed its gold. Augustus crowned it, touched it, and broke its nose. Caligula took its armour. Septimius Severus locked it away. And then the tomb of the most famous man of the ancient world vanished.

This is the full story, told from the ancient writers who saw the tomb, and an honest look at what the new discovery can and cannot tell us.

CHAPTERS
''' + '\n'.join(chap) + '''

SOURCES (main)
Ancient: Diodorus Siculus 18.3, 18.26–28, 18.33–36 · Strabo, Geography 17.1.8 · Pausanias 1.6–7 · Suetonius, Julius 7, Augustus 18, Caligula 52 · Cassius Dio 51.16, 76.13 · Herodian 4.8 · Lucan, Pharsalia 10 · Zenobius 3.94 · Ammianus Marcellinus 22.16, 26.10 · John Chrysostom, Homily 26 on 2 Corinthians · Plutarch, Antony.
Modern: A. Chugg, The Quest for the Tomb of Alexander the Great · N. Saunders, Alexander's Tomb (2006) · Egyptian Ministry of Tourism and Antiquities and the Hellenic Research Institute of Alexandrian Civilization (Shallalat Gardens, November 2026). Full claim register on request.

ABOUT THE PICTURES
Scenes of Alexander's funeral, the war on the Nile, the tomb in Alexandria and the Roman visitors are artistic reconstructions created for this film (AI-assisted), not photographs or historical records; no ancient description or picture of the tomb building survives. Maps show approximate borders and routes. Real photographs, coins, sculptures, mosaics, paintings and manuscripts are credited in the pinned comment.

MUSIC
''' + M['credit'].split(';')[0] + '''.
Map imagery: NASA Blue Marble (public domain, via NASA GIBS); Sentinel-2 cloudless by EOX (CC BY 4.0); Natural Earth.
Narration: synthetic voice.
'''
open(f'{OUT}/description.txt', 'w').write(desc)
lines = ['Image credits (Wikimedia Commons). Title - author, licence:']
for k in used:
    c = cred.get(k) or {}; a = re.sub('<[^>]+>', '', c.get('artist') or '').strip()
    lines.append(f"{(c.get('title') or k)[5:]} - {a + ', ' if a else ''}{c.get('lic') or 'see file page'}")
open(f'{OUT}/pinned_comment.txt', 'w').write('\n'.join(lines) + '\n')
open(f'{OUT}/titles.txt', 'w').write("""Recommended:
They Stole Alexander the Great's Body. Now They May Have Found His Tomb.

A/B partner (YouTube Studio "Test & compare"):
They Dug Under a Garden for 20 Years. Is This Alexander the Great's Tomb?

Thumbnails (test in "Test & compare"):
thumbnail_split.jpg (STOLEN 323 BC | FOUND? 2026) first choice; thumbnail_dig.jpg (HIS TOMB?) and thumbnail_tunnel.jpg (THE TUNNEL TO ALEXANDER?); thumbnail.jpg (WHERE IS HE?) is the backup

Alternatives:
They May Have Just Found Alexander the Great's Tomb
Archaeologists Found a Giant Tomb Under a Garden in Alexandria. Is It Alexander's?
Alexander the Great's Lost Tomb May Have Just Been Found
After 2,000 Years, Have They Found Alexander the Great's Tomb?
They Stole Alexander the Great's Body. Then It Vanished.
What Happened to Alexander the Great's Body?
The Stolen Corpse of Alexander the Great
The 2,300-Year Hunt for Alexander the Great's Tomb
Why No One Can Find Alexander the Great's Tomb
""")
open(f'{OUT}/tags.txt', 'w').write('Alexander the Great, tomb of Alexander, Alexander the Great tomb found, Alexander the Great body, Alexandria, Shallalat Gardens, Sema, Soma, Ptolemy, Ptolemy I, Perdiccas, Augustus, Caligula, Septimius Severus, Caracalla, Cleopatra, Strabo, Diodorus, lost tomb, ancient Egypt, ancient Greece, Macedon, archaeology 2026, ancient history documentary, ancient mysteries, Nectanebo II sarcophagus, Siwa, Amphipolis\n')
print(len(desc), 'chars description;', len(used), 'photos credited;', len(chap), 'chapters')
