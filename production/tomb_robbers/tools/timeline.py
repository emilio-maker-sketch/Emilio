"""Global timeline from the Kokoro narration: build/timeline.json + build/narration_full.wav

Layout: LEAD, then each chapter's paragraphs separated by PGAP; a chapter card gap CGAP before every chapter
except the cold open; TAIL at the end. Sentence times are global (seconds).
"""
import json, os, glob
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAD, PGAP, CGAP, TAIL, SR = 0.6, 0.65, 3.0, 6.0, 44100
chs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, 'build', 'narration', '*.json')))]
t = LEAD; audio = [np.zeros(int(LEAD * SR), np.float32)]; out = []
for ci, ch in enumerate(chs):
    if ci:
        audio.append(np.zeros(int(CGAP * SR), np.float32)); t += CGAP
    rec = {'id': ch['id'], 'title': ch['title'], 't0': round(t, 3), 'paras': []}
    for pi, p in enumerate(ch['paras']):
        a, sr = sf.read(os.path.join(ROOT, p['wav']), dtype='float32'); assert sr == SR
        rec['paras'].append({'t0': round(t, 3), 'dur': p['dur'], 's': [[round(t + s['start'], 3), round(t + s['end'], 3), s['text']] for s in p['sentences']]})
        audio.append(a); t += len(a) / SR
        if pi < len(ch['paras']) - 1: audio.append(np.zeros(int(PGAP * SR), np.float32)); t += PGAP
    rec['t1'] = round(t, 3); out.append(rec)
audio.append(np.zeros(int(TAIL * SR), np.float32)); t += TAIL
sf.write(os.path.join(ROOT, 'build', 'narration_full.wav'), np.concatenate(audio), SR)
json.dump({'total': round(t, 3), 'cgap': CGAP, 'chapters': out}, open(os.path.join(ROOT, 'build', 'timeline.json'), 'w'), indent=1)
print(f'TOTAL {t/60:.2f} min', len(out), 'chapters', sum(len(p['s']) for c in out for p in c['paras']), 'sentences')
