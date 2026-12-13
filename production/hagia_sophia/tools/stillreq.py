"""Build build/stillreq.json: one Soul Cinema request per missing build/gen/s_*.png, plus cs_* start frames for build/motion/c_*.mp4 clips."""
import re,glob,json,os
ERA={'00':'ancient Greece, 4th century BC','01':'ancient Greece','02':'Greek colony in southern Italy, 6th century BC','03':'ancient Greece, 5th century BC',
 '04':'ancient Greece, 4th century BC','05':'ancient Greece, 373 BC','06':'ancient Greece, 373 BC','06b':'Hellenistic Greece, 3rd–2nd century BC','07':'ancient Greece',
 '08':'Greece','09':'Greece, present day','10':'Greece','11':'Bronze Age Greece','12':'Ptolemaic Egypt','13':'late Roman Mediterranean, AD 365','14':'Ptolemaic Alexandria, 1st century BC',
 '15':'Roman Italy, 1st century AD','16':'Roman Judea, 1st century BC','17':'Roman Lycia, Turkey','18':'Hellenistic Crete','19':'Neolithic Levant, 6000 BC','20':'ancient Mediterranean'}
NEG=('Photorealistic cinematic film still, natural light, historically accurate clothing and architecture for the period. '
     'Strictly no text or lettering, no glass, no lanterns, no candles, no domes, no towers, no spires, no modern buildings, no modern clothing, no fantasy armour, no modern objects.')
MODERN={'s_researchers','s_poros','s_layers','s_destruction_layer','s_research_ship','s_diver','s_divers_survey','s_robot_survey','s_alex_divers','s_bronze_wreck','s_1817','s_med_coast','s_gulf_dusk','s_final_dusk','s_plain_morning'}
MODNEG='Photorealistic documentary photograph, natural light. No text or lettering.'
MOTION={}
reqs=[];seen=set()
for f in sorted(glob.glob('script/*.md')):
    ch=os.path.basename(f).split('_')[0]
    for l in open(f):
        if not l.startswith('>'): continue
        d=re.search(r'\|\s*\|\s*(.*?)\s*\{src',l)
        m=re.search(r'src: build/gen/(s_\w+)\.png',l)
        if m and d and m.group(1) not in seen:
            n=m.group(1); seen.add(n)
            if os.path.exists(f'build/gen/{n}.png'): continue
            era='' if n in MODERN else f" Setting: {ERA.get(ch,'ancient Mediterranean')}."
            reqs.append({'name':n,'prompt':d.group(1)+'.'+era+' '+(MODNEG if n in MODERN else NEG)})
        m=re.search(r'src: build/motion/(c_\w+)\.mp4',l)
        if m and d and m.group(1) not in seen:
            n=m.group(1); seen.add(n)
            if os.path.exists(f'build/motion/{n}.mp4'): continue
            reqs.append({'name':'cs_'+n[2:],'clip':n,'motion':d.group(1),'prompt':d.group(1)+f". Setting: {ERA.get(ch,'ancient Mediterranean')}. "+NEG})
json.dump(reqs,open('build/stillreq.json','w'),indent=1)
print(len(reqs),'requests;',sum(1 for r in reqs if 'clip' in r),'clip frames')
